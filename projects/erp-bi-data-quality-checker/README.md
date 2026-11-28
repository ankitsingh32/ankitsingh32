# ERP-to-BI Sales Data Quality Checker

A small Python command-line tool that checks a sales CSV export before it is used in a BI report. It validates required columns, blank values, duplicate transaction IDs, dates, quantities, and sales amounts.

The included CSV is synthetic portfolio data; it is not a company or ERP export.

## Run

Requires Python 3.9 or newer. No third-party packages are needed.

    python validate_sales.py data/sales.csv

The command prints a row-level issue report and exits with status 1 when it finds errors. Use this as a simple pre-refresh check before loading a CSV into a reporting workflow.
