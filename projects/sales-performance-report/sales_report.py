import argparse
import csv
from collections import defaultdict
from pathlib import Path

REQUIRED = ["date", "outlet", "category", "item", "quantity", "unit_price", "discount"]


def read_sales(path):
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        missing = [column for column in REQUIRED if column not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Missing columns: {', '.join(missing)}")

        rows = []
        for line_number, row in enumerate(reader, start=2):
            try:
                quantity = float(row["quantity"])
                unit_price = float(row["unit_price"])
                discount = float(row["discount"])
            except ValueError as exc:
                raise ValueError(f"Line {line_number}: quantity, unit_price, and discount must be numeric") from exc
            if quantity <= 0 or unit_price < 0 or discount < 0:
                raise ValueError(f"Line {line_number}: invalid quantity, price, or discount")
            net_sales = quantity * unit_price - discount
            if net_sales < 0:
                raise ValueError(f"Line {line_number}: discount exceeds line value")
            rows.append({**row, "quantity_value": quantity, "net_sales_value": net_sales})
    return rows


def summarize(rows, key_fields):
    totals = defaultdict(lambda: {"transactions": 0, "quantity": 0.0, "net_sales": 0.0})
    for row in rows:
        key = tuple(row[field] for field in key_fields)
        totals[key]["transactions"] += 1
        totals[key]["quantity"] += row["quantity_value"]
        totals[key]["net_sales"] += row["net_sales_value"]
    return totals


def write_summary(path, key_fields, totals):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(key_fields + ["transactions", "quantity", "net_sales"])
        for key, values in sorted(totals.items()):
            writer.writerow(list(key) + [
                values["transactions"],
                f"{values['quantity']:.2f}",
                f"{values['net_sales']:.2f}",
            ])


def main():
    parser = argparse.ArgumentParser(description="Summarize sales CSV data.")
    parser.add_argument("input_csv", help="Path to a sales CSV file")
    parser.add_argument("--output", default="reports", help="Folder for summary CSV files")
    args = parser.parse_args()

    rows = read_sales(args.input_csv)
    output = Path(args.output)
    write_summary(output / "daily_sales.csv", ["date"], summarize(rows, ["date"]))
    write_summary(output / "category_sales.csv", ["category"], summarize(rows, ["category"]))
    write_summary(output / "item_sales.csv", ["outlet", "item"], summarize(rows, ["outlet", "item"]))

    total_sales = sum(row["net_sales_value"] for row in rows)
    print(f"Transactions: {len(rows)}")
    print(f"Net sales: {total_sales:.2f}")
    print(f"Reports written to: {output.resolve()}")


if __name__ == "__main__":
    main()
