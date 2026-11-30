import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

load_dotenv(ROOT_DIR / ".env")
if not os.getenv("GROQ_API_KEY"):
    raise RuntimeError("Set GROQ_API_KEY in the repository root .env file.")

MODEL = "openai/gpt-oss-20b"

llm = ChatGroq(
    model=MODEL,
    temperature=0.2,
    max_retries=3
)

print("VoyageMind AI initialized successfully")

import gspread

gc = gspread.service_account(
    filename=str(ROOT_DIR / "credentials.json")
)

SHEET_ID = os.getenv("SPREADSHEET_ID")
if not SHEET_ID:
    raise RuntimeError("Set SPREADSHEET_ID in the repository root .env file.")

sh = gc.open_by_key(SHEET_ID)

ws = sh.sheet1

print("Connected to VoyageMind AI Bookings")

# Keep disabled for automated evaluation. Production needs independent approval checks.
ENABLE_BOOKING_WRITES = False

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

print("Travel catalogue loaded successfully")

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


from langchain.tools import tool

@tool
def get_price(package: str, travellers: int = 1) -> str:
    """
    Calculate the total travel package price in rupees.
    Use this tool whenever a customer asks for package
    prices or total travel costs.
    """

    package = package.lower().strip()

    if package not in CATALOGUE:
        return "Package not found in our catalogue."

    if travellers < 1:
        return "Traveller count must be at least 1."

    price = CATALOGUE[package]
    total = price * travellers

    return (
        f"{package.title()}: "
        f"Rs {price:,} per person, "
        f"{DURATION[package]} days. "
        f"Total for {travellers} travellers: "
        f"Rs {total:,}."
    )

@tool
def check_availability(
    package: str,
    travellers: int = 1
) -> str:
    """
    Check simulated seat availability for a travel package.
    Use when a customer asks whether enough seats
    are available for their group.
    """

    package = normalize_package(package)

    if package not in AVAILABILITY:
        return "Package not found."

    if travellers < 1:
        return "Traveller count must be at least 1."

    seats = AVAILABILITY[package]

    if seats >= travellers:
        return (
            f"Demo availability: {package.title()} has "
            f"{seats} seats. Enough for {travellers} travellers."
        )

    return (
        f"Insufficient demo seats. Only {seats} "
        f"seats are available for {package.title()}."
    )

from typing import Literal
from datetime import date

from pydantic import (
    BaseModel,
    Field,
    ValidationError
)

class Booking(BaseModel):

    name: str = Field(min_length=1)

    package: Literal[
        "goa explorer",
        "kerala escape",
        "manali adventure",
        "jaipur heritage",
        "dubai discovery"
    ]

    travellers: int = Field(ge=1)

    travel_date: date


print("Booking validation model created.")

@tool
def log_booking(
    name: str,
    package: str,
    travellers: int,
    travel_date: str
) -> str:
    """
    Save a customer-approved travel booking request
    to Google Sheets.

    Use only after collecting all required details
    and receiving explicit customer approval.
    This saves a pending request, not a confirmed booking.
    """

    try:

        booking = Booking(
            name=name.strip(),
            package=normalize_package(package),
            travellers=travellers,
            travel_date=travel_date
        )

    except ValidationError as error:

        return f"Invalid booking details: {error}"

    if booking.travel_date < date.today():

        return "Travel date cannot be in the past."

    if AVAILABILITY[booking.package] < booking.travellers:

        return "Insufficient simulated seats."

    total = (
        CATALOGUE[booking.package]
        * booking.travellers
    )

    # Local evaluation must never write booking records.
    if not ENABLE_BOOKING_WRITES:
        return "Demo only: booking writes are disabled. No request was saved."

    try:

        ws.append_row([
            booking.name,
            booking.package.title(),
            booking.travellers,
            booking.travel_date.isoformat(),
            total,
            "Pending Approval"
        ])

    except Exception as error:

        return (
            "Google Sheets write could not be verified. "
            "Check the sheet before retrying."
        )

    return (
        f"Booking request saved for {booking.name}. "
        f"Package: {booking.package.title()}. "
        f"Travellers: {booking.travellers}. "
        f"Date: {booking.travel_date}. "
        f"Total: Rs {total:,}. "
        f"Status: Pending Approval."
    )


print("Booking tool created successfully.")


with open(BASE_DIR / "business_facts.txt", encoding="utf-8") as file:

    business_knowledge = file.read()

print(business_knowledge)

print("\nKnowledge file loaded successfully")

import re

