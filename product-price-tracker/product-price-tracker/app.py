import argparse
from urllib.parse import urlparse

import requests

from scraper import scrape_products, ScrapingError
from price_tracker import compare_price
from storage import load_latest_prices, save_records


def validate_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Enter a valid http:// or https:// product page URL.")


def run(url, history_file="price_history.csv"):
    validate_url(url)

    try:
        response = requests.get(
            url,
            headers={"User-Agent": "ProductPriceTracker/1.0 (educational project)"},
            timeout=15,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise RuntimeError("The request timed out. Try again.") from exc
    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(f"Website returned an HTTP error: {exc}") from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Could not fetch the webpage: {exc}") from exc

    products, warnings = scrape_products(response.text, url)
    if not products:
        raise ScrapingError("No valid products were found on this page.")

    previous_prices = load_latest_prices(history_file)
    records = []

    print("\\nPRODUCT PRICE TRACKER")
    print("=" * 65)

    for product in products:
        previous = previous_prices.get(product["product_id"])
        result = compare_price(previous, product["price"])

        print(f"Product          : {product['name']}")
        print(f"Current price    : {product['price']:.2f}")
        print(f"Availability     : {product['availability']}")
        print(f"Product URL      : {product['product_url']}")
        print(f"Previous price   : {previous if previous is not None else 'No history'}")
        print(f"Price difference : {result['difference'] if result['difference'] is not None else 'N/A'}")
        print(f"Status           : {result['status']}")
        print("-" * 65)

        records.append({
            **product,
            "collected_at": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        })

    save_records(records, history_file)
    print(f"Saved {len(records)} price record(s) to {history_file}.")

    for warning in warnings:
        print(f"WARNING: {warning}")


def main():
    parser = argparse.ArgumentParser(description="Track product prices from a product listing page.")
    parser.add_argument("url", help="Product page URL (use the local fixture URL for testing)")
    parser.add_argument("--history", default="price_history.csv", help="CSV history file")
    args = parser.parse_args()

    try:
        run(args.url, args.history)
    except (ValueError, RuntimeError, ScrapingError) as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
