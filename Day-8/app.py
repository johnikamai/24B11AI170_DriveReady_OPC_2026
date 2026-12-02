
import logging
import uuid
from pathlib import Path

from langgraph.types import Command
from langgraph.errors import GraphRecursionError


BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.WARNING
)

log = logging.getLogger("team")
log.setLevel(logging.INFO)
log.propagate = False

formatter = logging.Formatter(
    "%(asctime)s %(message)s"
)

file_handler = logging.FileHandler(
    BASE_DIR / "team.log",
    encoding="utf-8"
)

stream_handler = logging.StreamHandler()

file_handler.setFormatter(formatter)
stream_handler.setFormatter(formatter)

log.addHandler(file_handler)
log.addHandler(stream_handler)


from team import graph
from tools import count_bookings


def main():

    print("=" * 60)
    print("WELCOME TO VOYAGEMIND AI")
    print("Explore Smarter. Travel Better.")
    print("Day 8 - Supervised AI Workforce")
    print("=" * 60)

    print("Enter a customer message.")
    print("Use Owner: for marketing requests.")
    print("Type quit to stop.")

    while True:

        message = input("\n> ").strip()

        if message.lower() in (
            "quit",
            "exit",
            "bye"
        ):

            break

        if not message:

            continue

        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4())
            },
            "recursion_limit": 15
        }

        before_count = count_bookings()

        try:

            result = graph.invoke(
                {
                    "message": message,
                    "done": []
                },
                config
            )

            if result.get("__interrupt__"):

                booking = result[
                    "__interrupt__"
                ][0].value["booking"]

                print("\nOWNER APPROVAL REQUIRED")
                print("-" * 40)

                print("Customer:", booking["name"])

                print(
                    "Package:",
                    booking["package"].title()
                )

                print(
                    "Travellers:",
                    booking["travellers"]
                )

                print(
                    "Travel date:",
                    booking["travel_date"]
                )

                print(
                    f"Total: Rs {booking['total']:,}"
                )

                answer = input(
                    "Approve? (yes/no): "
                ).strip().lower()

                while answer not in (
                    "yes", "no", "y", "n"
                ):

                    answer = input(
                        "Enter yes or no: "
                    ).strip().lower()

                result = graph.invoke(
                    Command(resume=answer),
                    config
                )

            print(
                "\nBot:",
                result.get(
                    "reply",
                    "No response generated."
                )
            )

            print(
                "\nWorkers executed:",
                result.get("done", [])
            )

        except GraphRecursionError:

            log.warning("recursion limit reached")

            print(
                "Bot: Sorry, the workflow exceeded "
                "its execution limit."
            )

        except Exception as error:

            log.error(
                "workflow error: %s",
                type(error).__name__
            )

            print(
                "Bot: Sorry, something went wrong. "
                "Please try again."
            )

            print(
                "Error type:",
                type(error).__name__
            )

        print(
            "Records before:",
            before_count
        )

        print(
            "Records after:",
            count_bookings()
        )


if __name__ == "__main__":

    main()
