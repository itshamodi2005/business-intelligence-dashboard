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

Gross profit excludes overheads and taxes. All records are fictional and no real business claims are made.

## Tests
```bash
python -m unittest discover -s tests -v
```
Tests reconcile KPIs against detailed and grouped reports, verify filters, empty results, date validation and SQL parameterization.

## Next steps

Validate with a licensed public transaction dataset and extend the reporting model with customer cohorts and inventory data.
