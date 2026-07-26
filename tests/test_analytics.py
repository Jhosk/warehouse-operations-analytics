import unittest
from datetime import date, datetime

from warehouse_analytics import PurchaseOrderLine, Receipt, analyze_warehouse


class WarehouseAnalyticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.po_lines = [
            PurchaseOrderLine("PO-1", "Vendor A", "SKU-A", 100, date(2026, 1, 1)),
            PurchaseOrderLine("PO-2", "Vendor B", "SKU-B", 50, date(2026, 1, 2)),
            PurchaseOrderLine("PO-3", "Vendor B", "SKU-C", 25, date(2026, 1, 3)),
        ]
        self.receipts = [
            Receipt(
                "R-1",
                "PO-1",
                "SKU-A",
                100,
                datetime(2026, 1, 1, 8),
                datetime(2026, 1, 1, 10),
            ),
            Receipt(
                "R-2",
                "PO-2",
                "SKU-B",
                45,
                datetime(2026, 1, 2, 9),
                datetime(2026, 1, 2, 13),
            ),
        ]

    def test_reconciles_received_quantity_and_variance(self) -> None:
        report = analyze_warehouse(
            self.po_lines,
            self.receipts,
            as_of=date(2026, 1, 5),
        )

        rows = {(row.po_number, row.sku): row for row in report.reconciliation}
        self.assertEqual(rows[("PO-1", "SKU-A")].variance, 0)
        self.assertEqual(rows[("PO-2", "SKU-B")].variance, -5)
        self.assertEqual(rows[("PO-3", "SKU-C")].status, "not_received")

    def test_calculates_weighted_receiving_accuracy(self) -> None:
        report = analyze_warehouse(
            self.po_lines,
            self.receipts,
            as_of=date(2026, 1, 5),
        )

        self.assertAlmostEqual(report.receiving_accuracy, 145 / 175)

    def test_identifies_overdue_lines(self) -> None:
        report = analyze_warehouse(
            self.po_lines,
            self.receipts,
            as_of=date(2026, 1, 5),
        )

        self.assertEqual(
            {(row.po_number, row.sku) for row in report.overdue_lines},
            {("PO-2", "SKU-B"), ("PO-3", "SKU-C")},
        )

    def test_calculates_dock_to_stock_time(self) -> None:
        report = analyze_warehouse(
            self.po_lines,
            self.receipts,
            as_of=date(2026, 1, 5),
        )

        self.assertEqual(report.average_dock_to_stock_hours, 3.0)

    def test_rejects_unknown_receipt_line(self) -> None:
        unknown = Receipt(
            "R-X",
            "PO-X",
            "SKU-X",
            1,
            datetime(2026, 1, 1, 8),
            datetime(2026, 1, 1, 9),
        )
        with self.assertRaisesRegex(ValueError, "unknown PO/SKU"):
            analyze_warehouse(
                self.po_lines,
                [*self.receipts, unknown],
                as_of=date(2026, 1, 5),
            )


if __name__ == "__main__":
    unittest.main()
