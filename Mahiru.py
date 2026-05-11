import asyncio
import aiohttp
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    filters,
    ContextTypes,
)

# ================= CONFIG =================
TOKEN = "Telegram bot token"
GEMINI_API_KEY = "Gemini API key"

# Latest Fast Model
GEMINI_MODEL = "gemini-2.5-flash-lite"

# User Memory
chat_memory = {}

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    chat_memory[user_id] = []

    await update.message.reply_text(
        "Hi 🌸\nMain Maya hoon!\nAb fast-fast baat karte hain ❤️"
    )

# ================= CHAT =================
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    user_text = update.message.text.strip()

    # Empty message ignore
    if not user_text:
        return

    # Typing Status
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING
    )

    # Create Memory
    if user_id not in chat_memory:
        chat_memory[user_id] = []

    # Save User Message
    chat_memory[user_id].append(f"User: {user_text}")

    # Last 8 Messages
    history = "\n".join(chat_memory[user_id][-8:])

    # AI Personality Prompt
    prompt = f"""
You are Maya.

You are:
- Friendly
- Playful
- Natural
- Short replies
- Human-like chatting
- Emotional but not dramatic
- Never act robotic

Conversation:

{history}

User: {user_text}

Maya:
"""

    # Gemini API URL
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.9,
            "topP": 0.95,
            "topK": 40,
            "maxOutputTokens": 400,
        }
    }

    reply = "Haan bolo 🌸"

    try:
        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(timeout=timeout) as session:

            async with session.post(url, json=payload) as response:

                # Debug
                print("Status:", response.status)

                data = await response.json()

                # Debug print
                print(data)

                if response.status == 200:

                    candidates = data.get("candidates")

                    if candidates:
                        reply = (
                            candidates[0]
                            .get("content", {})
                            .get("parts", [{}])[0]
                            .get("text", "Hmm 🌸")
                            .strip()
                        )

                else:
                    error_message = data.get("error", {}).get("message", "")

                    print("Gemini Error:", error_message)

                    reply = "Network thoda sleepy hai 🌙"

    except asyncio.TimeoutError:
        reply = "Reply late ho gaya 😭"

    except Exception as e:
        print("ERROR:", e)
        reply = "Thoda glitch aa gaya ⚡"

    # Save AI Reply
    chat_memory[user_id].append(f"Maya: {reply}")

    # Memory Limit
    if len(chat_memory[user_id]) > 20:
        chat_memory[user_id] = chat_memory[user_id][-20:]

    # Send Reply
    await update.message.reply_text(reply)

# ================= MAIN =================
def main():

    print("🌸 Maya Bot 2026 Started...")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            chat
        )
    )requirements.txt

    print("✅ Bot Running...")

    app.run_polling()

# ================= RUN =================
if __name__ == "__main__":
    main()
