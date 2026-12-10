from urllib.parse import urljoin

from bs4 import BeautifulSoup


class ScrapingError(Exception):
    """Raised when the page cannot be parsed into product records."""


def scrape_products(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select(".product-card")
    products = []
    warnings = []

    if not cards:
        raise ScrapingError("No elements with the '.product-card' class were found.")

    for index, card in enumerate(cards, start=1):
        try:
            product_id = card.get("data-product-id")
            name_element = card.select_one(".product-name")
            price_element = card.select_one(".price")
            link_element = card.select_one("a.product-link")
            availability_element = card.select_one(".availability")

            if not product_id or not name_element or not price_element or not link_element:
                raise ValueError("Missing product ID, name, price, or product link.")

            raw_price = price_element.get_text(strip=True)
            cleaned_price = raw_price.replace(",", "").replace("₹", "").replace("$", "").strip()
            price = float(cleaned_price)

            if price < 0:
                raise ValueError("Price cannot be negative.")

            product_url = urljoin(page_url, link_element.get("href", "").strip())
            if not product_url:
                raise ValueError("Product link is empty.")

            availability = (
                availability_element.get_text(" ", strip=True)
                if availability_element else "Unknown"
            )

            products.append({
                "product_id": product_id.strip(),
                "name": name_element.get_text(" ", strip=True),
                "price": price,
                "availability": availability,
                "product_url": product_url,
            })
        except (ValueError, TypeError) as exc:
            warnings.append(f"Skipped product card {index}: {exc}")

    return products, warnings