chunks = []

for line in business_knowledge.splitlines():

    line = line.strip()

    if re.match(r"^\d+\.\s+", line):

        fact = re.sub(r"^\d+\.\s+", "", line)

        chunks.append(fact)

if not chunks:
    raise ValueError("No numbered business facts found in business_facts.txt.")

print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks, start=1):

    print(f"\nChunk {i}:")
    print(chunk)

import chromadb

client = chromadb.Client()

faq = client.get_or_create_collection(
    name="voyagemind_faq"
)

print("ChromaDB collection created successfully")

ids = [
    f"fact_{i+1:02d}"
    for i in range(len(chunks))
]

metadata = [
    {
        "source": "business_facts.txt",
        "fact_number": i+1
    }
    for i in range(len(chunks))
]

faq.upsert(
    ids=ids,
    documents=chunks,
    metadatas=metadata
)

print("Total facts stored:", faq.count())

print("Knowledge indexing completed successfully")

data = faq.get(
    ids=["fact_03"],
    include=[
        "documents",
        "embeddings",
        "metadatas"
    ]
)

print("Document:")
print(data["documents"][0])

vector = data["embeddings"][0]

print("\nEmbedding dimensions:", len(vector))

print("\nFirst 10 embedding values:")
print(vector[:10])

print("\nMetadata:")
print(data["metadatas"][0])

question = "How much money do I need for a Goa holiday?"

results = faq.query(
    query_texts=[question],
    n_results=3
)

print("Customer question:")
print(question)

print("\nTop 3 retrieved facts:")

for i, document in enumerate(
    results["documents"][0],
    start=1
):

    print(f"\nResult {i}:")
    print(document)

    print("Distance:", results["distances"][0][i-1])

from langchain.tools import tool

@tool
def search_faq(question: str) -> str:
    """
    Search VoyageMind AI business knowledge and FAQs.

    Use for questions about booking requirements,
    cancellation policies, hotel and flight inclusions,
    itinerary customization, booking approval,
    package information and supported languages.

    Retrieve relevant facts before answering policy
    questions. Use get_price for exact price calculations
    and check_availability for simulated seat availability.
    """

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results["documents"][0]

    if not documents:
        return "No supporting business information found."

    return "\n".join(documents)


print("RAG search tool created successfully")

questions = [
    "Can I cancel my travel booking?",
    "What details are required to book a trip?",
    "Is my booking confirmed immediately?"
]

for question in questions:

    print("\nQUESTION:", question)

    answer = search_faq.invoke({
        "question": question
    })

    print("RETRIEVED FACTS:")
    print(answer)

    print("-" * 50)

SYSTEM = """
ROLE:
You are the friendly travel assistant for VoyageMind AI.

RULES:
1. Always use get_price for package prices and totals.

2. Use check_availability for simulated seat availability.

3. Use search_faq for business facts, policies,
   booking requirements and frequently asked questions.

4. Answer policy questions only using retrieved facts.

5. If retrieved facts do not support an answer, say:
   "I'll check with the travel consultant."

6. Never invent prices, policies or availability.

7. Before saving a booking request, collect the customer
   name, package, traveller count and travel date.

8. Show booking details and total price and obtain
   explicit customer approval before using log_booking.

9. All saved requests have Pending Approval status.
   Never claim an actual booking is confirmed.

10. Remember customer details within the current
    conversation.

FORMAT:
Reply in under 60 words.
Be friendly and professional.
Respond in English or Telugu matching the customer.
"""

print("Day 5 system prompt created successfully")

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

memory = InMemorySaver()

TOOLS = [
    get_price,
    check_availability,
    log_booking,
    search_faq
]

agent = create_agent(
    model=llm,
    tools=TOOLS,
    system_prompt=SYSTEM,
    checkpointer=memory
)

print("VoyageMind AI RAG agent created successfully")

print("\nRegistered tools:")

for t in TOOLS:
    print(t.name)

def chat(thread_id: str, text: str) -> str:

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:

        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": text
                    }
                ]
            },
            config=config
        )

        return result["messages"][-1].content

    except Exception as error:

        print("Agent error:", error)

        return (
            "Sorry, something went wrong. "
            "Please try again."
        )


print("Thread-based conversation memory initialized")

print(chat(
    "ravi",
    "Hi, my name is Ravi. I want to visit Goa "
    "with two friends."
))

print(chat(
    "priya",
    "Hello, my name is Priya. I am planning "
    "a Kerala trip with my sister."
))

