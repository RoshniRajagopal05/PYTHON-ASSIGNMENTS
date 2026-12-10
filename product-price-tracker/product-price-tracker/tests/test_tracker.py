import csv
import tempfile
import unittest
from pathlib import Path

from price_tracker import compare_price
from scraper import scrape_products, ScrapingError
from storage import load_latest_prices, save_records
from app import validate_url


FIXTURE = Path(__file__).resolve().parents[1] / "sample_product.html"


class PriceTrackerTests(unittest.TestCase):
    def test_scrapes_all_three_products(self):
        html = FIXTURE.read_text(encoding="utf-8")
        products, warnings = scrape_products(html, "http://localhost:8000/sample_product.html")
        self.assertEqual(len(products), 3)
        self.assertEqual(products[0]["name"], "Wireless Headphones")
        self.assertEqual(products[0]["price"], 2199)
        self.assertEqual(products[2]["availability"], "Out of Stock")
        self.assertEqual(warnings, [])

    def test_price_decreased(self):
        self.assertEqual(compare_price(2499, 2199),
                         {"difference": -300.0, "status": "Price Decreased"})

    def test_price_increased(self):
        self.assertEqual(compare_price(2000, 2200),
                         {"difference": 200.0, "status": "Price Increased"})

    def test_price_unchanged(self):
        self.assertEqual(compare_price(599, 599),
                         {"difference": 0.0, "status": "Price Unchanged"})

    def test_first_record(self):
        self.assertEqual(compare_price(None, 599)["status"], "First Record")

    def test_missing_product_cards(self):
        with self.assertRaises(ScrapingError):
            scrape_products("<html><body>No products</body></html>", "http://localhost")

    def test_invalid_url(self):
        with self.assertRaises(ValueError):
            validate_url("not-a-url")

    def test_csv_append_and_latest_price(self):
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "history.csv"
            record = {
                "product_id": "P001", "name": "Headphones", "price": 2199,
                "availability": "In Stock", "product_url": "http://localhost/item",
                "collected_at": "2026-12-10T10:00:00+05:30",
            }
            save_records([record], csv_path)
            latest = load_latest_prices(csv_path)
            self.assertEqual(latest["P001"], 2199)
            with csv_path.open(encoding="utf-8") as file:
                self.assertEqual(len(list(csv.DictReader(file))), 1)


if __name__ == "__main__":
    unittest.main()
