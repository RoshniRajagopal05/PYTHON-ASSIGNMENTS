def compare_price(previous_price, current_price):
    """Compare two prices and return the difference and a readable status."""
    if previous_price is None:
        return {"difference": None, "status": "First Record"}

    difference = round(float(current_price) - float(previous_price), 2)

    if difference > 0:
        status = "Price Increased"
    elif difference < 0:
        status = "Price Decreased"
    else:
        status = "Price Unchanged"

    return {"difference": difference, "status": status}
