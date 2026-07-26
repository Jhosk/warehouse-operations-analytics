# Warehouse Operations Analytics

A sanitized Python and SQL portfolio project for purchase-order reconciliation, receiving exceptions, vendor performance, dock-to-stock time, and Power BI-ready warehouse KPIs.

All purchase orders, vendors, SKUs, receipts, and dates in this repository are synthetic.

## Professional context

In my professional work, I contributed to improving receiving accuracy from **65% to 98%** through operational measurement, reconciliation, automation, and process controls.

This public repository is a clean-room reconstruction that demonstrates the underlying analytical approach. It does not contain employer code or data, and the synthetic sample should not be interpreted as the system that produced the professional result.

## Business problem

Warehouse teams need a consistent way to connect ordered quantities with physical receipts, identify exceptions, measure processing speed, and understand vendor performance. Spreadsheet-only processes often create delayed follow-up and inconsistent KPI definitions.

## Analytics workflow

```text
Synthetic PO lines ─┐
                    ├─> validation ─> PO/SKU reconciliation ─> exceptions ─> KPI tables
Synthetic receipts ─┘
```

## Outputs

- `po_reconciliation.csv`
- `vendor_performance.csv`
- `daily_throughput.csv`
- `overdue_po_lines.csv`
- `kpi_summary.json`

These flat tables can be loaded directly into Power BI.

## KPIs

- Receiving accuracy
- Exact-match rate
- Exception rate
- Average dock-to-stock time
- Total units received
- Overdue PO lines
- Vendor accuracy
- Daily receiving throughput

Definitions are documented in [`docs/kpi_definitions.md`](docs/kpi_definitions.md).

## Run locally

```bash
python -m venv .venv
python -m pip install -e .
```

Run the sample:

```bash
warehouse-analyze \
  --purchase-orders data/sample_purchase_orders.csv \
  --receipts data/sample_receipts.csv \
  --as-of 2026-06-15 \
  --output output
```

On Windows PowerShell, enter the command on one line.

## Test

```bash
python -m unittest discover -s tests -v
```

Tests cover quantity reconciliation, receiving accuracy, overdue identification, dock-to-stock time, and unknown receipt validation.

## Repository structure

```text
src/warehouse_analytics/   Python analytics package
data/                      Synthetic sample data
docs/                      KPI definitions
sql/                       Generic SQL model example
tests/                     Automated tests
```

## Power BI model

Recommended relationships:

```text
PO reconciliation ── vendor
        │
        ├── expected date
        └── PO number + SKU

Daily throughput ─── receiving date
```

Use the Python-generated tables for portfolio dashboards, while keeping the KPI calculations documented and independently testable.

## Roadmap

- Add configurable tolerance thresholds
- Add on-time receiving and supplier lead-time metrics
- Add anomaly detection for unusual variance
- Add a Power BI dashboard
- Add scheduled Azure ingestion using synthetic cloud resources

## Security

The project contains no credentials, internal URLs, customer information, employer identifiers, proprietary SQL schemas, or operational exports.
