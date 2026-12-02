
import csv
import re
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool

import chromadb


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


@tool
def get_price(
    package: str,
    travellers: int = 1
) -> str:
    """Get exact travel package price, duration and total cost."""

    package = normalize_package(package)

    if package not in CATALOGUE:
        return "Package not found."

    if travellers < 1:
        return "Traveller count must be at least 1."

    price = CATALOGUE[package]

    return (
        f"{package.title()}: Rs {price:,} per person, "
        f"{DURATION[package]} days. "
        f"Total for {travellers} travellers: "
        f"Rs {price * travellers:,}."
    )


@tool
def check_availability(
    package: str,
    travellers: int = 1
) -> str:
    """Check simulated travel package seat availability."""

    package = normalize_package(package)

    if package not in AVAILABILITY:
        return "Package not found."

    if travellers < 1:
        return "Traveller count must be at least 1."

    seats = AVAILABILITY[package]

    if travellers <= seats:
        return (
            f"Demo availability: {seats} seats. "
            f"Enough for {travellers} travellers."
        )

    return (
        f"Insufficient simulated availability. "
        f"Only {seats} seats available."
    )


# Persistent RAG knowledge base

with open(
    BASE_DIR / "business_facts.txt",
    encoding="utf-8"
) as file:

    business_knowledge = file.read()


chunks = []

for line in business_knowledge.splitlines():

    line = line.strip()

    if re.match(r"^\d+\.\s+", line):

        chunks.append(
            re.sub(r"^\d+\.\s+", "", line)
        )


client = chromadb.PersistentClient(
    path=str(BASE_DIR / "data" / "chroma")
)

faq = client.get_or_create_collection(
    name="voyagemind_faq"
)

faq.upsert(
    ids=[
        f"fact_{i+1:02d}"
        for i in range(len(chunks))
    ],
    documents=chunks
)


@tool
def search_faq(question: str) -> str:
    """
    Search travel packages, policies, booking requirements,
    cancellation, insurance, hotels, flights and languages.
    """

    keywords = [
        "what travel packages",
        "which packages",
        "available packages",
        "packages are available",
        "list packages",
        "international packages",
        "international travel packages",
        "destinations"
    ]

    if any(
        word in question.lower()
        for word in keywords
    ):

        return "\n".join(
            f"{package.title()}: Rs {price:,}, "
            f"{DURATION[package]} days."
            for package, price in CATALOGUE.items()
        ) + "\nDubai Discovery is the international package."

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results["documents"][0]

    if not documents:
        return "No supporting information found."

    return "\n".join(documents)


def save_booking(booking: dict) -> None:
    """Save an owner-approved demo booking to CSV."""

    BOOKINGS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    is_new = (
        not BOOKINGS_FILE.exists()
        or BOOKINGS_FILE.stat().st_size == 0
    )

    with open(
        BOOKINGS_FILE,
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


def count_bookings() -> int:

    if not BOOKINGS_FILE.exists():
        return 0

    with open(
        BOOKINGS_FILE,
        encoding="utf-8"
    ) as file:

        return sum(
            1 for _ in csv.DictReader(file)
        )
