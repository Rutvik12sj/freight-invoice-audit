"""Audit freight invoices read from a CSV file."""

import csv
import json
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Union

from .metrics import (
    accessorial_share,
    cost_per_mile,
    cost_per_pound,
    variance_amount,
    variance_percent,
)


@dataclass
class ShipmentAudit:
    shipment_id: str
    carrier: str
    quoted_cost: float
    invoiced_cost: float
    weight_lb: Optional[float]
    miles: Optional[float]
    accessorial_cost: Optional[float]
    variance_amount: float
    variance_percent: Optional[float]
    cost_per_mile: Optional[float]
    cost_per_pound: Optional[float]
    accessorial_share_percent: Optional[float]
    flags: List[str] = field(default_factory=list)


@dataclass
class CarrierSummary:
    carrier: str
    shipments: int
    total_quoted: float
    total_invoiced: float
    overcharge_amount: float
    overcharge_rate_percent: Optional[float]


@dataclass
class AuditResult:
    tolerance_percent: float
    shipments: List[ShipmentAudit]
    carriers: List[CarrierSummary]

    def to_dict(self) -> Dict:
        return {
            "tolerance_percent": self.tolerance_percent,
            "shipments": [asdict(item) for item in self.shipments],
            "carriers": [asdict(item) for item in self.carriers],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    def to_markdown(self) -> str:
        lines = [
            "# Freight Invoice Audit",
            "",
            "Tolerance: {:.2f}% over quote".format(self.tolerance_percent),
            "",
            "## Carrier summary",
            "",
            "| Carrier | Shipments | Quoted | Invoiced | Overcharge | Overcharge rate |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for item in self.carriers:
            rate = _percent(item.overcharge_rate_percent)
            lines.append(
                "| {} | {} | {} | {} | {} | {} |".format(
                    item.carrier,
                    item.shipments,
                    _money(item.total_quoted),
                    _money(item.total_invoiced),
                    _money(item.overcharge_amount),
                    rate,
                )
            )
        lines.extend(
            [
                "",
                "## Shipments",
                "",
                "| Shipment | Carrier | Quoted | Invoiced | Variance | Variance % | Cost per mile | Cost per pound | Accessorial share | Flags |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
            ]
        )
        for item in self.shipments:
            lines.append(
                "| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                    item.shipment_id,
                    item.carrier,
                    _money(item.quoted_cost),
                    _money(item.invoiced_cost),
                    _money(item.variance_amount),
                    _percent(item.variance_percent),
                    _money(item.cost_per_mile),
                    _money(item.cost_per_pound),
                    _percent(item.accessorial_share_percent),
                    "; ".join(item.flags) if item.flags else "None",
                )
            )
        lines.append("")
        return "\n".join(lines)


def _money(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    return "${:,.2f}".format(value)


def _percent(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    return "{:.2f}%".format(value)


def _optional_float(value: Optional[str]) -> Optional[float]:
    if value is None or value.strip() == "":
        return None
    return float(value)


def _required_float(row: Dict[str, str], name: str, line_number: int) -> float:
    value = _optional_float(row.get(name))
    if value is None:
        raise ValueError("Missing {} on CSV line {}".format(name, line_number))
    return value


def audit_csv(path: Union[str, Path], tolerance_percent: float = 2.0) -> AuditResult:
    """Audit a freight invoice CSV and return shipment and carrier results."""
    if tolerance_percent < 0:
        raise ValueError("Tolerance percent cannot be negative")

    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {
            "shipment_id",
            "carrier",
            "quoted_cost",
            "invoiced_cost",
            "weight_lb",
            "miles",
        }
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(
                "Missing required columns: {}".format(", ".join(sorted(missing)))
            )
        rows = list(reader)

    counts = Counter((row.get("shipment_id") or "").strip() for row in rows)
    shipments: List[ShipmentAudit] = []

    for index, row in enumerate(rows, start=2):
        shipment_id = (row.get("shipment_id") or "").strip()
        carrier = (row.get("carrier") or "").strip()
        quoted = _required_float(row, "quoted_cost", index)
        invoiced = _required_float(row, "invoiced_cost", index)
        weight = _optional_float(row.get("weight_lb"))
        miles = _optional_float(row.get("miles"))
        accessorial = _optional_float(row.get("accessorial_cost"))
        variance_pct = variance_percent(quoted, invoiced)

        flags = []
        if variance_pct is not None and variance_pct > tolerance_percent:
            flags.append(
                "Invoiced {:.2f}% over quote, beyond {:.2f}% tolerance".format(
                    variance_pct, tolerance_percent
                )
            )
        if shipment_id and counts[shipment_id] > 1:
            flags.append("Duplicate shipment_id")
        if not shipment_id:
            flags.append("Missing shipment_id")
        if weight is None or weight <= 0:
            flags.append("Missing weight_lb")
        if miles is None or miles <= 0:
            flags.append("Missing miles")
        if quoted < 0 or invoiced < 0:
            flags.append("Negative cost")
        if accessorial is not None and accessorial < 0:
            flags.append("Negative accessorial_cost")

        shipments.append(
            ShipmentAudit(
                shipment_id=shipment_id,
                carrier=carrier,
                quoted_cost=quoted,
                invoiced_cost=invoiced,
                weight_lb=weight,
                miles=miles,
                accessorial_cost=accessorial,
                variance_amount=variance_amount(quoted, invoiced),
                variance_percent=variance_pct,
                cost_per_mile=cost_per_mile(invoiced, miles),
                cost_per_pound=cost_per_pound(invoiced, weight),
                accessorial_share_percent=accessorial_share(invoiced, accessorial),
                flags=flags,
            )
        )

    grouped: Dict[str, List[ShipmentAudit]] = defaultdict(list)
    for item in shipments:
        grouped[item.carrier].append(item)

    carriers = []
    for carrier in sorted(grouped):
        items = grouped[carrier]
        total_quoted = sum(item.quoted_cost for item in items)
        total_invoiced = sum(item.invoiced_cost for item in items)
        overcharge = total_invoiced - total_quoted
        rate = None
        if total_quoted != 0:
            rate = overcharge / total_quoted * 100
        carriers.append(
            CarrierSummary(
                carrier=carrier,
                shipments=len(items),
                total_quoted=total_quoted,
                total_invoiced=total_invoiced,
                overcharge_amount=overcharge,
                overcharge_rate_percent=rate,
            )
        )

    return AuditResult(
        tolerance_percent=tolerance_percent,
        shipments=shipments,
        carriers=carriers,
    )
