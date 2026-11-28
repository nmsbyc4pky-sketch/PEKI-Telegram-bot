import os
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from openai import AsyncOpenAI

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
OPENAI_KEY = os.environ["OPENAI_API_KEY"]

client = AsyncOpenAI(api_key=OPENAI_KEY)

conversations = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello! 👋❤️ Welcome! I'm PEKI AI. "
        "How can I help you today?"
    )

async def respond(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    user_id = message.from_user.id
    chat_id = message.chat_id

    key = f"{chat_id}_{user_id}"

    if key not in conversations:
        conversations[key] = []

    conversations[key].append({
        "role": "user",
        "content": message.text
    })

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are PEKI AI, a friendly and helpful "
                        "Telegram assistant. Reply naturally, "
                        "politely and clearly. Keep replies concise."
                    )
                },
                *conversations[key][-10:]
            ]
        )

        answer = response.choices[0].message.content

        conversations[key].append({
            "role": "assistant",
            "content": answer
        })

        await message.reply_text(answer)

    except Exception:
        await message.reply_text(
            "Sorry, I'm having trouble responding. Please try again."
        )

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, respond)
    )

    print("PEKI AI is running!")
    app.run_polling()

if __name__ == "__main__":
    main()
