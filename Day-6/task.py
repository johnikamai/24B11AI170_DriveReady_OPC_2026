# -*- coding: utf-8 -*-
"""Day 6 - VoyageMind AI LangGraph workflow."""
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

print("Day 6 LLM initialized successfully")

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

print("VoyageMind AI catalogue loaded")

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
def get_price(
    package: str,
    travellers: int = 1
) -> str:
    """
    Calculate exact package prices, totals and duration.
    Accepts full package names or short destination names
    such as Goa, Kerala, Manali, Jaipur and Dubai.
    Use for questions about prices, costs or duration.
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


print("Pricing tool ready")

@tool
def check_availability(
    package: str,
    travellers: int = 1
) -> str:
    """
    Check simulated seat availability for a package.
    Accepts short destination names and full package names.
    Does not represent real travel inventory.
    """

    package = normalize_package(package)

    if package not in AVAILABILITY:
        return "Package not found."

    if travellers < 1:
        return "Traveller count must be at least 1."

    seats = AVAILABILITY[package]

    if seats >= travellers:

        return (
            f"Demo availability: "
            f"{package.title()} has {seats} seats. "
            f"Enough for {travellers} travellers."
        )

    return (
        f"Insufficient demo seats. "
        f"Only {seats} seats are available."
    )


print("Availability tool ready")

print(get_price.invoke({
    "package": "Goa",
    "travellers": 3
}))

print(check_availability.invoke({
    "package": "Goa",
    "travellers": 3
}))

print(check_availability.invoke({
    "package": "Dubai",
    "travellers": 6
}))



import re

with open(
    BASE_DIR / "business_facts.txt",
    encoding="utf-8"
) as file:

    business_knowledge = file.read()

chunks = []

for line in business_knowledge.splitlines():

    line = line.strip()

    if re.match(r"^\d+\.\s+", line):

        fact = re.sub(
            r"^\d+\.\s+",
            "",
            line
        )

        chunks.append(fact)

print("Total knowledge chunks:", len(chunks))

import chromadb

client = chromadb.Client()

faq = client.get_or_create_collection(
    name="voyagemind_faq"
)

ids = [
    f"fact_{i+1:02d}"
    for i in range(len(chunks))
]

faq.upsert(
    ids=ids,
    documents=chunks
)

print("Knowledge facts stored:", faq.count())

@tool
def search_faq(question: str) -> str:
    """
    Search VoyageMind AI business facts and policies.
    Use for package lists, available destinations,
    international packages, booking requirements,
    cancellation, hotels, flights, itinerary customization
    and supported languages.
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
            "\nHotel, flight and tour inclusions "
            "are not verified."
        )

    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results["documents"][0]

    if not documents:
        return "No supporting information found."

    return "\n".join(documents)


print("RAG search tool initialized")

from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

class Intent(BaseModel):

    intent: Literal[
        "booking",
        "faq",
        "other"
    ] = Field(
        description="Customer message classification"
    )


CLASSIFIER_PROMPT = """
You are an intent classifier for VoyageMind AI.

Classify the customer message into exactly one category.

booking:
The customer explicitly wants to book or reserve a trip.

faq:
The customer asks about prices, availability, packages,
duration, travel insurance, cancellation or business policies.

other:
Greetings or questions unrelated to the travel business.

Examples:

"What is the Goa package price?" -> faq
"Book Goa for three people" -> booking
"Do you provide travel insurance?" -> faq
"Good morning" -> other
"Who invented the telephone?" -> other

Return only a valid JSON object.

Example output:
{{"intent": "faq"}}

Do not include explanations or additional fields.
"""

classifier_prompt = ChatPromptTemplate.from_messages([
    ("system", CLASSIFIER_PROMPT),
    ("human", "{message}")
])

structured_classifier = llm.with_structured_output(
    Intent,
    method="json_mode"
)

classifier = classifier_prompt | structured_classifier

print("Improved intent classifier initialized")

messages = [

    "What is the price of Goa Explorer?",

    "I want to book Kerala for two people.",

    "Good morning!",

    "Do you provide travel insurance?",

    "Reserve Dubai Discovery for my family.",

    "Who invented the telephone?"
]

for message in messages:

    try:

        result = classifier.invoke({
            "message": message
        })

        print("Message:", message)

        print("Intent:", result.intent)

    except Exception as error:

        print("Message:", message)

        print("Classification failed:", error)

    print("-" * 50)