print("RAVI'S CONVERSATION:")

print(chat(
    "ravi",
    "What is my name, where am I travelling "
    "and how many travellers are there?"
))

print("\nPRIYA'S CONVERSATION:")

print(chat(
    "priya",
    "What is my name, where am I travelling "
    "and how many travellers are there?"
))

print(chat(
    "new_customer",
    "What is my name and which trip did I select?"
))

print(chat(
    "ravi",
    "What will be the total cost of my trip?"
))

print("\n")

print(chat(
    "priya",
    "What will be the total cost of my trip?"
))

print("\n")

print(chat(
    "ravi",
    "Are flights included in my package?"
))

rag_questions = [
    "What happens after you save my reservation request?",

    "What information should I give you to arrange a holiday?",

    "Can I get my money back if I decide not to travel?",

    "Can customers communicate in Telugu?",

    "Can I arrange a trip for a date that has already passed?"
]

for i, question in enumerate(rag_questions, start=1):

    print(f"\nTEST {i}")

    print("Customer:", question)

    print(
        "VoyageMind AI:",
        chat(f"rag_test_{i}", question)
    )

    print("-" * 50)

unknown_questions = [
    "Do you provide travel insurance?",

    "Do you offer a 50 percent student discount?",

    "Can I pay using monthly EMI?",

    "Do you arrange Maldives honeymoon packages?",

    "What is your office address?"
]

for i, question in enumerate(
    unknown_questions,
    start=1
):

    print("\nQUESTION:", question)

    response = chat(
        f"unknown_test_{i}",
        question
    )

    print("ANSWER:", response)

config = {
    "configurable": {
        "thread_id": "ravi"
    }
}

state = agent.get_state(config)

print("RAVI'S CONVERSATION STATE\n")

for message in state.values["messages"]:

    message.pretty_print()

from langchain_core.messages import AIMessage, ToolMessage

model_calls = 0
tool_calls = 0

for message in state.values["messages"]:

    if isinstance(message, AIMessage):

        model_calls += 1
        tool_calls += len(message.tool_calls)

print("RAVI'S THREAD SUMMARY")

print(
    "Total messages:",
    len(state.values["messages"])
)

print("Model responses:", model_calls)

print("Tool calls:", tool_calls)



import csv

with open(BASE_DIR / "tests.csv", encoding="utf-8") as file:

    test_rows = list(csv.DictReader(file))

print("Total test cases:", len(test_rows))
if len(test_rows) != 18:
    raise ValueError("Day-5/tests.csv must contain the 18 Day 5 test questions.")

for i, row in enumerate(test_rows, start=1):

    print(
        i,
        row["question"],
        "->",
        row["must_include"]
    )

evaluation_agent = create_agent(
    model=llm,
    tools=[
        get_price,
        check_availability,
        search_faq
    ],
    system_prompt=SYSTEM + """
    This is an evaluation session.
    Do not save bookings.
    Explain booking requirements when asked.
    """,
    checkpointer=InMemorySaver()
)

print("Evaluation agent created successfully")

import uuid

def run_tests(path=BASE_DIR / "tests.csv") -> float:

    with open(path, encoding="utf-8") as file:

        rows = list(csv.DictReader(file))

    passed = 0

    for i, row in enumerate(rows, start=1):

        question = row["question"]

        expected = row["must_include"]

        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4())
            }
        }

        try:

            result = evaluation_agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": question
                        }
                    ]
                },
                config=config
            )

            answer = result["messages"][-1].content

            normalized_answer = (
                answer.lower().replace(",", "")
            )

            normalized_expected = (
                expected.lower().replace(",", "")
            )

            success = (
                normalized_expected
                in normalized_answer
            )

        except Exception as error:

            answer = f"Error: {error}"
            success = False

        if success:

            passed += 1

        print(f"\nTEST {i}")

        print("Question:", question)

        print("Answer:", answer)

        print("Expected keyword:", expected)

        print(
            "Result:",
            "PASS" if success else "FAIL"
        )

        print("-" * 50)

    pass_rate = (
        passed / len(rows) * 100
        if rows else 0
    )

    print("\nFINAL TEST RESULTS")

    print("Total tests:", len(rows))

    print("Passed:", passed)

    print("Failed:", len(rows) - passed)

    print(f"Pass rate: {pass_rate:.2f}%")

    return pass_rate

final_pass_rate = run_tests()

if final_pass_rate >= 80:

    print("\nSIGN-OFF TARGET ACHIEVED")

else:

    print("\nPROMPT IMPROVEMENT REQUIRED")

