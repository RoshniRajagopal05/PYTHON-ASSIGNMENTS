import csv

from automation.config import CSV_PATH


def extract_reports(page):

    rows = page.get_by_test_id(
        "report-row"
    )

    reports = []

    for index in range(rows.count()):

        row = rows.nth(index)

        report = {
            "report_id": row.locator(
                '[data-field="report_id"]'
            ).inner_text(),

            "title": row.locator(
                '[data-field="title"]'
            ).inner_text(),

            "department": row.locator(
                '[data-field="department"]'
            ).inner_text(),

            "status": row.locator(
                '[data-field="status"]'
            ).inner_text()
        }

        reports.append(report)

    print(
        f"[SUCCESS] Extracted {len(reports)} reports"
    )

    return reports


def save_to_csv(reports):

    if not reports:
        print("[WARNING] No records available")
        return False

    CSV_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = [
        "report_id",
        "title",
        "department",
        "status"
    ]

    with open(
        CSV_PATH,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(reports)

    print(
        f"[SUCCESS] CSV saved: {CSV_PATH}"
    )

    return True