
import uuid

from langgraph.types import Command

from graph import graph

from tools import count_bookings


def main():

    print("=" * 60)

    print("WELCOME TO VOYAGEMIND AI")

    print("Explore Smarter. Travel Better.")

    print("Day 7 - Human-in-the-Loop Booking System")

    print("Type quit to stop.")

    print("=" * 60)

    while True:

        message = input(
            "\nCustomer: "
        ).strip()

        if message.lower() in (
            "quit",
            "exit",
            "bye"
        ):
            print("Thank you for choosing VoyageMind AI!")
            break

        if not message:
            continue

        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4())
            }
        }

        before_count = count_bookings()

        try:

            result = graph.invoke(
                {"message": message},
                config
            )

            if result.get("__interrupt__"):

                pending = result[
                    "__interrupt__"
                ][0].value

                booking = pending["booking"]

                print("\nWORKFLOW PAUSED")

                print("OWNER APPROVAL REQUIRED")

                print("-" * 40)

                print("Name:", booking["name"])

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

                print(
                    "Records saved before approval:",
                    count_bookings()
                )

                answer = input(
                    "\nOwner, approve? (yes/no): "
                ).strip().lower()

                while answer not in (
                    "yes",
                    "no",
                    "y",
                    "n"
                ):

                    answer = input(
                        "Please enter yes or no: "
                    ).strip().lower()

                result = graph.invoke(
                    Command(resume=answer),
                    config
                )

            print("\nBot:", result["reply"])

        except Exception as error:

            print(
                "\nBot: Please provide valid booking "
                "details including name, package, "
                "travellers and travel date."
            )

            print("Error:", error)

        after_count = count_bookings()

        print("Records before:", before_count)

        print("Records after:", after_count)

        print(
            "New records:",
            after_count - before_count
        )


if __name__ == "__main__":

    main()
