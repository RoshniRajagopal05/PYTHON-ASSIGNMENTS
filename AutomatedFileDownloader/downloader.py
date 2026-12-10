
import csv
import mimetypes
import os
from pathlib import Path
from urllib.parse import urlparse, unquote

import requests


BASE_DIR = Path(__file__).resolve().parent

DOWNLOAD_DIR = BASE_DIR / "Downloads"
REPORT_DIR = BASE_DIR / "reports"

DOWNLOAD_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

CHUNK_SIZE = 8192
TIMEOUT = 30
MAX_RETRIES = 3


def validate_url(url):
    try:
        parsed = urlparse(url.strip())

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and bool(parsed.hostname)
        )

    except ValueError:
        return False


def read_download_urls(input_file):
    input_path = Path(input_file)

    if not input_path.is_file():
        raise FileNotFoundError(input_path)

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


def get_file_extension(url, content_type):
    """Determine extension using URL first, then Content-Type."""

    parsed = urlparse(url)
    extension = Path(unquote(parsed.path)).suffix.lower()

    if extension and len(extension) <= 10:
        return extension

    content_type = (content_type or "").split(";")[0].strip().lower()

    extension = mimetypes.guess_extension(content_type)

    if extension:
        return extension

    return ".bin"


def generate_filename(url, supplied_filename, content_type):
    """Generate a safe filename."""

    if supplied_filename:
        filename = Path(supplied_filename).name
    else:
        parsed = urlparse(url)
        filename = unquote(Path(parsed.path).name)

    if not filename:
        filename = "download"

    if not Path(filename).suffix:
        filename += get_file_extension(url, content_type)

    return filename


def download_file(session, url, supplied_filename=None):
    """Download one file using streamed requests."""

    if not validate_url(url):
        raise ValueError("Invalid URL")

    response = session.get(
        url,
        stream=True,
        timeout=TIMEOUT
    )

    try:
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        filename = generate_filename(
            url,
            supplied_filename,
            content_type
        )

        destination = DOWNLOAD_DIR / filename

        if destination.exists():
            return {
                "filename": filename,
                "status": "SKIPPED_ALREADY_EXISTS",
                "size": destination.stat().st_size
            }

        temporary_file = destination.with_name(
            destination.name + ".part"
        )

        downloaded_size = 0

        try:
            with open(temporary_file, "wb") as file:

                for chunk in response.iter_content(
                    chunk_size=CHUNK_SIZE
                ):

                    if chunk:
                        file.write(chunk)
                        downloaded_size += len(chunk)

            expected_size = response.headers.get("Content-Length")

            if expected_size is not None:
                if downloaded_size != int(expected_size):
                    raise IOError("Downloaded file size mismatch")

            if destination.exists():
                raise FileExistsError(
                    "Destination file already exists."
                )

            os.replace(temporary_file, destination)

            return {
                "filename": filename,
                "status": "SUCCESS",
                "size": downloaded_size
            }

        finally:
            if temporary_file.exists():
                temporary_file.unlink()

    finally:
        response.close()


def run_downloads(input_file):

    downloads = read_download_urls(input_file)

    with requests.Session() as session:

        for item in downloads:

            try:
                result = download_file(
                    session,
                    item["url"],
                    item["filename"]
                )

                print(
                    f"[{result['status']}] "
                    f"{result['filename']} "
                    f"({result['size']} bytes)"
                )

            except Exception as error:
                print(f"[FAILED] {item['url']}: {error}")


if __name__ == "__main__":

    input_file = BASE_DIR / "sample_data" / "downloads.csv"

    run_downloads(input_file)
