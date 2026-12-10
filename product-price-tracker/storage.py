import csv
import os

FIELDNAMES = [
    "product_id", "name", "price", "availability",
    "product_url", "collected_at"
]


def load_latest_prices(csv_file):
    """Return the latest known price for each stable product ID."""
    latest = {}
    if not os.path.exists(csv_file):
        return latest

    with open(csv_file, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                latest[row["product_id"]] = float(row["price"])
            except (KeyError, TypeError, ValueError):
                continue
    return latest


def save_records(records, csv_file):
    """Append records; create the CSV with a header when it does not exist."""
    file_exists = os.path.exists(csv_file) and os.path.getsize(csv_file) > 0

    with open(csv_file, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerows(records)
