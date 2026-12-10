
import csv
import argparse
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)


# -----------------------------------
# Configuration
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "data" / "jobs.csv"

START_URL = "http://127.0.0.1:8000/index.html"

FIELDS = [
    "job_id",
    "title",
    "company",
    "location",
    "description",
    "experience",
    "posted_date",
    "application_url"
]


# -----------------------------------
# Read existing CSV records
# -----------------------------------

def load_existing_jobs():

    existing_jobs = {}

    if not CSV_FILE.exists():
        return existing_jobs

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:
            job_id = row.get("job_id")

            if job_id:
                existing_jobs[job_id] = row

    return existing_jobs


# -----------------------------------
# Extract text safely
# -----------------------------------

def get_text(card, selector):

    try:
        return card.locator(selector).inner_text().strip()

    except Exception:
        return ""


# -----------------------------------
# Extract individual job
# -----------------------------------

def extract_job(card, page_url):

    job_id = card.get_attribute("data-job-id")

    if not job_id:
        print("[SKIPPED] Job without job_id")
        return None

    try:
        apply_link = card.locator("a.apply-link").get_attribute("href")

        if not apply_link:
            raise ValueError("Application URL is missing")

        job = {
            "job_id": job_id,
            "title": get_text(card, ".job-title"),
            "company": get_text(card, ".company"),
            "location": get_text(card, ".location"),
            "description": get_text(card, ".description"),
            "experience": get_text(card, ".experience"),
            "posted_date": get_text(card, ".posted-date"),
            "application_url": urljoin(page_url, apply_link)
        }

        # Check essential fields
        if not job["title"] or not job["company"]:
            print(f"[SKIPPED] Incomplete job: {job_id}")
            return None

        return job

    except Exception as error:
        print(f"[ERROR] Extracting {job_id}: {error}")
        return None


# -----------------------------------
# Save new jobs into CSV
# -----------------------------------

def save_new_jobs(new_jobs):

    CSV_FILE.parent.mkdir(parents=True, exist_ok=True)

    file_exists = CSV_FILE.exists() and CSV_FILE.stat().st_size > 0

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(file, fieldnames=FIELDS)

        if not file_exists:
            writer.writeheader()

        writer.writerows(new_jobs)

    print(f"[SUCCESS] {len(new_jobs)} new jobs saved.")


# -----------------------------------
# Collect jobs with pagination
# -----------------------------------

def collect_jobs():

    existing_jobs = load_existing_jobs()

    known_ids = set(existing_jobs.keys())

    new_jobs = []

    visited_pages = set()

    current_url = START_URL

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=True)

        page = browser.new_page()

        try:

            while current_url:

                if current_url in visited_pages:
                    print("[WARNING] Pagination loop detected.")
                    break

                visited_pages.add(current_url)

                print(f"\n[PAGE] Visiting: {current_url}")

                try:
                    page.goto(
                        current_url,
                        wait_until="domcontentloaded",
                        timeout=15000
                    )

                    page.locator(".job-card").first.wait_for(
                        state="visible",
                        timeout=10000
                    )

                except PlaywrightTimeoutError:
                    print(f"[WARNING] Page loading timeout: {current_url}")
                    break

                cards = page.locator(".job-card")

                card_count = cards.count()

                print(f"[INFO] Found {card_count} jobs.")

                for index in range(card_count):

                    try:
                        card = cards.nth(index)

                        job = extract_job(card, page.url)

                        if not job:
                            continue

                        job_id = job["job_id"]

                        if job_id in known_ids:
                            print(f"[DUPLICATE] {job_id} already exists.")
                            continue

                        new_jobs.append(job)

                        # Prevent duplicates within this collection too
                        known_ids.add(job_id)

                        print(f"[NEW JOB] {job['title']}")

                    except Exception as error:
                        print(f"[ERROR] Processing job: {error}")

                # Find the next page
                next_link = page.locator("a.next-page")

                if next_link.count() > 0:

                    href = next_link.first.get_attribute("href")

                    if href:
                        current_url = urljoin(page.url, href)
                    else:
                        current_url = None

                else:
                    current_url = None

        except Exception as error:
            print(f"[ERROR] Collector failed: {error}")

        finally:
            browser.close()

    if new_jobs:
        save_new_jobs(new_jobs)
    else:
        print("[INFO] No new jobs discovered.")

    print("\n========== COLLECTION SUMMARY ==========")

    all_jobs = load_existing_jobs()

    print(f"New jobs collected: {len(new_jobs)}")
    print(f"Total stored jobs: {len(all_jobs)}")


# -----------------------------------
# Filter jobs
# -----------------------------------

def filter_jobs(title=None, location=None):

    all_jobs = load_existing_jobs()

    filtered_jobs = list(all_jobs.values())

    if title:
        filtered_jobs = [
            job for job in filtered_jobs
            if title.lower() in job["title"].lower()
        ]

    if location:
        filtered_jobs = [
            job for job in filtered_jobs
            if location.lower() in job["location"].lower()
        ]

    print("\n========== FILTERED JOBS ==========")

    for job in filtered_jobs:

        print(
            f"\n{job['job_id']} - {job['title']}\n"
            f"Company: {job['company']}\n"
            f"Location: {job['location']}\n"
            f"Experience: {job['experience']}\n"
            f"Apply: {job['application_url']}"
        )

    print(f"\nMatching jobs: {len(filtered_jobs)}")
    print(f"Total stored jobs: {len(all_jobs)}")


# -----------------------------------
# Main program
# -----------------------------------

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Playwright Job Listing Collector"
    )

    parser.add_argument(
        "--collect",
        action="store_true",
        help="Collect jobs from the mock portal"
    )

    parser.add_argument(
        "--title",
        type=str,
        help="Filter jobs by title"
    )

    parser.add_argument(
        "--location",
        type=str,
        help="Filter jobs by location"
    )

    args = parser.parse_args()

    if args.collect:
        collect_jobs()

    elif args.title or args.location:
        filter_jobs(
            title=args.title,
            location=args.location
        )

    else:
        all_jobs = load_existing_jobs()

        print(f"Total stored jobs: {len(all_jobs)}")
        print("Use --collect to collect jobs.")
        print("Use --title or --location to filter jobs.")
