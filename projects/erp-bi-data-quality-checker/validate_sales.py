import csv
import sys
from datetime import datetime
from pathlib import Path

REQUIRED = ["transaction_id", "date", "outlet", "item", "quantity", "net_sales"]


def validate(path):
    errors = []
    warnings = []
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        missing = [column for column in REQUIRED if column not in (reader.fieldnames or [])]
        if missing:
            return [f"Missing required columns: {', '.join(missing)}"], warnings, 0

        seen_ids = set()
        row_count = 0
        for line_number, row in enumerate(reader, start=2):
            row_count += 1
            for column in REQUIRED:
                if not (row.get(column) or "").strip():
                    errors.append(f"Line {line_number}: {column} is blank")

            transaction_id = (row.get("transaction_id") or "").strip()
            if transaction_id:
                if transaction_id in seen_ids:
                    errors.append(f"Line {line_number}: duplicate transaction_id {transaction_id}")
                seen_ids.add(transaction_id)

            try:
                datetime.strptime((row.get("date") or "").strip(), "%Y-%m-%d")
            except ValueError:
                errors.append(f"Line {line_number}: date must use YYYY-MM-DD")

            try:
                quantity = float(row.get("quantity", ""))
                if quantity <= 0:
                    errors.append(f"Line {line_number}: quantity must be greater than zero")
            except ValueError:
                errors.append(f"Line {line_number}: quantity must be numeric")

            try:
                net_sales = float(row.get("net_sales", ""))
                if net_sales < 0:
                    errors.append(f"Line {line_number}: net_sales cannot be negative")
            except ValueError:
                errors.append(f"Line {line_number}: net_sales must be numeric")

            if row.get("outlet", "").strip() and row.get("item", "").strip():
                continue
            warnings.append(f"Line {line_number}: incomplete business dimensions")

    return errors, warnings, row_count


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/sales.csv")
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 2

    errors, warnings, rows = validate(path)
    print(f"Rows checked: {rows}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for issue in errors + warnings:
        print(f"- {issue}")
    if not errors:
        print("Validation passed.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
