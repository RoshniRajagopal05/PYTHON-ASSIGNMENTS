import requests


def collect_api_products(api_url):
    """Collect product records from a JSON API."""
    response = requests.get(api_url, timeout=10)
    response.raise_for_status()
    payload = response.json()

    records = []
    for item in payload.get("products", []):
        records.append({
            "product_name": item.get("product_name", ""),
            "brand": item.get("brand", ""),
            "price": item.get("price", ""),
            "product_url": item.get("product_url", ""),
            "source": "Source 1 - JSON API",
        })
    return records
