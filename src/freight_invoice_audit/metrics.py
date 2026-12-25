"""Small calculations used by the freight invoice audit."""

from typing import Optional


def variance_amount(quoted_cost: float, invoiced_cost: float) -> float:
    """Return invoiced cost minus quoted cost."""
    return invoiced_cost - quoted_cost


def variance_percent(quoted_cost: float, invoiced_cost: float) -> Optional[float]:
    """Return variance as a percent of the quote, or None for a zero quote."""
    if quoted_cost == 0:
        return None
    return (invoiced_cost - quoted_cost) / quoted_cost * 100


def cost_per_mile(invoiced_cost: float, miles: Optional[float]) -> Optional[float]:
    """Return invoiced cost per mile when miles are present and positive."""
    if miles is None or miles <= 0:
        return None
    return invoiced_cost / miles


def cost_per_pound(invoiced_cost: float, weight_lb: Optional[float]) -> Optional[float]:
    """Return invoiced cost per pound when weight is present and positive."""
    if weight_lb is None or weight_lb <= 0:
        return None
    return invoiced_cost / weight_lb


def accessorial_share(
    invoiced_cost: float, accessorial_cost: Optional[float]
) -> Optional[float]:
    """Return accessorial charges as a percent of the invoiced cost."""
    if accessorial_cost is None or invoiced_cost == 0:
        return None
    return accessorial_cost / invoiced_cost * 100
