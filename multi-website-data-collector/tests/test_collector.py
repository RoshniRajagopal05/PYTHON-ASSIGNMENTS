import unittest

from utils.normalizer import normalize_price, standardize_name, normalize_products
from utils.comparator import build_price_comparison


class NormalizerTests(unittest.TestCase):
    def test_price_with_rupee_symbol_and_comma(self):
        self.assertEqual(normalize_price("₹2,199"), 2199.0)

    def test_price_with_decimal(self):
        self.assertEqual(normalize_price("INR 1,499.50"), 1499.5)

    def test_standardize_name(self):
        self.assertEqual(standardize_name("  wireless   HEADPHONES "), "Wireless Headphones")

    def test_invalid_price_raises(self):
        with self.assertRaises(ValueError):
            normalize_price("not available")


class ComparisonTests(unittest.TestCase):
    def test_matching_product_across_sources(self):
        products = normalize_products([
            {"product_name": "Wireless Headphones", "brand": "SoundMax", "price": "2199",
             "product_url": "https://one.test/item", "source": "API"},
            {"product_name": " wireless headphones ", "brand": "soundmax", "price": "1999",
             "product_url": "https://two.test/item", "source": "HTML"},
            {"product_name": "Mouse", "brand": "ClickCo", "price": "500",
             "product_url": "https://three.test/item", "source": "HTML"},
        ])
        report = build_price_comparison(products)
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]["lowest_price_inr"], 1999.0)
        self.assertEqual(report[0]["price_difference_inr"], 200.0)
        self.assertEqual(report[0]["cheapest_source"], "HTML")


if __name__ == "__main__":
    unittest.main()
