import csv
from pathlib import Path


def export_products(records, output_path):
    """Export dictionaries to CSV, including a header for empty datasets."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if records:
        fieldnames = list(records[0].keys())
    elif output_path.name == "price_comparison.csv":
        fieldnames = [
            "product_name", "brand", "number_of_sources",
            "lowest_price_inr", "highest_price_inr",
            "price_difference_inr", "cheapest_source", "cheapest_product_url"
        ]
    else:
        fieldnames = ["product_name", "brand", "price", "product_url", "source"]

    with output_path.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
