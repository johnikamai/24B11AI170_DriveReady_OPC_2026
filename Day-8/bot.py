
import os
import asyncio
import logging
from pathlib import Path

from dotenv import load_dotenv

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from langgraph.types import Command

from team import graph


# Load project environment variables
BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

load_dotenv(ROOT_DIR / ".env")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OWNER_CHAT_ID = os.getenv("OWNER_CHAT_ID")

if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN is missing from .env")

if not OWNER_CHAT_ID:
    raise ValueError("OWNER_CHAT_ID is missing from .env")

OWNER_CHAT_ID = int(OWNER_CHAT_ID)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger("VoyageMindBot")


# Keeps track of customers waiting for owner approval.
# The graph uses an in-memory checkpointer, so keep this
# bot process running while an approval is pending.
pending_customers = {}


def get_config(thread_id):
    return {
        "configurable": {
            "thread_id": thread_id
        }
    }


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "Welcome to VoyageMind AI! ✈️\n\n"
        "Explore Smarter. Travel Better.\n\n"
        "Ask me about our travel packages or "
        "send your booking requirements.\n\n"
        "Use /myid to view your Telegram ID."
    )


async def myid(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    await update.message.reply_text(
        f"Your Telegram User ID: {user_id}\n"
        f"Your Chat ID: {chat_id}"
    )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.message

    if not message or not message.text:
        return

    customer_chat_id = update.effective_chat.id

    # Each incoming message gets its own graph thread.
    thread_id = (
        f"tg_{customer_chat_id}_{message.message_id}"
    )

    pending_customers[thread_id] = customer_chat_id

    await message.reply_text(
        "VoyageMind AI is processing your request... ✈️"
    )

    try:
        result = await asyncio.to_thread(
            graph.invoke,
            {
                "message": message.text,
                "done": []
            },
            get_config(thread_id)
        )

        reply = result.get(
            "reply",
            "I could not process that request."
        )

        await message.reply_text(reply)

        # Check whether the graph is waiting for approval.
        if result.get("__interrupt__"):

            booking = result.get("booking")

            if not booking:
                await message.reply_text(
                    "Your request needs manual review. "
                    "Please contact the travel consultant."
                )
                return

            keyboard = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "Approve",
                        callback_data=f"approve|{thread_id}"
                    ),
                    InlineKeyboardButton(
                        "Decline",
                        callback_data=f"decline|{thread_id}"
                    )
                ]
            ])

            owner_message = (
                "✈️ VOYAGEMIND BOOKING APPROVAL\n\n"
                f"Customer: {booking['name']}\n"
                f"Package: {booking['package'].title()}\n"
                f"Travellers: {booking['travellers']}\n"
                f"Travel date: {booking['travel_date']}\n"
                f"Total: Rs {booking['total']:,}\n\n"
                "Please review this demo booking request."
            )

            await context.bot.send_message(
                chat_id=OWNER_CHAT_ID,
                text=owner_message,
                reply_markup=keyboard
            )

    except Exception:
        logger.exception("Error processing customer message")

        await message.reply_text(
            "Sorry, something went wrong. "
            "Please try again later."
        )


async def approval_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query

    await query.answer()

    # Only the configured owner can approve or decline.
    if update.effective_chat.id != OWNER_CHAT_ID:
        await query.answer(
            "You are not authorized.",
            show_alert=True
        )
        return

    try:
        action, thread_id = query.data.split("|", 1)
    except (ValueError, AttributeError):
        await query.edit_message_text(
            "Invalid approval request."
        )
        return

    if thread_id not in pending_customers:
        await query.edit_message_text(
            "This approval session is unavailable. "
            "It may have expired after a bot restart."
        )
        return

    if action not in ("approve", "decline"):
        await query.edit_message_text(
            "Invalid approval decision."
        )
        return

    customer_chat_id = pending_customers[thread_id]

    decision = "yes" if action == "approve" else "no"

    try:
        result = await asyncio.to_thread(
            graph.invoke,
            Command(resume=decision),
            get_config(thread_id)
        )

        reply = result.get(
            "reply",
            "The approval request has been processed."
        )

        await context.bot.send_message(
            chat_id=customer_chat_id,
            text=reply
        )

        status = (
            "APPROVED"
            if action == "approve"
            else "DECLINED"
        )

        await query.edit_message_text(
            f"Booking request {status}.\n\n{reply}"
        )

        pending_customers.pop(thread_id, None)

    except Exception:
        logger.exception("Approval processing failed")

        await query.edit_message_text(
            "Unable to process this decision. "
            "Check the bot terminal for the error."
        )


def main():

    app = (
        Application
        .builder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("myid", myid)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            approval_callback,
            pattern=r"^(approve|decline)\|"
        )
    )

    print("VoyageMind AI Telegram bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
