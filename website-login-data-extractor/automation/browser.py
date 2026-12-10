from playwright.sync_api import sync_playwright

from automation.config import HEADLESS, SESSION_PATH


def start_browser(reuse_session=False):

    playwright = sync_playwright().start()

    browser = playwright.chromium.launch(
        headless=HEADLESS
    )

    context_options = {}

    if reuse_session and SESSION_PATH.exists():

        context_options["storage_state"] = str(
            SESSION_PATH
        )

    context = browser.new_context(
        **context_options
    )

    page = context.new_page()

    return playwright, browser, context, page