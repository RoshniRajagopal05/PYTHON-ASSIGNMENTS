
import csv
from pathlib import Path
from urllib.parse import urlparse, unquote


BASE_DIR = Path(__file__).resolve().parent

DOWNLOAD_DIR = BASE_DIR / "Downloads"
REPORT_DIR = BASE_DIR / "reports"

DOWNLOAD_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


def validate_url(url):
    """Validate the URL format."""

    try:
        parsed = urlparse(url.strip())

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and bool(parsed.hostname)
        )

    except ValueError:
        return False


def generate_filename(url, supplied_filename=None):
    """Generate a meaningful filename from the input."""

    if supplied_filename:
        filename = Path(supplied_filename.strip()).name
    else:
        parsed = urlparse(url)
        filename = unquote(Path(parsed.path).name)

    if not filename:
        filename = "download"

    return filename


def read_download_urls(input_file):
    """Read URLs from CSV or TXT files."""

    input_path = Path(input_file)

    if not input_path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    downloads = []

    if input_path.suffix.lower() == ".csv":

        with open(input_path, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames or "url" not in reader.fieldnames:
                raise ValueError("CSV must contain a 'url' column.")

            for row in reader:
                url = (row.get("url") or "").strip()
                filename = (row.get("filename") or "").strip()

                if url:
                    downloads.append({
                        "url": url,
                        "filename": filename or None
                    })

    elif input_path.suffix.lower() == ".txt":

        with open(input_path, "r", encoding="utf-8") as file:
            for line in file:

                url = line.strip()

                if not url or url.startswith("#"):
                    continue

                downloads.append({
                    "url": url,
                    "filename": None
                })

    else:
        raise ValueError("Only CSV and TXT files are supported.")

    return downloads


if __name__ == "__main__":

    input_file = BASE_DIR / "sample_data" / "downloads.csv"

    downloads = read_download_urls(input_file)

    for item in downloads:

        print("URL:", item["url"])

        print(
            "Filename:",
            generate_filename(
                item["url"],
                item["filename"]
            )
        )

        print("Valid:", validate_url(item["url"]))
        print("-" * 40)
