from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from typing import Iterable

from .models import PurchaseOrderLine, Receipt


@dataclass(frozen=True, slots=True)
class ReconciliationRow:
    po_number: str
    vendor: str
    sku: str
    expected_date: date
    quantity_ordered: int
    quantity_received: int

    @property
    def variance(self) -> int:
        return self.quantity_received - self.quantity_ordered

    @property
    def status(self) -> str:
        if self.quantity_received == 0:
            return "not_received"
        if self.variance < 0:
            return "short"
        if self.variance > 0:
            return "over"
        return "matched"

    @property
    def quantity_accuracy(self) -> float:
        error = abs(self.variance) / self.quantity_ordered
        return max(0.0, 1.0 - error)


@dataclass(frozen=True, slots=True)
class VendorMetric:
    vendor: str
    po_lines: int
    quantity_ordered: int
    quantity_received: int
    receiving_accuracy: float
    exception_rate: float


@dataclass(frozen=True, slots=True)
class DailyThroughput:
    receiving_date: date
    receipts: int
    units_received: int
    average_dock_to_stock_hours: float


@dataclass(frozen=True, slots=True)
class WarehouseReport:
    reconciliation: tuple[ReconciliationRow, ...]
    vendor_metrics: tuple[VendorMetric, ...]
    daily_throughput: tuple[DailyThroughput, ...]
    overdue_lines: tuple[ReconciliationRow, ...]
    receiving_accuracy: float
    exact_match_rate: float
    exception_rate: float
    average_dock_to_stock_hours: float
    total_units_received: int


def _accuracy(rows: Iterable[ReconciliationRow]) -> float:
    rows = list(rows)
    ordered = sum(row.quantity_ordered for row in rows)
    absolute_error = sum(abs(row.variance) for row in rows)
    return max(0.0, 1.0 - absolute_error / ordered) if ordered else 1.0


def analyze_warehouse(
    purchase_orders: Iterable[PurchaseOrderLine],
    receipts: Iterable[Receipt],
    *,
    as_of: date,
) -> WarehouseReport:
    po_lines = list(purchase_orders)
    receipt_list = list(receipts)

    po_keys = [(line.po_number, line.sku) for line in po_lines]
    if len(po_keys) != len(set(po_keys)):
        raise ValueError("Purchase-order input contains duplicate PO/SKU lines")

    received_by_line: dict[tuple[str, str], int] = defaultdict(int)
    for receipt in receipt_list:
        received_by_line[(receipt.po_number, receipt.sku)] += receipt.quantity_received

    known_keys = set(po_keys)
    unknown = sorted(set(received_by_line) - known_keys)
    if unknown:
        formatted = ", ".join(f"{po}/{sku}" for po, sku in unknown)
        raise ValueError(f"Receipts reference unknown PO/SKU lines: {formatted}")

    rows = tuple(
        ReconciliationRow(
            po_number=line.po_number,
            vendor=line.vendor,
            sku=line.sku,
            expected_date=line.expected_date,
            quantity_ordered=line.quantity_ordered,
            quantity_received=received_by_line[(line.po_number, line.sku)],
        )
        for line in sorted(po_lines, key=lambda item: (item.po_number, item.sku))
    )

    vendor_rows: dict[str, list[ReconciliationRow]] = defaultdict(list)
    for row in rows:
        vendor_rows[row.vendor].append(row)
    vendor_metrics = tuple(
        VendorMetric(
            vendor=vendor,
            po_lines=len(values),
            quantity_ordered=sum(row.quantity_ordered for row in values),
            quantity_received=sum(row.quantity_received for row in values),
            receiving_accuracy=_accuracy(values),
            exception_rate=sum(row.status != "matched" for row in values) / len(values),
        )
        for vendor, values in sorted(vendor_rows.items())
    )

    receipts_by_date: dict[date, list[Receipt]] = defaultdict(list)
    for receipt in receipt_list:
        receipts_by_date[receipt.stocked_at.date()].append(receipt)
    daily_throughput = tuple(
        DailyThroughput(
            receiving_date=day,
            receipts=len(values),
            units_received=sum(receipt.quantity_received for receipt in values),
            average_dock_to_stock_hours=(
                sum(receipt.dock_to_stock_hours for receipt in values) / len(values)
            ),
        )
        for day, values in sorted(receipts_by_date.items())
    )

    overdue = tuple(
        row
        for row in rows
        if row.expected_date < as_of and row.quantity_received < row.quantity_ordered
    )
    exact_matches = sum(row.status == "matched" for row in rows)
    dock_hours = [receipt.dock_to_stock_hours for receipt in receipt_list]

    return WarehouseReport(
        reconciliation=rows,
        vendor_metrics=vendor_metrics,
        daily_throughput=daily_throughput,
        overdue_lines=overdue,
        receiving_accuracy=_accuracy(rows),
        exact_match_rate=exact_matches / len(rows) if rows else 1.0,
        exception_rate=(len(rows) - exact_matches) / len(rows) if rows else 0.0,
        average_dock_to_stock_hours=(
            sum(dock_hours) / len(dock_hours) if dock_hours else 0.0
        ),
        total_units_received=sum(receipt.quantity_received for receipt in receipt_list),
    )
