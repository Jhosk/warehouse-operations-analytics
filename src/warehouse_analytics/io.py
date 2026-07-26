from __future__ import annotations

import csv
import json
from datetime import date, datetime
from pathlib import Path

from .analytics import WarehouseReport
from .models import PurchaseOrderLine, Receipt


def read_purchase_orders(path: str | Path) -> list[PurchaseOrderLine]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return [
            PurchaseOrderLine(
                po_number=row["po_number"].strip(),
                vendor=row["vendor"].strip(),
                sku=row["sku"].strip(),
                quantity_ordered=int(row["quantity_ordered"]),
                expected_date=date.fromisoformat(row["expected_date"]),
            )
            for row in csv.DictReader(handle)
        ]


def read_receipts(path: str | Path) -> list[Receipt]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return [
            Receipt(
                receipt_id=row["receipt_id"].strip(),
                po_number=row["po_number"].strip(),
                sku=row["sku"].strip(),
                quantity_received=int(row["quantity_received"]),
                dock_arrival_at=datetime.fromisoformat(row["dock_arrival_at"]),
                stocked_at=datetime.fromisoformat(row["stocked_at"]),
            )
            for row in csv.DictReader(handle)
        ]


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_report(report: WarehouseReport, output_dir: str | Path) -> None:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    reconciliation_rows = [
        {
            "po_number": row.po_number,
            "vendor": row.vendor,
            "sku": row.sku,
            "expected_date": row.expected_date.isoformat(),
            "quantity_ordered": row.quantity_ordered,
            "quantity_received": row.quantity_received,
            "variance": row.variance,
            "status": row.status,
            "quantity_accuracy_pct": round(row.quantity_accuracy * 100, 2),
        }
        for row in report.reconciliation
    ]
    _write_csv(
        destination / "po_reconciliation.csv",
        list(reconciliation_rows[0]) if reconciliation_rows else [],
        reconciliation_rows,
    )

    vendor_rows = [
        {
            "vendor": metric.vendor,
            "po_lines": metric.po_lines,
            "quantity_ordered": metric.quantity_ordered,
            "quantity_received": metric.quantity_received,
            "receiving_accuracy_pct": round(metric.receiving_accuracy * 100, 2),
            "exception_rate_pct": round(metric.exception_rate * 100, 2),
        }
        for metric in report.vendor_metrics
    ]
    _write_csv(
        destination / "vendor_performance.csv",
        list(vendor_rows[0]) if vendor_rows else [],
        vendor_rows,
    )

    throughput_rows = [
        {
            "receiving_date": metric.receiving_date.isoformat(),
            "receipts": metric.receipts,
            "units_received": metric.units_received,
            "average_dock_to_stock_hours": round(
                metric.average_dock_to_stock_hours, 2
            ),
        }
        for metric in report.daily_throughput
    ]
    _write_csv(
        destination / "daily_throughput.csv",
        list(throughput_rows[0]) if throughput_rows else [],
        throughput_rows,
    )

    overdue_keys = {(row.po_number, row.sku) for row in report.overdue_lines}
    overdue_rows = [
        row for row in reconciliation_rows if (row["po_number"], row["sku"]) in overdue_keys
    ]
    _write_csv(
        destination / "overdue_po_lines.csv",
        list(reconciliation_rows[0]) if reconciliation_rows else [],
        overdue_rows,
    )

    metrics = {
        "receiving_accuracy_pct": round(report.receiving_accuracy * 100, 2),
        "exact_match_rate_pct": round(report.exact_match_rate * 100, 2),
        "exception_rate_pct": round(report.exception_rate * 100, 2),
        "average_dock_to_stock_hours": round(
            report.average_dock_to_stock_hours, 2
        ),
        "total_units_received": report.total_units_received,
        "overdue_po_lines": len(report.overdue_lines),
    }
    (destination / "kpi_summary.json").write_text(
        json.dumps(metrics, indent=2) + "\n",
        encoding="utf-8",
    )
