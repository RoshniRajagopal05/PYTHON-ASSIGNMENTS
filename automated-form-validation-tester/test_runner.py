
"""Run data-driven registration form validation tests with Playwright."""

import csv
import json
import os
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright


BASE_DIR = Path(__file__).resolve().parent
APP_DIR = BASE_DIR / "app"
FORM_PATH = APP_DIR / "registration.html"
TEST_DATA_PATH = BASE_DIR / "data" / "test_cases.json"

REPORTS_DIR = BASE_DIR / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"

CSV_REPORT = REPORTS_DIR / "test_results.csv"
HTML_REPORT = REPORTS_DIR / "test_report.html"


FIELD_SELECTORS = {
    "name": "#name",
    "email": "#email",
    "password": "#password",
    "confirm_password": "#confirm-password",
    "phone": "#phone",
}


def load_test_cases():
    """Load test cases from JSON."""
    with TEST_DATA_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def run_one_test(page, test_case):
    """Execute one test case and return its result."""

    test_id = test_case["test_id"]
    expected = test_case["expected"]

    screenshot_path = ""
    actual_outcome = "NOT_RUN"
    validation_messages = []
    error_details = ""
    status = "FAIL"

    try:
        # Load the registration form.
        page.set_content(
            FORM_PATH.read_text(encoding="utf-8")
        )

        # Fill registration form fields.
        for field_name, selector in FIELD_SELECTORS.items():
            page.locator(selector).fill(test_case[field_name])

        # Submit registration form.
        page.get_by_role(
            "button",
            name="Register"
        ).click()

        # Collect validation messages.
        validation_messages = page.locator(
            ".error"
        ).all_text_contents()

        validation_messages = [
            message.strip()
            for message in validation_messages
            if message.strip()
        ]

        # Check registration success.
        success_visible = page.locator(
            "#success-message"
        ).is_visible()

        registration_successful = (
            page.locator(
                "#registration-form"
            ).get_attribute("data-submitted") == "true"
        )

        # Determine actual application outcome.
        if success_visible and registration_successful:
            actual_outcome = "PASS"

        elif (
            validation_messages
            and not success_visible
            and not registration_successful
        ):
            actual_outcome = "FAIL_VALIDATION"

        else:
            actual_outcome = "UNEXPECTED_STATE"

        # Verify expected behavior.
        if expected == "PASS":

            assert actual_outcome == "PASS", (
                f"Expected successful registration, "
                f"got {actual_outcome}. "
                f"Messages: {validation_messages}"
            )

            assert not validation_messages, (
                f"Unexpected validation messages: "
                f"{validation_messages}"
            )

        elif expected == "FAIL_VALIDATION":

            assert actual_outcome == "FAIL_VALIDATION", (
                f"Expected validation to block submission, "
                f"got {actual_outcome}."
            )

            assert not success_visible, (
                "Invalid form displayed the success message."
            )

            assert not registration_successful, (
                "Invalid form was marked as submitted."
            )

        else:
            raise ValueError(
                f"Unsupported expected outcome: {expected}"
            )

        status = "PASS"

    except Exception as error:

        # Record unexpected test failure.
        status = "FAIL"
        error_details = (
            f"{type(error).__name__}: {error}"
        )

        # Capture screenshot for failed tests.
        SCREENSHOTS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        screenshot_file = (
            SCREENSHOTS_DIR / f"{test_id}_failure.png"
        )

        try:
            page.screenshot(
                path=str(screenshot_file),
                full_page=True
            )

            screenshot_path = (
                f"screenshots/{screenshot_file.name}"
            )

        except Exception as screenshot_error:
            error_details += (
                f" | Screenshot error: {screenshot_error}"
            )

    return {
        "test_id": test_id,
        "expected_outcome": expected,
        "actual_outcome": actual_outcome,
        "execution_status": status,
        "validation_messages": " | ".join(
            validation_messages
        ),
        "error_details": error_details,
        "screenshot": screenshot_path,
    }


def write_csv_report(results):
    """Generate CSV test report."""

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = [
        "test_id",
        "expected_outcome",
        "actual_outcome",
        "execution_status",
        "validation_messages",
        "error_details",
        "screenshot",
    ]

    with CSV_REPORT.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)