def plain_router(message: str) -> str:

    intent = classifier.invoke({
        "message": message
    }).intent

    print("Detected intent:", intent)

    if intent == "faq":

        return "Routing to FAQ Agent"

    elif intent == "booking":

        return "Routing to Booking Agent"

    else:

        return "Routing to Other Handler"

router_tests = [
    "How much does the Goa package cost?",
    "Book Manali Adventure for 4 people.",
    "Hello!",
    "What is your cancellation policy?"
]

for message in router_tests:

    print("\nCustomer:", message)

    print(plain_router(message))

    print("-" * 50)

from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class TravelState(TypedDict):

    message: str
    intent: str
    reply: str


print("TravelState defined successfully")

sample_state: TravelState = {
    "message": "What is the Goa package price?",
    "intent": "",
    "reply": ""
}

print("Initial State:")

print(sample_state)

sample_state["intent"] = "faq"

print("\nAfter Classification:")

print(sample_state)

sample_state["reply"] = (
    "Goa Explorer costs Rs 12,999 per person."
)

print("\nFinal State:")

print(sample_state)

FAQ_PROMPT = """
ROLE:
You are the FAQ assistant for VoyageMind AI.

RESPONSIBILITIES:
Answer customer questions about travel packages,
prices, duration, availability and business policies.

RULES:
1. Use get_price for exact prices and duration.
2. Use check_availability for simulated availability.
3. Use search_faq for package lists and policies.
4. Answer only using verified tool results.
5. Never invent prices, packages or policies.
6. Never claim unverified hotel, flight or tour inclusions.
7. If information is unavailable, say:
   "I'll check with the travel consultant."
8. Never create or confirm bookings.
9. Never promise emails or notifications.

FORMAT:
Reply in under 60 words.
Be friendly and professional.
Respond in English or Telugu.
"""

print("FAQ agent prompt created")

from langchain.agents import create_agent

faq_agent = create_agent(

    model=llm,

    tools=[
        get_price,
        check_availability,
        search_faq
    ],

    system_prompt=FAQ_PROMPT
)

print("FAQ Agent created successfully")

result = faq_agent.invoke({

    "messages": [

        {
            "role": "user",

            "content": (
                "What is the total cost of "
                "Goa Explorer for 3 travellers?"
            )
        }
    ]
})

print(result["messages"][-1].content)

BOOKING_PROMPT = """
ROLE:
You are the booking assistant for VoyageMind AI.

RESPONSIBILITIES:
Help customers prepare travel booking requests.

REQUIRED DETAILS:
1. Customer name
2. Travel package
3. Number of travellers
4. Travel date

RULES:
1. Ask for any missing booking details.
2. Use get_price to calculate exact totals.
3. Use check_availability to check simulated seats.
4. Traveller count must be a positive integer.
5. Do not accept past travel dates.
6. Never invent packages or prices.
7. Present booking details for customer review.
8. Do not save or confirm bookings in this workflow.
9. Actual bookings require business-owner verification
   and approval.
10. Never claim payment or booking has been completed.

FORMAT:
Reply in under 60 words.
Be friendly and professional.
Respond in English or Telugu.
"""

print("Booking agent prompt created")

booking_agent = create_agent(

    model=llm,

    tools=[
        get_price,
        check_availability
    ],

    system_prompt=BOOKING_PROMPT
)

print("Booking Agent created successfully")

result = booking_agent.invoke({

    "messages": [

        {
            "role": "user",

            "content": (
                "Hi, I am Ravi. I want to book "
                "Goa Explorer for 3 travellers."
            )
        }
    ]
})

print(result["messages"][-1].content)

result = booking_agent.invoke({

    "messages": [

        {
            "role": "user",

            "content": (
                "My name is Ravi. I want to book "
                "Goa Explorer for 3 travellers "
                "on January 20, 2027."
            )
        }
    ]
})

print(result["messages"][-1].content)

def classify(state: TravelState) -> dict:

    result = classifier.invoke({
        "message": state["message"]
    })

    return {
        "intent": result.intent
    }


print("Classifier node created")

def ask_agent(agent, message: str) -> str:

    result = agent.invoke({

        "messages": [

            {
                "role": "user",
                "content": message
            }
        ]
    })

    return result["messages"][-1].content

