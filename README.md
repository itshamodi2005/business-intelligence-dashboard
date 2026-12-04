# Retail Intelligence | Business Intelligence Dashboard

**[Live demo](https://mohamad-bi-dashboard.streamlit.app/)** (free host may need to wake up).

[![Tests](https://github.com/itshamodi2005/business-intelligence-dashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/itshamodi2005/business-intelligence-dashboard/actions/workflows/tests.yml)

AI-assisted learning project demonstrating SQL-based business analytics and interactive reporting with Python, SQLite, pandas, Altair and Streamlit.

## Features
- 2,400 reproducible fictional retail transactions denominated in SEK.
- Date, region and category filters using parameterized SQL.
- Revenue, gross profit, order count and gross margin KPIs.
- Monthly performance, product and regional comparisons, and CSV export.
- Integer-cent storage for transaction money values.

## Run locally
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Architecture

Synthetic transaction generation → SQLite database → parameterized aggregation queries → pandas result tables → Streamlit/Altair dashboard.

Gross profit excludes overheads and taxes. All records in the interactive demo are fictional and no real business claims are made.

## Tests
```bash
python -m unittest discover -s tests -v
```
Tests reconcile KPIs against detailed and grouped reports, verify filters, empty results, date validation and SQL parameterization.

## Separate public transaction analysis

The repository also includes a reproducible SQL analysis of UCI Online Retail: 541,909 historical line items from a UK-based online retailer, December 2010 to December 2011. The interactive SEK dashboard remains fictional; this separate experiment reports GBP.

```bash
python -m pip install -r requirements-benchmark.txt
python retail_benchmark.py --download
```

The analysis excludes incomplete rows, zero quantities, non-positive prices and ambiguous positive cancellation rows. It retains duplicate-looking rows because their transaction identity cannot be established. Positive and negative line values are separated and reconciled with monthly totals using integer pence (rounded per line). Negative quantities may represent returns, cancellations or adjustments; they are not necessarily refunds. Positive invoice counts exclude negative-only invoices. No customer identifiers are ingested or published. The report includes aggregate monthly and country values only. These are descriptive transaction values, not audited revenue, profit or VAT accounting; the dataset contains no cost data.

[Reproducible workflow](https://github.com/itshamodi2005/business-intelligence-dashboard/actions/workflows/retail-benchmark.yml). [Verified run (2026-12-04)](https://github.com/itshamodi2005/business-intelligence-dashboard/actions/runs/47402211144), commit `4183702`.

| Metric | Recorded value |
| --- | ---: |
| Source line items | 541,909 |
| Included / excluded | 539,392 / 2,517 |
| Distinct positive invoices | 19,960 |
| Positive line value | GBP 10,666,684.54 |
| Negative line value (absolute) | GBP 896,812.49 |
| Net line value | GBP 9,769,872.05 |

Dates: 2010-12-01 to 2011-12-09; the final month is partial. Values reconcile to monthly totals, but are not audited financial accounts. Archive SHA-256: `f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b`.

**Source:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. [DOI: 10.24432/C5BW33](https://doi.org/10.24432/C5BW33). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The report is derived from the source; the workbook is not redistributed.

## Next steps

Extend the reporting model with independent validation and customer cohorts where appropriate; do not infer missing cost or inventory data.
