# KPI definitions

## Receiving accuracy

```text
1 - (sum of absolute quantity variance / sum of ordered quantity)
```

The result is limited to a minimum of zero. It measures quantity-level accuracy across all PO lines.

## Exact-match rate

Percentage of PO/SKU lines where received quantity equals ordered quantity.

## Exception rate

Percentage of PO/SKU lines classified as short, over, or not received.

## Average dock-to-stock time

Average hours between recorded dock arrival and stock completion across receipts.

## Overdue PO lines

PO/SKU lines with an expected date before the reporting date and received quantity below ordered quantity.

## Daily throughput

Total receipts and units stocked by calendar date.

These definitions are explicit so dashboard measures can be reconciled with the Python output.
