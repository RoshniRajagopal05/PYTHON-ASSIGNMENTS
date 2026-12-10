import argparse

from automation.config import validate_config

from automation.browser import start_browser

from automation.authentication import (
    login,
    is_authenticated,
    logout
)

from automation.extractor import (
    extract_reports,
    save_to_csv
)

from automation.session import (
    save_session,
    clear_session,
    session_exists
)


def run_automation(reuse_session=False, keep_session=False):

    playwright = None
    browser = None
    context = None

    try:

        validate_config()

        print("\n========== WEBSITE AUTOMATION ==========\n")

        print("[INFO] Starting browser")

        playwright, browser, context, page = (
            start_browser(
                reuse_session=reuse_session
            )
        )

        # STEP 1: Check existing authentication.

        authenticated = False

        if reuse_session and session_exists():

            print("[INFO] Checking saved session")

            authenticated = is_authenticated(page)

            if authenticated:

                print("[SUCCESS] Existing session reused")

            else:

                print("[WARNING] Session expired or invalid")

                clear_session()

        # STEP 2: Login if necessary.

        if not authenticated:

            print("[INFO] Performing fresh login")

            if not login(page):

                print("[ERROR] Unable to authenticate")

                return False

            authenticated = True

        # STEP 3: Save authenticated session.

        save_session(context)

        # STEP 4: Verify dashboard access.

        if not is_authenticated(page):

            print("[ERROR] Dashboard access failed")

            clear_session()

            return False

        # STEP 5: Extract dashboard records.

        reports = extract_reports(page)

        if not reports:

            print("[WARNING] No data extracted")

        else:

            save_to_csv(reports)

        # STEP 6: Logout unless session retention requested.

        if keep_session:

            print(
                "[INFO] Session retained for future reuse"
            )

        else:

            logout(page)

            # A logged-out session should not be reused.

            clear_session()

        print("\n========== AUTOMATION COMPLETED ==========\n")

        return True

    except Exception as error:

        print(f"[ERROR] Automation failed: {error}")

        return False

    finally:

        if context:
            context.close()

        if browser:
            browser.close()

        if playwright:
            playwright.stop()


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Website Login and Data Extraction"
    )

    parser.add_argument(
        "--reuse-session",
        action="store_true",
        help="Reuse previously saved browser session"
    )

    parser.add_argument(
        "--keep-session",
        action="store_true",
        help="Keep the authenticated session after extraction"
    )

    args = parser.parse_args()

    success = run_automation(
        reuse_session=args.reuse_session,
        keep_session=args.keep_session
    )

    if not success:
        raise SystemExit(1)