
import json
import logging

from typing import Literal
from typing_extensions import TypedDict

from pydantic import BaseModel, Field

from langchain_core.prompts import ChatPromptTemplate

from langgraph.graph import StateGraph, START, END

from langgraph.checkpoint.memory import InMemorySaver

from tools import llm

from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)


log = logging.getLogger("team")


class TeamState(TypedDict, total=False):

    # App writes; supervisor, sales and marketing read
    message: str

    # Workers write; application reads
    reply: str

    # Sales writes; supervisor, owner and operations read
    booking: dict

    # Owner approval writes; operations and supervisor read
    approved: bool

    # Operations writes; application reads
    invoice: str

    # Marketing writes; owner and application read
    post: str

    # Workers append; supervisor reads
    done: list[str]

    # Supervisor writes; conditional edge reads
    next: str


class Decision(BaseModel):

    next: Literal[
        "marketing",
        "sales",
        "operations",
        "FINISH"
    ]

    reason: str = Field(
        description="One short reason for the decision"
    )


SUPERVISOR_PROMPT = """
You manage VoyageMind AI's workforce.

Choose the next worker.

marketing:
The owner requests promotional content,
advertisements or social media drafts.
Owner requests start with Owner:.

sales:
Customer enquiries, prices, package questions
and booking requests.

operations:
A complete validated booking exists and
must proceed through owner approval.

FINISH:
The request has been handled.

Each worker should act at most once.

Return only JSON containing next and reason.
"""


decision_prompt = ChatPromptTemplate.from_messages([
    ("system", SUPERVISOR_PROMPT),
    ("human", "{summary}")
])


decider = (
    decision_prompt
    | llm.with_structured_output(
        Decision,
        method="json_mode"
    )
)


def supervisor(state: TeamState) -> dict:

    done = state.get("done", [])

    # Deterministic rules come first

    if "operations" in done:

        nxt = "FINISH"
        why = "approved booking processed"

    elif "decline" in done:

        nxt = "FINISH"
        why = "booking declined"

    elif "marketing" in done:

        nxt = "FINISH"
        why = "marketing draft prepared"

    elif "sales" in done:

        if state.get("booking"):

            nxt = "operations"
            why = "validated draft requires approval"

        else:

            nxt = "FINISH"
            why = "customer enquiry handled"

    else:

        summary = {
            "message": state["message"],
            "done": done,
            "has_booking": bool(
                state.get("booking")
            )
        }

        decision = decider.invoke({
            "summary": json.dumps(summary)
        })

        nxt = decision.next
        why = "initial model-based classification"

        # Guard against invalid initial routing

        if not state["message"].lower().startswith("owner:"):

            nxt = "sales"

        elif nxt != "marketing":

            nxt = "sales"

    log.info(
        "supervisor -> %s (%s)",
        nxt,
        why
    )

    return {
        "next": nxt
    }


def route(state: TeamState) -> str:

    return state["next"]


def after_approval(state: TeamState) -> str:

    return (
        "operations"
        if state.get("approved") is True
        else "decline"
    )


builder = StateGraph(TeamState)


builder.add_node("supervisor", supervisor)

builder.add_node("sales", sales)

builder.add_node("marketing", marketing)

builder.add_node(
    "owner_approval",
    owner_approval
)

builder.add_node(
    "operations",
    operations
)

builder.add_node("decline", decline)


builder.add_edge(
    START,
    "supervisor"
)


builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "operations": "owner_approval",
        "FINISH": END
    }
)


builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)


for name in [
    "sales",
    "marketing",
    "operations",
    "decline"
]:

    builder.add_edge(
        name,
        "supervisor"
    )


graph = builder.compile(
    checkpointer=InMemorySaver()
)
