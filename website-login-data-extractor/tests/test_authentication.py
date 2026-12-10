import unittest

from automation.browser import start_browser
from automation.authentication import login, is_authenticated
from automation.config import BASE_URL, TEST_USERNAME


class AuthenticationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.playwright, cls.browser, cls.context, cls.page = (
            start_browser()
        )

    @classmethod
    def tearDownClass(cls):

        cls.context.close()
        cls.browser.close()
        cls.playwright.stop()

    def test_valid_login(self):

        result = login(self.page)

        self.assertTrue(result)

        self.assertTrue(
            is_authenticated(self.page)
        )

    def test_invalid_login(self):

        self.page.goto(
            f"{BASE_URL}/login"
        )

        self.page.get_by_test_id(
            "username"
        ).fill(TEST_USERNAME)

        self.page.get_by_test_id(
            "password"
        ).fill("WrongPassword123")

        self.page.get_by_test_id(
            "login-button"
        ).click()

        self.assertTrue(
            self.page.get_by_test_id(
                "login-error"
            ).is_visible()
        )

        self.assertFalse(
            is_authenticated(self.page)
        )


if __name__ == "__main__":
    unittest.main()