from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
OPS_FILE = ROOT / "data" / "operations.csv"
INVENTORY_FILE = ROOT / "data" / "inventory.csv"

st.set_page_config(page_title="Food Operations Dashboard", page_icon="🍽️", layout="wide")


@st.cache_data
def load_data():
    operations = pd.read_csv(OPS_FILE, parse_dates=["date"])
    inventory = pd.read_csv(INVENTORY_FILE, parse_dates=["date"])
    return operations, inventory


operations, inventory = load_data()

st.title("🍽️ Food Operations Dashboard")
st.caption("Portfolio demo • synthetic sample data • food cost, stock, grammage, wastage, and sales")

filters = st.columns(2)
start_date = filters[0].date_input("From", value=operations["date"].min().date())
end_date = filters[1].date_input("To", value=operations["date"].max().date())

outlets = ["All outlets"] + sorted(operations["outlet"].dropna().unique().tolist())
selected_outlet = st.selectbox("Outlet", outlets)

visible = operations[
    operations["date"].dt.date.between(start_date, end_date)
].copy()
if selected_outlet != "All outlets":
    visible = visible[visible["outlet"] == selected_outlet]

if visible.empty:
    st.info("No operations rows match those filters.")
    st.stop()

sales = visible["sales_amount"].sum()
cogs = visible["cogs_amount"].sum()
food_cost_pct = (cogs / sales * 100) if sales else 0
grammage_variance = (
    (visible["actual_grammage_g"] - visible["standard_grammage_g"])
    * visible["quantity_sold"]
).sum()
wastage = visible["wastage_g"].sum()

inv = inventory[inventory["date"].dt.date <= end_date].copy()
if selected_outlet != "All outlets":
    inv = inv[inv["outlet"] == selected_outlet]
if not inv.empty:
    latest_date = inv["date"].max()
    inv = inv[inv["date"] == latest_date]
critical = inv[inv["closing_stock_kg"] <= inv["reorder_level_kg"]]

kpis = st.columns(5)
kpis[0].metric("Sales", f"₹{sales:,.0f}")
kpis[1].metric("COGS", f"₹{cogs:,.0f}")
kpis[2].metric("Food cost", f"{food_cost_pct:.1f}%")
kpis[3].metric("Critical stock items", f"{len(critical)}")
kpis[4].metric("Grammage variance", f"{grammage_variance:,.0f} g")

st.subheader("Sales and food cost trend")
daily = visible.groupby("date", as_index=True).agg(
    sales_amount=("sales_amount", "sum"),
    cogs_amount=("cogs_amount", "sum"),
)
daily["food_cost_pct"] = daily.apply(
    lambda row: row["cogs_amount"] / row["sales_amount"] * 100
    if row["sales_amount"] else 0,
    axis=1,
)
charts = st.columns(2)
charts[0].caption("Daily sales")
charts[0].bar_chart(daily[["sales_amount"]])
charts[1].caption("Daily food cost percentage")
charts[1].line_chart(daily[["food_cost_pct"]])

tables = st.columns(2)
tables[0].subheader("Grammage and wastage by menu item")
menu = visible.groupby("menu_item").agg(
    quantity_sold=("quantity_sold", "sum"),
    standard_grammage_g=("standard_grammage_g", "mean"),
    actual_grammage_g=("actual_grammage_g", "mean"),
    wastage_g=("wastage_g", "sum"),
).sort_values("wastage_g", ascending=False)
menu["avg_variance_g"] = menu["actual_grammage_g"] - menu["standard_grammage_g"]
tables[0].dataframe(menu.round(1), use_container_width=True)

tables[1].subheader("Critical stock")
if critical.empty:
    tables[1].success("No critical stock items in the latest available inventory snapshot.")
else:
    tables[1].dataframe(
        critical[["ingredient", "closing_stock_kg", "reorder_level_kg", "unit_cost_per_kg"]],
        hide_index=True,
        use_container_width=True,
    )

st.subheader("Filtered operations data")
st.dataframe(visible.sort_values("date", ascending=False), hide_index=True, use_container_width=True)
