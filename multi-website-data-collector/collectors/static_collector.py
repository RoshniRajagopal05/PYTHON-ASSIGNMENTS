import requests
from bs4 import BeautifulSoup


def collect_static_products(page_url):
    """Parse product cards from a static HTML page."""
    response = requests.get(page_url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    records = []
    for card in soup.select(".product-card"):
        link = card.select_one("a.product-link")
        name = card.select_one(".product-name")
        brand = card.select_one(".brand")
        price = card.select_one(".price")

        if not all([link, name, brand, price]):
            continue

        records.append({
            "product_name": name.get_text(" ", strip=True),
            "brand": brand.get_text(" ", strip=True),
            "price": price.get_text(" ", strip=True),
            "product_url": link.get("href", ""),
            "source": "Source 2 - Static HTML",
        })
    return records
