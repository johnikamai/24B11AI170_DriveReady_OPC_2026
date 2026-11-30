
from datetime import date
from typing import Optional
from typing_extensions import TypedDict

from pydantic import BaseModel, Field

from langchain_core.prompts import ChatPromptTemplate

from langgraph.graph import StateGraph, START, END

from langgraph.checkpoint.memory import InMemorySaver

from langgraph.types import interrupt

from tools import (
    llm,
    CATALOGUE,
    AVAILABILITY,
    normalize_package,
    save_booking
)


class Booking(BaseModel):
    """Travel booking extracted from a customer message."""

    name: Optional[str] = Field(
        description="Customer name or null if missing"
    )

    package: Optional[str] = Field(
        description="Requested package or null if missing"
    )

    travellers: Optional[int] = Field(
        description="Number of travellers or null if missing",
        ge=1
    )

    travel_date: Optional[date] = Field(
        description="Travel date in YYYY-MM-DD or null"
    )


class TravelState(TypedDict, total=False):

    message: str
    booking: dict
    approved: bool
    reply: str


EXTRACTION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Extract travel booking information.

        Return a JSON object with these keys:

        name
        package
        travellers
        travel_date

        Travel date must use YYYY-MM-DD.

        Today's date is {today}.

        Use null for missing information.
        Never invent a name, date, package or traveller count.

        Preserve unknown package names so Python can reject them.

        Return only valid JSON.
        """
    ),
    ("human", "{message}")
])

extractor = (
    EXTRACTION_PROMPT
    | llm.with_structured_output(
        Booking,
        method="json_mode"
    )
)


def sales(state: TravelState) -> dict:

    booking = extractor.invoke({
        "message": state["message"],
        "today": date.today().isoformat()
    })

    if (
        not booking.name
        or not booking.package
        or booking.travellers is None
        or booking.travel_date is None
    ):
        raise ValueError(
            "Name, package, travellers and date are required."
        )

    package = normalize_package(booking.package)

    if package not in CATALOGUE:
        raise ValueError(
            "Package not available in catalogue."
        )

    if booking.travel_date < date.today():
        raise ValueError(
            "Past travel dates are not allowed."
        )

    if booking.travellers > AVAILABILITY[package]:
        raise ValueError(
            "Insufficient simulated seat availability."
        )

    total = (
        CATALOGUE[package]
        * booking.travellers
    )

    draft = {
        "name": booking.name.strip(),
        "package": package,
        "travellers": booking.travellers,
        "travel_date": booking.travel_date.isoformat(),
        "total": total,
        "status": "Owner Approved - Demo"
    }

    if not draft["name"]:
        raise ValueError("Customer name is required.")

    return {
        "booking": draft,
        "approved": False
    }


def owner_approval(state: TravelState) -> dict:

    decision = interrupt({
        "question": "Approve this booking?",
        "booking": state["booking"]
    })

    approved = (
        str(decision).strip().lower()
        in ("yes", "y")
    )

    return {
        "approved": approved
    }


def operations(state: TravelState) -> dict:

    if state.get("approved") is not True:

        raise PermissionError(
            "Owner approval is required."
        )

    booking = state["booking"]

    save_booking(booking)

    return {
        "reply": (
            f"Owner-approved demo booking saved for "
            f"{booking['name']}! "
            f"{booking['package'].title()}, "
            f"{booking['travellers']} travellers, "
            f"travel date {booking['travel_date']}, "
            f"total Rs {booking['total']:,}. "
            f"Actual reservations require verification."
        )
    }


def decline(state: TravelState) -> dict:

    return {
        "reply": (
            "Sorry, the owner has declined this "
            "booking request. No booking was saved."
        )
    }


def after_approval(state: TravelState) -> str:

    if state.get("approved") is True:

        return "operations"

    return "decline"


builder = StateGraph(TravelState)

builder.add_node("sales", sales)

builder.add_node(
    "owner_approval",
    owner_approval
)

builder.add_node(
    "operations",
    operations
)

builder.add_node(
    "decline",
    decline
)

builder.add_edge(
    START,
    "sales"
)

builder.add_edge(
    "sales",
    "owner_approval"
)

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge(
    "operations",
    END
)

builder.add_edge(
    "decline",
    END
)

graph = builder.compile(
    checkpointer=InMemorySaver()
)
