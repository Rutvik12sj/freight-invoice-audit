"""Command line interface for the freight invoice audit."""

import argparse
import sys
from pathlib import Path

from .audit import audit_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="freight-invoice-audit",
        description="Audit freight invoices against quoted costs.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Audit a freight invoice CSV file")
    audit.add_argument("csv_file", help="Path to the invoice CSV file")
    audit.add_argument(
        "--tolerance-percent",
        type=float,
        default=2.0,
        help="Flag invoices more than this percent over quote. Default: 2",
    )
    audit.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Report format. Default: markdown",
    )
    audit.add_argument(
        "--output",
        help="Write the report to this file instead of printing it",
    )
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "audit":
        try:
            result = audit_csv(args.csv_file, tolerance_percent=args.tolerance_percent)
        except (OSError, ValueError) as error:
            print("Error: {}".format(error), file=sys.stderr)
            return 1
        report = result.to_json() if args.format == "json" else result.to_markdown()
        if args.output:
            Path(args.output).write_text(report + "\n", encoding="utf-8")
        else:
            print(report)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
