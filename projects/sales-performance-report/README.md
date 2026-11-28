# Sales Performance Report

A dependency-free Python report generator that summarizes sales by day, outlet, category, and item. It writes CSV summaries that can be opened in Excel, Power BI, or Tableau.

All sample transactions are synthetic portfolio data, not company data.

## Run

Requires Python 3.9 or newer.

    python sales_report.py data/sales.csv --output reports

The tool creates daily_sales.csv, category_sales.csv, and item_sales.csv in the output folder.
