
import csv
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

load_dotenv(ROOT_DIR / ".env")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

CATALOGUE = {
    "goa explorer": 12999,
    "kerala escape": 18999,
    "manali adventure": 21999,
    "jaipur heritage": 9999,
    "dubai discovery": 49999
}

DURATION = {
    "goa explorer": 4,
    "kerala escape": 5,
    "manali adventure": 6,
    "jaipur heritage": 3,
    "dubai discovery": 5
}

AVAILABILITY = {
    "goa explorer": 10,
    "kerala escape": 8,
    "manali adventure": 5,
    "jaipur heritage": 12,
    "dubai discovery": 4
}

BOOKINGS_FILE = BASE_DIR / "data" / "bookings.csv"

FIELDNAMES = [
    "name",
    "package",
    "travellers",
    "travel_date",
    "total",
    "status"
]


def normalize_package(package: str) -> str:

    package = package.lower().strip()

    aliases = {
        "goa": "goa explorer",
        "kerala": "kerala escape",
        "manali": "manali adventure",
        "jaipur": "jaipur heritage",
        "dubai": "dubai discovery"
    }

    return aliases.get(package, package)


def save_booking(
    booking: dict,
    path=BOOKINGS_FILE
) -> None:
    """Append one approved demo booking to a CSV file."""

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    is_new = (
        not path.exists()
        or path.stat().st_size == 0
    )

    with open(
        path,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES
        )

        if is_new:
            writer.writeheader()

        writer.writerow(booking)


def count_bookings(path=BOOKINGS_FILE) -> int:

    path = Path(path)

    if not path.exists():
        return 0

    with open(
        path,
        encoding="utf-8"
    ) as file:

        return sum(
            1 for _ in csv.DictReader(file)
        )
