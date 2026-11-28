# Food Operations Dashboard

A runnable BI-style demo for daily restaurant operations. It brings sales, COGS, food-cost percentage, grammage variance, wastage, and critical stock into one view.

All included data is synthetic sample data created for this portfolio project. It is not Express Ventures or Focus Prism ERP data.

## Run locally

    python -m venv .venv

Activate the environment, then install and start the app:

    python -m pip install -r requirements.txt
    streamlit run app.py

## Data files

- data/operations.csv: outlet, date, menu sales, COGS, standard and actual grammage, and wastage
- data/inventory.csv: stock on hand, reorder levels, and unit costs

The dashboard filters by date and outlet. Replace the sample CSVs with a consistently structured export to explore the same reporting workflow with your own authorized data.