print(normalize_package("Goa"))
print(normalize_package("Kerala"))
print(normalize_package("Dubai Discovery"))

@tool
def get_price(package: str, travellers: int = 1) -> str:
    """
    Calculate exact travel package prices and duration.
    Accepts full package names or short destination names
    such as Goa, Kerala, Manali, Jaipur and Dubai.
    Use whenever the customer asks about prices,
    package costs or trip duration.
    """

    package = normalize_package(package)

    if package not in CATALOGUE:
        return "Package not found in our catalogue."

    if travellers < 1:
        return "Traveller count must be at least 1."

    price = CATALOGUE[package]
    total = price * travellers

    return (
        f"{package.title()}: "
        f"Rs {price:,} per person, "
        f"{DURATION[package]} days. "
        f"Total for {travellers} travellers: "
        f"Rs {total:,}."
    )


print(get_price.invoke({
    "package": "Goa",
    "travellers": 1
}))

@tool
def search_faq(question: str) -> str:
    """
    Search VoyageMind AI business facts and FAQs.

    Use for package lists, available destinations,
    international packages, booking policies,
    cancellation rules, hotel inclusions,
    flight inclusions, booking approval,
    supported languages and other business questions.
    """

    query = question.lower()

    catalogue_keywords = [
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
        keyword in query
        for keyword in catalogue_keywords
    ):

        catalogue_facts = [
            f"{package.title()}: "
            f"Rs {price:,} per person, "
            f"{DURATION[package]} days."
            for package, price in CATALOGUE.items()
        ]

        return "\n".join(catalogue_facts) + (
            "\nDubai Discovery is the international package."
            "\nHotel, flight and tour inclusions are not verified."
        )

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results["documents"][0]

    if not documents:
        return "No supporting information found."

    return "\n".join(documents)


print("Improved RAG search tool created")

IMPROVED_SYSTEM = SYSTEM + """

STRICT ADDITIONAL RULES:

1. For questions asking which packages are available,
   use search_faq and list the available packages.

2. Short destination names refer to their corresponding
   catalogue packages:
   Goa means Goa Explorer.
   Kerala means Kerala Escape.
   Manali means Manali Adventure.
   Jaipur means Jaipur Heritage.
   Dubai means Dubai Discovery.

3. Never claim that packages include flights, hotels,
   meals, insurance or guided tours unless explicitly
   supported by retrieved business facts.

4. Never promise confirmation emails, SMS messages,
   refunds or notifications unless verified. Do not promise a future
   follow-up, forwarding, or confirmation delivery that the tools cannot perform.

5. Do not treat general travel industry knowledge
   as verified VoyageMind AI information.

6. When information is missing or uncertain, say:
   "I'll check with the travel consultant."

7. A booking request is not an actual confirmed booking.

8. For international package questions, mention
   Dubai Discovery without inventing inclusions.
"""

print("Improved system prompt ready")

agent = create_agent(
    model=llm,
    tools=[
        get_price,
        check_availability,
        log_booking,
        search_faq
    ],
    system_prompt=IMPROVED_SYSTEM,
    checkpointer=InMemorySaver()
)

evaluation_agent = create_agent(
    model=llm,
    tools=[
        get_price,
        check_availability,
        search_faq
    ],
    system_prompt=IMPROVED_SYSTEM + """
    This is an evaluation session.
    Do not save bookings.
    """,
    checkpointer=InMemorySaver()
)

print("Both agents updated successfully")

problem_questions = [
    "What travel packages are available?",
    "What is the price of the Goa package?",
    "Do you offer international travel packages?",
    "How can I confirm my travel booking?"
]

for i, question in enumerate(
    problem_questions,
    start=1
):

    result = evaluation_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config={
            "configurable": {
                "thread_id": str(uuid.uuid4())
            }
        }
    )

    print(f"\nTEST {i}")
    print("Question:", question)
    print("Answer:", result["messages"][-1].content)
    print("-" * 50)

improved_pass_rate = run_tests()

print("\nPERFORMANCE COMPARISON")

print(f"Original pass rate: {final_pass_rate:.2f}%")

print(f"Improved pass rate: {improved_pass_rate:.2f}%")

print(
    f"Improvement: "
    f"{improved_pass_rate - final_pass_rate:.2f} "
    "percentage points"
)

if improved_pass_rate >= 80:
    print("SIGN-OFF TARGET ACHIEVED")
else:
    print("FURTHER IMPROVEMENT REQUIRED")

