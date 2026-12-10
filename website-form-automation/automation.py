from __future__ import annotations

import argparse
import csv
import json
import threading
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent
SITE_DIR = BASE_DIR / "site"
REPORT_DIR = BASE_DIR / "reports"
SCREENSHOT_DIR = BASE_DIR / "screenshots"
REPORT_PATH = REPORT_DIR / "submission_report.csv"
REQUIRED_FIELDS = {
    "record_id", "name", "email", "gender", "course",
    "date_of_birth", "agree_terms", "document"
}


def parse_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def load_records(input_path: Path) -> list[dict[str, Any]]:
    """Load registration records from a JSON array or CSV file."""
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    suffix = input_path.suffix.lower()
    if suffix == ".json":
        with input_path.open(encoding="utf-8") as file:
            records = json.load(file)
    elif suffix == ".csv":
        with input_path.open(newline="", encoding="utf-8-sig") as file:
            records = list(csv.DictReader(file))
    else:
        raise ValueError("Input must be a .json or .csv file")

    if not isinstance(records, list):
        raise ValueError("The input file must contain a list/array of records")

    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Record {index} must be a JSON object / CSV row")
        missing = REQUIRED_FIELDS - record.keys()
        if missing:
            raise ValueError(f"Record {index} is missing fields: {', '.join(sorted(missing))}")
        record["agree_terms"] = parse_bool(record["agree_terms"])
    return records


def start_local_server(port: int) -> tuple[ThreadingHTTPServer, threading.Thread]:
    handler = lambda *args, **kwargs: SimpleHTTPRequestHandler(  # noqa: E731
        *args, directory=str(SITE_DIR), **kwargs
    )
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def append_report(record_id: str, status: str, timestamp: str, error_message: str = "") -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    write_header = not REPORT_PATH.exists() or REPORT_PATH.stat().st_size == 0
    with REPORT_PATH.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["record_id", "status", "timestamp", "error_message"]
        )
        if write_header:
            writer.writeheader()
        writer.writerow({
            "record_id": record_id,
            "status": status,
            "timestamp": timestamp,
            "error_message": error_message,
        })


def submit_record(page, record: dict[str, Any], index: int, base_url: str) -> tuple[str, str]:
    record_id = str(record["record_id"])
    try:
        page.goto(base_url, wait_until="domcontentloaded")
        page.locator("#open-registration").click()
        page.locator("#registration-form").wait_for(state="visible")

        page.locator("#name").fill(str(record["name"]))
        page.locator("#email").fill(str(record["email"]))
        page.get_by_label(str(record["gender"]), exact=True).check()
        page.locator("#course").select_option(label=str(record["course"]))
        page.locator("#date_of_birth").fill(str(record["date_of_birth"]))

        terms = page.locator("#agree_terms")
        if parse_bool(record["agree_terms"]):
            terms.check()
        else:
            terms.uncheck()

        document_path = (BASE_DIR / str(record["document"])).resolve()
        if not document_path.is_file():
            raise FileNotFoundError(f"Upload document not found: {document_path}")
        page.locator("#document").set_input_files(str(document_path))

        page.locator("#submit-button").click()
        success = page.locator("#success-message")
        failure = page.locator("#error-message")
        try:
            success.wait_for(state="visible", timeout=4000)
            SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            screenshot_path = SCREENSHOT_DIR / f"{record_id}.png"
            page.screenshot(path=str(screenshot_path), full_page=True)
            return "SUCCESS", ""
        except PlaywrightTimeoutError:
            if failure.is_visible():
                return "FAILED", failure.inner_text().strip()
            return "FAILED", "Success confirmation was not displayed"

    except Exception as exc:
        return "FAILED", f"{type(exc).__name__}: {exc}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Automate local registration form submissions")
    parser.add_argument("--input", default="data/registrations.json", help="Input .json or .csv path")
    parser.add_argument("--port", type=int, default=8765, help="Local test server port")
    parser.add_argument("--headed", action="store_true", help="Show the browser while running")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.is_absolute():
        input_path = BASE_DIR / input_path
    records = load_records(input_path)
    if not records:
        print("No registration records found.")
        return

    server, _ = start_local_server(args.port)
    base_url = f"http://127.0.0.1:{args.port}/index.html"
    print(f"Local registration site: {base_url}")
    print(f"Processing {len(records)} registration record(s)...")

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=not args.headed)
            page = browser.new_page()
            for index, record in enumerate(records, start=1):
                record_id = str(record["record_id"])
                status, error = submit_record(page, record, index, base_url)
                timestamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
                append_report(record_id, status, timestamp, error)
                print(f"[{index}/{len(records)}] {record_id}: {status}" + (f" — {error}" if error else ""))
            browser.close()
    finally:
        server.shutdown()
        server.server_close()

    print(f"\nReport: {REPORT_PATH}")
    print(f"Successful-submission screenshots: {SCREENSHOT_DIR}")


if __name__ == "__main__":
    main()
