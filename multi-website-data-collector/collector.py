import argparse
from pathlib import Path

from collectors.api_collector import collect_api_products
from collectors.static_collector import collect_static_products
from collectors.dynamic_collector import collect_dynamic_products
from utils.normalizer import normalize_products
from utils.exporter import export_products
from utils.comparator import build_price_comparison

BASE_URL = "http://127.0.0.1:8000"
DATA_DIR = Path(__file__).parent / "data"


def run_collection(simulate_failure=None):
    """Run each source independently; one failure never blocks other sources."""
    products = []
    source_results = {}

    api_url = f"{BASE_URL}/api/products"
    if simulate_failure == "api":
        api_url = f"{BASE_URL}/api/does-not-exist"

    jobs = [
        ("api", lambda: collect_api_products(api_url)),
        ("static", lambda: collect_static_products(f"{BASE_URL}/static-products")),
        ("dynamic", lambda: collect_dynamic_products(f"{BASE_URL}/dynamic-products")),
    ]

    for source_name, collector in jobs:
        try:
            records = collector()
            products.extend(records)
            source_results[source_name] = f"success ({len(records)} records)"
            print(f"[SUCCESS] {source_name}: collected {len(records)} products")
        except Exception as exc:
            source_results[source_name] = f"failed ({exc})"
            print(f"[ERROR] {source_name}: {exc}")

    normalized = normalize_products(products)
    DATA_DIR.mkdir(exist_ok=True)
    products_path = DATA_DIR / "products.csv"
    comparison_path = DATA_DIR / "price_comparison.csv"

    export_products(normalized, products_path)
    comparisons = build_price_comparison(normalized)
    export_products(comparisons, comparison_path)

    print(f"\nCollected records: {len(normalized)}")
    print(f"Products CSV: {products_path}")
    print(f"Price comparison CSV: {comparison_path}")
    print("\nSource summary:")
    for name, result in source_results.items():
        print(f"  {name}: {result}")

    return normalized, comparisons, source_results


def main():
    parser = argparse.ArgumentParser(description="Collect technology products from three local sources.")
    parser.add_argument(
        "--simulate-failure",
        choices=["api"],
        help="Simulate an unavailable API while allowing other sources to run.",
    )
    args = parser.parse_args()
    run_collection(simulate_failure=args.simulate_failure)


if __name__ == "__main__":
    main()