def write_html_report(results):
    """Generate HTML test report."""

    passed = sum(
        result["execution_status"] == "PASS"
        for result in results
    )

    failed = len(results) - passed

    rows = []

    for result in results:

        screenshot = (
            f'<a href="{result["screenshot"]}">'
            "View screenshot</a>"
            if result["screenshot"]
            else "—"
        )

        rows.append(
            "<tr>"
            f'<td>{result["test_id"]}</td>'
            f'<td>{result["expected_outcome"]}</td>'
            f'<td>{result["actual_outcome"]}</td>'
            f'<td class="{result["execution_status"].lower()}">'
            f'{result["execution_status"]}</td>'
            f'<td>{result["validation_messages"] or "—"}</td>'
            f'<td>{result["error_details"] or "—"}</td>'
            f"<td>{screenshot}</td>"
            "</tr>"
        )

    generated_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">

<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Form Validation Test Report</title>

<style>
body {{
    font-family: Arial, sans-serif;
    margin: 32px;
    background: #f5f7fb;
    color: #202938;
}}

h1 {{
    margin-bottom: 6px;
}}

.meta {{
    color: #64748b;
}}

.summary {{
    display: flex;
    gap: 14px;
    margin: 22px 0;
}}

.card {{
    padding: 16px 22px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 8px #0000000d;
}}

.card strong {{
    display: block;
    font-size: 25px;
}}

table {{
    width: 100%;
    border-collapse: collapse;
    background: white;
}}

th, td {{
    padding: 11px;
    border: 1px solid #e2e8f0;
    text-align: left;
    vertical-align: top;
}}

th {{
    background: #eaf0f8;
}}

.pass {{
    color: #15803d;
    font-weight: bold;
}}

.fail {{
    color: #dc2626;
    font-weight: bold;
}}

td {{
    font-size: 14px;
}}

a {{
    color: #1d4ed8;
}}
</style>

</head>

<body>

<h1>Automated Form Validation Test Report</h1>

<p class="meta">
Generated: {generated_at}
</p>

<div class="summary">

<div class="card">
Total tests
<strong>{len(results)}</strong>
</div>

<div class="card">
Passed
<strong class="pass">{passed}</strong>
</div>

<div class="card">
Failed
<strong class="fail">{failed}</strong>
</div>

</div>

<table>

<thead>
<tr>
<th>Test ID</th>
<th>Expected outcome</th>
<th>Actual outcome</th>
<th>Execution status</th>
<th>Validation messages</th>
<th>Error details</th>
<th>Screenshot</th>
</tr>
</thead>

<tbody>
{''.join(rows)}
</tbody>

</table>

</body>
</html>
"""

    HTML_REPORT.write_text(
        html,
        encoding="utf-8"
    )


def main():
    """Execute all test cases and generate reports."""

    test_cases = load_test_cases()
    results = []

    with sync_playwright() as playwright:

        chromium_path = os.getenv(
            "PLAYWRIGHT_CHROMIUM_EXECUTABLE"
        )

        launch_options = {
            "headless": True
        }

        if chromium_path:
            launch_options["executable_path"] = chromium_path
            launch_options["args"] = ["--no-sandbox"]

        browser = playwright.chromium.launch(
            **launch_options
        )

        for test_case in test_cases:

            page = browser.new_page(
                viewport={
                    "width": 1280,
                    "height": 900
                }
            )

            result = run_one_test(
                page,
                test_case
            )

            results.append(result)

            print(
                f'{result["test_id"]}: '
                f'{result["execution_status"]} '
                f'(expected={result["expected_outcome"]}, '
                f'actual={result["actual_outcome"]})'
            )

            page.close()

        browser.close()

    # Generate reports.
    write_csv_report(results)
    write_html_report(results)

    passed = sum(
        result["execution_status"] == "PASS"
        for result in results
    )

    failed = len(results) - passed

    print(
        f"\nTest execution complete: "
        f"{passed} passed, {failed} failed."
    )

    print(f"CSV report:  {CSV_REPORT}")
    print(f"HTML report: {HTML_REPORT}")

    if failed:
        print(
            f"Failure screenshots: {SCREENSHOTS_DIR}"
        )

    # Return non-zero exit code if tests fail.
    raise SystemExit(
        1 if failed else 0
    )


if __name__ == "__main__":
    main()