def answer_faq(state: TravelState) -> dict:

    response = ask_agent(
        faq_agent,
        state["message"]
    )

    return {
        "reply": response
    }


print("FAQ node created")

def take_booking(state: TravelState) -> dict:

    response = ask_agent(
        booking_agent,
        state["message"]
    )

    return {
        "reply": response
    }


print("Booking node created")

def other(state: TravelState) -> dict:

    return {

        "reply": (
            "Hello from VoyageMind AI! "
            "I can help you with travel packages, "
            "prices, availability, booking requests "
            "and travel-related policies."
        )
    }


print("Other node created")

def route(state: TravelState) -> str:

    return state["intent"]


print("Conditional routing function created")

builder = StateGraph(TravelState)

# Register nodes

builder.add_node("classify", classify)

builder.add_node("faq", answer_faq)

builder.add_node("booking", take_booking)

builder.add_node("other", other)

# Define the starting node

builder.add_edge(START, "classify")

# Define conditional edges

builder.add_conditional_edges(

    "classify",

    route,

    {
        "faq": "faq",
        "booking": "booking",
        "other": "other"
    }
)

# Define ending edges

builder.add_edge("faq", END)

builder.add_edge("booking", END)

builder.add_edge("other", END)

# Compile the workflow

graph = builder.compile()

print("VoyageMind AI LangGraph workflow compiled successfully")

print("\nLANGGRAPH DIAGRAM (Mermaid):")
print(graph.get_graph().draw_mermaid())

result = graph.invoke({

    "message": "What is the Goa package price?"
})

print("FINAL STATE:\n")

print("Message:", result["message"])

print("Intent:", result["intent"])

print("Reply:", result["reply"])

result = graph.invoke({

    "message": (
        "I want to book Kerala Escape "
        "for two travellers."
    )
})

print("FINAL STATE:\n")

print("Message:", result["message"])

print("Intent:", result["intent"])

print("Reply:", result["reply"])

result = graph.invoke({

    "message": "Good morning!"
})

print("FINAL STATE:\n")

print("Message:", result["message"])

print("Intent:", result["intent"])

print("Reply:", result["reply"])

for step in graph.stream(

    {
        "message": "What is the price of Goa Explorer?"
    },

    stream_mode="updates"

):

    print(step)

for step in graph.stream(

    {
        "message": (
            "I am Ravi. Book Goa Explorer for "
            "3 travellers on January 20, 2027."
        )
    },

    stream_mode="updates"

):

    print(step)

for step in graph.stream(

    {
        "message": "Good morning!"
    },

    stream_mode="updates"

):

    print(step)

workflow_tests = [

    "What travel packages are available?",

    "I am Priya. Book Kerala Escape for "
    "2 travellers on January 25, 2027.",

    "Good morning!",

    "Are flights included in the Dubai package?",

    "Book Manali Adventure for 4 travellers.",

    "Who invented the telephone?"
]

for message in workflow_tests:

    print("\nCustomer:", message)

    try:

        for step in graph.stream(
            {"message": message},
            stream_mode="updates"
        ):

            print("Step:", step)

    except Exception as error:

        print("Workflow error:", error)

    print("-" * 60)

ambiguous_tests = [

    "I want to know if you can arrange "
    "a Goa trip for 3 people.",

    "Can you tell me the price before I book Kerala?",

    "I am interested in visiting Dubai.",

    "Please reserve Goa Explorer for 2 people.",

    "Hi, can you tell me about your travel packages?",

    "Can I book a trip without deciding the date?"
]

for message in ambiguous_tests:

    print("\nCustomer:", message)

    try:

        result = graph.invoke({
            "message": message
        })

        print("Intent:", result["intent"])

        print("Reply:", result["reply"])

    except Exception as error:

        print("Error:", error)

    print("-" * 60)

language_tests = [

    "Goa package price entha?",

    "Naku Kerala package book cheyali.",

    "Dubai package lo flights included aa?",

    "Namaste!",

    "గోవా ప్యాకేజీ ధర ఎంత?",

    "నాకు మనాలి ప్యాకేజీ బుక్ చేయాలి."
]

for message in language_tests:

    print("\nCustomer:", message)

    try:

        for step in graph.stream(
            {"message": message},
            stream_mode="updates"
        ):

            print(step)

    except Exception as error:

        print("Error:", error)

    print("-" * 60)


