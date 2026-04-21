"""
See Ahead — Emergency Mode
Telegram bot that gives Laurence one move when he's under pressure.
"""

import os
import json
import glob
import logging
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

load_dotenv()

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
LAURENCE_TELEGRAM_ID = int(os.environ.get("LAURENCE_TELEGRAM_ID", "0"))

BOT_DIR = Path(__file__).parent
SYSTEM_PROMPT_PATH = BOT_DIR / "system-prompt.md"
SITUATIONS_DIR = BOT_DIR / "situations"
LOGS_DIR = BOT_DIR / "logs"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("emergency-mode")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# Conversation history per user (in-memory, resets on restart)
conversations: dict[int, list[dict]] = {}
MAX_HISTORY = 20  # Keep last 20 exchanges for context within a session


def load_system_prompt() -> str:
    """Load the system prompt and all active situation files."""
    prompt = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

    situation_files = sorted(SITUATIONS_DIR.glob("*.md"))
    if situation_files:
        prompt += "\n\n---\n\n# Active Situations\n\n"
        for sf in situation_files:
            prompt += f"## {sf.stem.replace('-', ' ').title()}\n\n"
            prompt += sf.read_text(encoding="utf-8")
            prompt += "\n\n"

    return prompt


def log_interaction(user_id: int, message: str, response: str) -> None:
    """Log every interaction for Situation Room replay later."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    log_file = LOGS_DIR / f"{today}.jsonl"

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "message": message,
        "response": response,
    }

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def get_emergency_response(user_id: int, message: str) -> str:
    """Send message to Claude with full context and get one-move response."""
    system_prompt = load_system_prompt()

    if user_id not in conversations:
        conversations[user_id] = []

    conversations[user_id].append({"role": "user", "content": message})

    # Trim to max history
    if len(conversations[user_id]) > MAX_HISTORY * 2:
        conversations[user_id] = conversations[user_id][-(MAX_HISTORY * 2) :]

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
        system=system_prompt,
        messages=conversations[user_id],
    )

    assistant_text = response.content[0].text
    conversations[user_id].append({"role": "assistant", "content": assistant_text})

    return assistant_text


def is_authorised(user_id: int) -> bool:
    """Only Laurence can use this bot."""
    if LAURENCE_TELEGRAM_ID == 0:
        return True  # No restriction set — dev mode
    return user_id == LAURENCE_TELEGRAM_ID


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    if not is_authorised(update.effective_user.id):
        await update.message.reply_text("This bot is private.")
        return

    await update.message.reply_text(
        "Emergency Mode active.\n\n"
        "Tell me what's happening. I'll give you one move."
    )


async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /clear command — reset conversation history."""
    if not is_authorised(update.effective_user.id):
        return

    user_id = update.effective_user.id
    conversations.pop(user_id, None)
    await update.message.reply_text("Context cleared. Fresh start.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle any text message — the core emergency loop."""
    if not is_authorised(update.effective_user.id):
        await update.message.reply_text("This bot is private.")
        return

    user_id = update.effective_user.id
    message = update.message.text

    logger.info(f"Emergency message from {user_id}: {message[:80]}...")

    try:
        response = get_emergency_response(user_id, message)
        log_interaction(user_id, message, response)
        await update.message.reply_text(response)
    except Exception as e:
        logger.error(f"Error generating response: {e}")
        await update.message.reply_text(
            "I hit an error. But here's the default:\n\n"
            "You don't have to decide right now. "
            "Say: 'I need to check something first — I'll get back to you.' "
            "Then message me again."
        )


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle voice messages — acknowledge and ask for text for now."""
    if not is_authorised(update.effective_user.id):
        return

    await update.message.reply_text(
        "I can't process voice yet. Type it — even just a few words. "
        "Keywords work: 'court pressure', 'solicitor pushing', 'freezing up'."
    )


def main() -> None:
    """Start the bot."""
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))

    logger.info("Emergency Mode bot starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
