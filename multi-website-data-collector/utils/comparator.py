import re
from collections import defaultdict


def _key(value):
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def build_price_comparison(products):
    """Return only product/brand pairs found on at least two sources."""
    grouped = defaultdict(list)
    for product in products:
        grouped[(_key(product["product_name"]), _key(product["brand"]))].append(product)

    report = []
    for records in grouped.values():
        distinct_sources = {record["source"] for record in records}
        if len(distinct_sources) < 2:
            continue

        prices = [record["price"] for record in records]
        cheapest = min(records, key=lambda record: record["price"])
        report.append({
            "product_name": records[0]["product_name"],
            "brand": records[0]["brand"],
            "number_of_sources": len(distinct_sources),
            "lowest_price_inr": min(prices),
            "highest_price_inr": max(prices),
            "price_difference_inr": round(max(prices) - min(prices), 2),
            "cheapest_source": cheapest["source"],
            "cheapest_product_url": cheapest["product_url"],
        })
    return report
