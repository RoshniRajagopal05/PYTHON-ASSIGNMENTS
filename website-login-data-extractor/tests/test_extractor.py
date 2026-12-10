import unittest
import csv

from automation.browser import start_browser
from automation.authentication import login
from automation.extractor import extract_reports, save_to_csv
from automation.config import CSV_PATH


class ExtractorTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.playwright, cls.browser, cls.context, cls.page = (
            start_browser()
        )

        if not login(cls.page):
            raise RuntimeError("Test login failed")

    @classmethod
    def tearDownClass(cls):

        cls.context.close()
        cls.browser.close()
        cls.playwright.stop()

    def test_extract_reports(self):

        reports = extract_reports(self.page)

        self.assertEqual(len(reports), 3)

        self.assertEqual(
            reports[0]["report_id"],
            "R001"
        )

        self.assertEqual(
            reports[0]["title"],
            "Monthly Sales Report"
        )

    def test_save_csv(self):

        reports = extract_reports(self.page)

        result = save_to_csv(reports)

        self.assertTrue(result)

        with open(
            CSV_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            saved_reports = list(reader)

        self.assertEqual(
            len(saved_reports),
            3
        )


if __name__ == "__main__":
    unittest.main()