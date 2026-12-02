
import logging
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate

from langgraph.types import interrupt

from tools import (
    llm,
    CATALOGUE,
    DURATION,
    AVAILABILITY,
    normalize_package,
    get_price,
    check_availability,
    search_faq,
    save_booking
)


log = logging.getLogger("team")


class Booking(BaseModel):

    name: str = Field(min_length=1)

    package: str

    travellers: int = Field(ge=1)

    travel_date: date


class BookingCheck(BaseModel):

    complete: bool = Field(
        description=(
            "True only for an explicit booking request "
            "with all four required fields."
        )
    )

    booking: Optional[Booking] = None


SALES_PROMPT = """
You are Sales & Support for VoyageMind AI.

Use get_price for exact prices and duration.
Use check_availability for simulated seats.
Use search_faq for travel policies and FAQs.

Never invent prices, discounts, flight inclusions,
hotel inclusions or cancellation policies.

For booking requests collect:

1. Customer name
2. Package
3. Number of travellers
4. Travel date

Ask for missing details.
Never save or confirm bookings.
Owner approval is mandatory.

If information is unavailable, say:
"I'll check with the travel consultant."

Do not promise emails or actual reservations.
Reply in under 60 words.
Support English and Telugu.
"""


sales_agent = create_agent(
    model=llm,
    tools=[
        get_price,
        check_availability,
        search_faq
    ],
    system_prompt=SALES_PROMPT
)


CHECK_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Extract booking information from the message.

        Today's date is {today}.

        Return JSON with keys complete and booking.

        Set complete=true only when the customer
        explicitly requests a booking and provides
        name, package, travellers and travel_date.

        Use YYYY-MM-DD for travel_date.

        Questions about prices, booking policies or
        availability are not booking requests.

        Never invent missing details.

        If incomplete or an enquiry, return
        complete=false and booking=null.

        The booking object must contain name,
        package, travellers and travel_date.

        Return only valid JSON.
        """
    ),
    ("human", "{message}")
])


checker = (
    CHECK_PROMPT
    | llm.with_structured_output(
        BookingCheck,
        method="json_mode"
    )
)


def sales(state: dict) -> dict:

    result = sales_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": state["message"]
            }
        ]
    })

    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["sales"]
    }

    try:

        check = checker.invoke({
            "message": state["message"],
            "today": date.today().isoformat()
        })

    except Exception:

        log.warning("sales: booking extraction failed")

        update["reply"] = (
            "Please provide valid booking details "
            "if you wish to make a reservation."
        )

        return update

    if check.complete and check.booking:

        booking = check.booking

        package = normalize_package(
            booking.package
        )

        if not booking.name.strip():

            update["reply"] = (
                "Please provide your name."
            )

            return update

        if package not in CATALOGUE:

            update["reply"] = (
                "This package is not in our catalogue."
            )

            return update

        if booking.travel_date < date.today():

            update["reply"] = (
                "Past travel dates are not allowed."
            )

            return update

        if booking.travellers > AVAILABILITY[package]:

            update["reply"] = (
                "Insufficient simulated seat availability."
            )

            return update

        draft = {
            "name": booking.name.strip(),
            "package": package,
            "travellers": booking.travellers,
            "travel_date": booking.travel_date.isoformat(),
            "total": (
                CATALOGUE[package]
                * booking.travellers
            ),
            "status": "Owner Approved - Demo"
        }

        update["booking"] = draft

        update["reply"] = (
            f"Draft: {package.title()}, "
            f"{booking.travellers} travellers, "
            f"Rs {draft['total']:,}. "
            "Owner approval required."
        )

        log.info(
            "sales: validated booking draft prepared"
        )

    else:

        log.info(
            "sales: enquiry or incomplete request handled"
        )

    return update


def marketing(state: dict) -> dict:

    catalogue_text = "\n".join(
        f"{package.title()}: Rs {price:,}, "
        f"{DURATION[package]} days."
        for package, price in CATALOGUE.items()
    )

    prompt = (
        "You are the Marketing Agent for VoyageMind AI.\n"
        "Tagline: Explore Smarter. Travel Better.\n"
        "Write short, attractive travel promotions "
        "under 40 words.\n"
        "Never invent prices, discounts or offers.\n"
        "Do not claim unverified inclusions.\n"
        "Generate draft content only. Never publish.\n"
        f"Verified catalogue:\n{catalogue_text}"
    )

    post = llm.invoke([
        ("system", prompt),
        ("human", state["message"])
    ]).content

    log.info("marketing: draft post prepared")

    return {
        "post": post,
        "reply": (
            "Draft post for owner review:\n" + post
        ),
        "done": state.get("done", []) + ["marketing"]
    }


def owner_approval(state: dict) -> dict:

    decision = interrupt({
        "question": "Approve this booking?",
        "booking": state["booking"]
    })

    approved = (
        str(decision).strip().lower()
        in ("yes", "y")
    )

    log.info(
        "owner_approval: approved=%s",
        approved
    )

    return {
        "approved": approved
    }


def operations(state: dict) -> dict:

    if state.get("approved") is not True:

        raise PermissionError(
            "Owner approval is required."
        )

    if "operations" in state.get("done", []):

        return {
            "reply": "Booking already processed."
        }

    booking = state["booking"]

    save_booking(booking)

    invoice = (
        "VOYAGEMIND AI - DEMO INVOICE\n"
        "Explore Smarter. Travel Better.\n"
        "--------------------------------\n"
        f"Customer: {booking['name']}\n"
        f"Package: {booking['package'].title()}\n"
        f"Travellers: {booking['travellers']}\n"
        f"Travel date: {booking['travel_date']}\n"
        f"Total: Rs {booking['total']:,}\n"
        "Status: Owner Approved - Demo\n"
        "Not a payment receipt or actual reservation."
    )

    log.info(
        "operations: booking saved and invoice generated"
    )

    return {
        "invoice": invoice,
        "reply": (
            "Owner-approved demo booking recorded.\n"
            + invoice
        ),
        "done": state.get("done", []) + ["operations"]
    }


def decline(state: dict) -> dict:

    log.info("decline: booking rejected")

    return {
        "reply": (
            "Sorry, the owner has declined "
            "this booking request. No record was saved."
        ),
        "done": state.get("done", []) + ["decline"]
    }
