
import os
import io
import logging
import asyncio
import requests

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")


def search_song(query):
    response = requests.get(
        "https://itunes.apple.com/search",
        params={
            "term": query,
            "entity": "song",
            "limit": 3
        },
        timeout=15
    )
    response.raise_for_status()
    return response.json().get("results", [])


def get_preview(url):
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.content


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎵 Music Bot မှ ကြိုဆိုပါတယ်!\n\n"
        "သီချင်းနာမည် ရိုက်ပို့ပါ။\n"
        "Audio Preview ကို တိုက်ရိုက်ပို့ပေးပါမယ်။"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()

    status = await update.message.reply_text(
        f"🔍 {query} ကို ရှာနေပါတယ်..."
    )

    try:
        results = await asyncio.to_thread(search_song, query)

        if not results:
            await status.edit_text("❌ သီချင်းရှာမတွေ့ပါ။")
            return

        sent = False

        for song in results:
            preview_url = song.get("previewUrl")

            if not preview_url:
                continue

            try:
                audio_data = await asyncio.to_thread(
                    get_preview,
                    preview_url
                )

                audio = io.BytesIO(audio_data)
                audio.name = "music_preview.m4a"

                await update.message.reply_audio(
                    audio=audio,
                    title=song.get("trackName", "Unknown"),
                    performer=song.get("artistName", "Unknown"),
                    caption=(
                        f"🎵 {song.get('trackName', 'Unknown')}\n"
                        f"👤 {song.get('artistName', 'Unknown')}\n"
                        f"💿 {song.get('collectionName', 'Unknown')}"
                    )
                )

                sent = True

            except Exception:
                logging.exception("Preview sending failed")

        await status.delete()

        if not sent:
            await update.message.reply_text(
                "😔 ဒီသီချင်းမှာ Audio Preview မရနိုင်ပါဘူး။"
            )

    except Exception:
        logging.exception("Search failed")
        await status.edit_text(
            "❌ Error ဖြစ်သွားပါတယ်။ ပြန်ကြိုးစားပါ။"
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "သီချင်းနာမည် ရိုက်ပို့ပြီး Audio Preview ရယူနိုင်ပါတယ်။ 🎧"
    )


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing!")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("Music Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
          
