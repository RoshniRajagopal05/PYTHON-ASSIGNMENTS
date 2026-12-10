import re
from decimal import Decimal, InvalidOperation


def normalize_price(value):
    """Convert common INR price strings into a numeric rupee amount."""
    if value is None:
        raise ValueError("Price is missing")

    cleaned = re.sub(r"[^\d.]", "", str(value).replace(",", ""))
    if not cleaned:
        raise ValueError(f"Invalid price: {value!r}")

    try:
        amount = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid price: {value!r}") from exc

    return float(amount.quantize(Decimal("0.01")))


def standardize_name(value):
    """Trim excess whitespace and apply consistent title casing."""
    return " ".join(str(value or "").split()).title()


def normalize_products(products):
    normalized = []
    for item in products:
        try:
            normalized.append({
                "product_name": standardize_name(item.get("product_name")),
                "brand": standardize_name(item.get("brand")),
                "price": normalize_price(item.get("price")),
                "product_url": str(item.get("product_url", "")).strip(),
                "source": str(item.get("source", "")).strip(),
            })
        except (ValueError, TypeError) as exc:
            print(f"[WARNING] Skipping invalid product record: {exc}")
    return normalized