import csv

with open(
    BASE_DIR / "workflow_tests.csv",
    encoding="utf-8"
) as file:

    workflow_test_cases = list(
        csv.DictReader(file)
    )

print(
    "Total workflow test cases:",
    len(workflow_test_cases)
)

for i, row in enumerate(
    workflow_test_cases,
    start=1
):

    print(
        i,
        row["message"],
        "->",
        row["expected_intent"]
    )

def run_workflow_tests(
    path=BASE_DIR / "workflow_tests.csv"
):

    with open(
        path,
        encoding="utf-8"
    ) as file:

        rows = list(csv.DictReader(file))

    passed = 0

    branch_counts = {
        "faq": 0,
        "booking": 0,
        "other": 0
    }

    for i, row in enumerate(
        rows,
        start=1
    ):

        message = row["message"]

        expected = row["expected_intent"]

        actual = None

        executed_branch = None

        reply = ""

        completed = False

        try:

            for step in graph.stream(
                {"message": message},
                stream_mode="updates"
            ):

                if "classify" in step:

                    actual = step["classify"]["intent"]

                for branch in branch_counts:

                    if branch in step:

                        executed_branch = branch

                        branch_counts[branch] += 1

                        reply = step[branch]["reply"]

            completed = True

        except Exception as error:

            reply = f"Error: {error}"

        success = (
            completed
            and actual == expected
            and executed_branch == expected
            and bool(reply.strip())
        )

        if success:

            passed += 1

        print(f"\nTEST {i}")

        print("Message:", message)

        print("Expected intent:", expected)

        print("Actual intent:", actual)

        print("Executed branch:", executed_branch)

        print("Reply:", reply)

        print(
            "Result:",
            "PASS" if success else "FAIL"
        )

        print("-" * 60)

    accuracy = (
        passed / len(rows) * 100
        if rows else 0
    )

    print("\nFINAL WORKFLOW RESULTS")

    print("Total tests:", len(rows))

    print("Passed:", passed)

    print("Failed:", len(rows) - passed)

    print(f"Routing accuracy: {accuracy:.2f}%")

    print("\nBRANCH EXECUTION COUNTS")

    for branch, count in branch_counts.items():

        print(branch, ":", count)

    return accuracy

workflow_accuracy = run_workflow_tests()

CLASSIFIER_PROMPT += """

ADDITIONAL RULES:

Questions about booking requirements, eligibility,
missing details or booking procedures are FAQ.

Classify as booking only when the customer clearly
requests a reservation or booking action.

Examples:

"Can I book a trip without deciding the date?" -> faq

"What details are required to book?" -> faq

"I am interested in visiting Goa" -> faq

"Please book Goa for two people" -> booking

"Book Kerala without a date" -> booking
"""

classifier_prompt = ChatPromptTemplate.from_messages([
    ("system", CLASSIFIER_PROMPT),
    ("human", "{message}")
])

classifier = classifier_prompt | structured_classifier

print("Classifier improved successfully")

print(classifier.invoke({
    "message": "Can I book a trip without deciding the date?"
}).intent)

improved_accuracy = run_workflow_tests()

print("\nPERFORMANCE COMPARISON")

print(f"Original accuracy: {workflow_accuracy:.2f}%")

print(f"Improved accuracy: {improved_accuracy:.2f}%")

print(
    f"Improvement: "
    f"{improved_accuracy - workflow_accuracy:.2f} "
    "percentage points"
)

print("\nDAY 6 WORKFLOW EVALUATION COMPLETED")

print("=" * 60)

print("WELCOME TO VOYAGEMIND AI")

print("Explore Smarter. Travel Better.")

print("Multi-Agent Travel Assistant")

print("Type exit to stop.")

print("=" * 60)

while True:

    message = input("\nCustomer: ").strip()

    if message.lower() in [
        "exit",
        "quit",
        "bye"
    ]:

        print("Thank you for choosing VoyageMind AI!")

        break

    if not message:

        continue

    try:

        result = graph.invoke({
            "message": message
        })

        print(
            "\nSelected Agent:",
            result["intent"]
        )

        print(
            "VoyageMind AI:",
            result["reply"]
        )

    except Exception as error:

        print("Workflow error:", error)
