import uuid

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
from typing_extensions import TypedDict

from tools import save_booking, count_bookings, BASE_DIR

TEST_FILE = BASE_DIR / "data" / "experiment.csv"

if TEST_FILE.exists():
    TEST_FILE.unlink()


class ExperimentState(TypedDict):
    booking: dict
    approved: bool


def incorrect_approval(state: ExperimentState):

    save_booking(state["booking"], TEST_FILE)

    decision = interrupt("Approve this booking?")

    return {
        "approved": decision == "yes"
    }


builder = StateGraph(ExperimentState)

builder.add_node("approval", incorrect_approval)

builder.add_edge(START, "approval")

builder.add_edge("approval", END)

experiment = builder.compile(
    checkpointer=InMemorySaver()
)

config = {
    "configurable": {
        "thread_id": str(uuid.uuid4())
    }
}

booking = {
    "name": "Demo Customer",
    "package": "goa explorer",
    "travellers": 2,
    "travel_date": "2027-01-25",
    "total": 25998,
    "status": "Experiment Only"
}

print("Initial records:", count_bookings(TEST_FILE))

result = experiment.invoke(
    {"booking": booking},
    config
)

print("Records before approval:",
      count_bookings(TEST_FILE))

experiment.invoke(
    Command(resume="yes"),
    config
)

print("Records after approval:",
      count_bookings(TEST_FILE))

print("Experiment completed")