from playwright.sync_api import sync_playwright


def collect_dynamic_products(page_url):
    """Open a JavaScript-rendered page and extract rendered product cards."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(page_url, wait_until="networkidle", timeout=20000)
            page.locator(".product-card").first.wait_for(state="visible", timeout=10000)

            records = page.locator(".product-card").evaluate_all("""
                cards => cards.map(card => ({
                    product_name: card.querySelector(".product-name")?.textContent?.trim() || "",
                    brand: card.querySelector(".brand")?.textContent?.trim() || "",
                    price: card.querySelector(".price")?.textContent?.trim() || "",
                    product_url: card.querySelector("a.product-link")?.href || ""
                }))
            """)

            return [{
                **item,
                "source": "Source 3 - JavaScript HTML",
            } for item in records]
        finally:
            browser.close()
