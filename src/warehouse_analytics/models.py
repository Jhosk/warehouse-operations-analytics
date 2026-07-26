from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True, slots=True)
class PurchaseOrderLine:
    po_number: str
    vendor: str
    sku: str
    quantity_ordered: int
    expected_date: date

    def __post_init__(self) -> None:
        if not all((self.po_number.strip(), self.vendor.strip(), self.sku.strip())):
            raise ValueError("PO number, vendor, and SKU must not be empty")
        if self.quantity_ordered <= 0:
            raise ValueError("quantity_ordered must be positive")


@dataclass(frozen=True, slots=True)
class Receipt:
    receipt_id: str
    po_number: str
    sku: str
    quantity_received: int
    dock_arrival_at: datetime
    stocked_at: datetime

    def __post_init__(self) -> None:
        if not all((self.receipt_id.strip(), self.po_number.strip(), self.sku.strip())):
            raise ValueError("Receipt ID, PO number, and SKU must not be empty")
        if self.quantity_received <= 0:
            raise ValueError("quantity_received must be positive")
        if self.stocked_at < self.dock_arrival_at:
            raise ValueError("stocked_at cannot precede dock_arrival_at")

    @property
    def dock_to_stock_hours(self) -> float:
        return (self.stocked_at - self.dock_arrival_at).total_seconds() / 3600
