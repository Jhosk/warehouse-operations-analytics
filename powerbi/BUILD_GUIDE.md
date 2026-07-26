# Power BI dashboard build guide

## Import

Run the Python pipeline, then import these files from `output/`:

- `po_reconciliation.csv`
- `vendor_performance.csv`
- `daily_throughput.csv`
- `overdue_po_lines.csv`

Use **Text/CSV** in Power BI Desktop. Set date columns to `Date`, quantities to whole numbers, percentages to decimal numbers, and dock-to-stock hours to decimal numbers.

## Model

The sample tables are intentionally flattened for easy portfolio use:

```text
po_reconciliation      vendor_performance
        │                       │
        └──── vendor ───────────┘

daily_throughput       overdue_po_lines
```

For a production model, create shared Date, Vendor, Product, and Purchase Order dimensions. For this small synthetic demonstration, keep the four tables disconnected and use measures within their source table.

## Theme and measures

1. Select **View → Themes → Browse for themes**.
2. Import `powerbi/warehouse_theme.json`.
3. Create a blank table named `Measures`.
4. Add the expressions from `powerbi/measures.dax`.
5. Format rates as percentages with one decimal place.

## Page 1 — Executive overview

Canvas: 16:9, 1440 × 810.

Top KPI row:

1. Receiving Accuracy %
2. Exact Match Rate %
3. Average Dock-to-Stock Hours
4. Overdue PO Lines
5. Total Received Units

Charts:

- Line and clustered-column chart: units received and dock-to-stock hours by date
- Horizontal bar chart: receiving accuracy by vendor
- Donut chart: PO lines by status
- Exception table: overdue PO, vendor, SKU, ordered, received, and variance

Recommended slicers:

- Vendor
- Expected date
- Status

## Page 2 — Vendor and exception analysis

- Vendor accuracy versus 98% target
- Exception rate by vendor
- Quantity variance by SKU
- Detail table with conditional formatting

## Page 3 — Throughput

- Daily units received
- Receipt count
- Average dock-to-stock time
- Rolling seven-day throughput when a longer dataset is available

## Portfolio screenshots

Use **View → Fit to page**, hide filter and visualization panes, and export a 16:9 screenshot. Do not display real employer names, internal identifiers, or operational data.
