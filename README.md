# Freight Invoice Audit

Freight Invoice Audit checks freight invoices against the price that was quoted. It shows where the invoiced cost went over the quote, which shipments look duplicated, and which records are missing weight or miles. It also summarises each carrier so a pattern of overcharges is easy to see.

The tool reads one CSV file. It needs no account and sends no data anywhere.

## What it checks

- Variance amount and variance percent for each shipment
- Invoices over quote beyond a tolerance you choose
- Duplicate shipment ids
- Missing weight or miles
- Cost per mile and cost per pound
- Accessorial charges as a share of the invoiced cost
- Carrier totals for quoted cost, invoiced cost, overcharge amount, and overcharge rate

## Install

This package is not on PyPI. Clone the repository, then install from the clone:

```bash
git clone https://github.com/Rutvik12sj/freight-invoice-audit.git
cd freight-invoice-audit
pip install .
```

You can also run it from the clone without installing:

```bash
PYTHONPATH=src python -m freight_invoice_audit.cli audit examples/sample.csv
```

Python 3.9 or later is required. There are no third party dependencies.

## Prepare your CSV

Create a CSV file with one row per shipment invoice:

```csv
shipment_id,carrier,quoted_cost,invoiced_cost,weight_lb,miles,accessorial_cost
SHP-1001,North Line Freight,1200,1320,850,420,140
SHP-1002,North Line Freight,950,965,620,310,0
```

Columns:

- `shipment_id`: your shipment reference
- `carrier`: carrier name
- `quoted_cost`: quoted cost in dollars
- `invoiced_cost`: invoiced cost in dollars
- `weight_lb`: shipment weight in pounds, blank if unknown
- `miles`: shipment distance in miles, blank if unknown
- `accessorial_cost`: optional accessorial charges in dollars, blank if none or unknown

## Run the audit

```bash
freight-invoice-audit audit examples/sample.csv
```

Flag invoices more than 5 percent over quote instead of the default 2 percent:

```bash
freight-invoice-audit audit invoices.csv --tolerance-percent 5
```

Write a JSON report to a file:

```bash
freight-invoice-audit audit invoices.csv --format json --output report.json
```

The default report is Markdown, which is easy to read and share with a carrier when asking about a charge.

## Sample result

The synthetic sample in `examples/sample.csv` includes an invoice 15 percent over quote, a duplicate shipment id, one record with no weight, and one record with no miles. Run the sample to see how each case is flagged.

## Definitions

See `docs/definitions.md` for the exact formulas.

## Licence

MIT. See `LICENSE`.
