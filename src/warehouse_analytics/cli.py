from __future__ import annotations

import argparse
from datetime import date

from .analytics import analyze_warehouse
from .io import read_purchase_orders, read_receipts, write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Reconcile warehouse receiving data and produce KPI tables."
    )
    parser.add_argument("--purchase-orders", required=True)
    parser.add_argument("--receipts", required=True)
    parser.add_argument("--as-of", type=date.fromisoformat, required=True)
    parser.add_argument("--output", default="output")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    report = analyze_warehouse(
        read_purchase_orders(args.purchase_orders),
        read_receipts(args.receipts),
        as_of=args.as_of,
    )
    write_report(report, args.output)
    print(f"Receiving accuracy: {report.receiving_accuracy:.1%}")
    print(f"Exact-match rate: {report.exact_match_rate:.1%}")
    print(f"Exception rate: {report.exception_rate:.1%}")
    print(f"Average dock-to-stock time: {report.average_dock_to_stock_hours:.2f} hours")
    print(f"Overdue PO lines: {len(report.overdue_lines)}")
    print(f"Outputs written to {args.output}")


if __name__ == "__main__":
    main()
