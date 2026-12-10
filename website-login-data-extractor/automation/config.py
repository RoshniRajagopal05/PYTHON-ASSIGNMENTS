import os

from pathlib import Path
from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(ROOT_DIR / ".env")


TEST_USERNAME = os.getenv("TEST_USERNAME")
TEST_PASSWORD = os.getenv("TEST_PASSWORD")

BASE_URL = os.getenv(
    "BASE_URL",
    "http://127.0.0.1:5000"
)

HEADLESS = os.getenv(
    "HEADLESS",
    "false"
).lower() == "true"


SESSION_DIR = ROOT_DIR / "session"

SESSION_PATH = SESSION_DIR / "auth_state.json"

OUTPUT_DIR = ROOT_DIR / "output"

CSV_PATH = OUTPUT_DIR / "reports.csv"


def validate_config():

    if not TEST_USERNAME:
        raise ValueError(
            "TEST_USERNAME is missing from .env"
        )

    if not TEST_PASSWORD:
        raise ValueError(
            "TEST_PASSWORD is missing from .env"
        )

    SESSION_DIR.mkdir(exist_ok=True)

    OUTPUT_DIR.mkdir(exist_ok=True)