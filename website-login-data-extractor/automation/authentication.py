from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from automation.config import (
    BASE_URL,
    TEST_USERNAME,
    TEST_PASSWORD,
    SESSION_PATH
)


def is_authenticated(page):

    page.goto(
        f"{BASE_URL}/dashboard"
    )

    try:

        page.get_by_test_id(
            "dashboard-title"
        ).wait_for(
            state="visible",
            timeout=5000
        )

        return True

    except PlaywrightTimeoutError:

        return False


def login(page):

    page.goto(
        f"{BASE_URL}/login"
    )

    page.get_by_test_id(
        "username"
    ).fill(TEST_USERNAME)

    page.get_by_test_id(
        "password"
    ).fill(TEST_PASSWORD)

    page.get_by_test_id(
        "login-button"
    ).click()

    try:

        page.get_by_test_id(
            "dashboard-title"
        ).wait_for(
            state="visible",
            timeout=5000
        )

        print("[SUCCESS] Login successful")

        return True

    except PlaywrightTimeoutError:

        error = page.locator(
            '[data-testid="login-error"]'
        )

        if error.is_visible():

            print("[ERROR] Invalid login credentials")

        else:

            print("[ERROR] Authentication failed")

        return False


def logout(page):

    if "/dashboard" not in page.url:
        return False

    page.get_by_test_id(
        "logout-button"
    ).click()

    try:

        page.get_by_test_id(
            "username"
        ).wait_for(
            state="visible",
            timeout=5000
        )

        print("[SUCCESS] Logged out successfully")

        return True

    except PlaywrightTimeoutError:

        print("[ERROR] Logout verification failed")

        return False