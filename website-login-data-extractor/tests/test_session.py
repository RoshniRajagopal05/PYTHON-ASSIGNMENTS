import unittest

from automation.browser import start_browser
from automation.authentication import login, is_authenticated
from automation.session import (
    save_session,
    session_exists,
    clear_session
)


class SessionTests(unittest.TestCase):

    def test_session_persistence(self):

        playwright, browser, context, page = (
            start_browser()
        )

        try:

            result = login(page)

            self.assertTrue(result)

            save_session(context)

            self.assertTrue(
                session_exists()
            )

        finally:

            context.close()
            browser.close()
            playwright.stop()

        # Open a new browser context using saved state.

        playwright, browser, context, page = (
            start_browser(reuse_session=True)
        )

        try:

            self.assertTrue(
                is_authenticated(page)
            )

        finally:

            context.close()
            browser.close()
            playwright.stop()

        clear_session()


if __name__ == "__main__":
    unittest.main()