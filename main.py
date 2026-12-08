
import os
import logging
import asyncio
import requests

from urllib.parse import quote
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

BOT_TOKEN = os.getenv("BOT_TOKEN")


def search_itunes(query):
    url = "https://itunes.apple.com/search"

    params = {
        "term": query,
        "entity": "song",
        "limit": 3
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()
    return response.json().get("results", [])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎵 မင်္ဂလာပါ။ Music Bot မှ ကြိုဆိုပါတယ်။\n\n"
        "သီချင်းနာမည် ရိုက်ပို့လိုက်ပါ။\n"
        "သီချင်းနဲ့ပတ်သက်တဲ့ အချက်အလက်တွေ ရှာပေးပါမယ်။"
    )


async def search_song(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.message.text.strip()

    if not query:
        return

    message = await update.message.reply_text(
        f"🔍 {query} ကို ရှာဖွေနေပါတယ်..."
    )

    try:
        results = await asyncio.to_thread(
            search_itunes,
            query
        )

        if not results:
            await message.edit_text(
                "❌ သီချင်းရှာမတွေ့ပါ။\n"
                "နာမည်ကို ပြန်စစ်ပြီး ထပ်ရှာကြည့်ပါ။"
            )
            return

        await message.delete()

        for song in results:

            title = song.get("trackName", "Unknown")
            artist = song.get("artistName", "Unknown")
            album = song.get("collectionName", "Unknown")
            genre = song.get("primaryGenreName", "Unknown")
            release = song.get("releaseDate", "Unknown")[:10]
            cover = song.get("artworkUrl100")
            apple_url = song.get("trackViewUrl", "")

            youtube_url = (
                "https://www.youtube.com/results?search_query="
                + quote(title + " " + artist)
            )

            spotify_url = (
                "https://open.spotify.com/search/"
                + quote(title + " " + artist)
            )

            lyrics_url = (
                "https://www.google.com/search?q="
                + quote(title + " " + artist + " lyrics")
            )

            keyboard = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "▶️ YouTube",
                        url=youtube_url
                    ),
                    InlineKeyboardButton(
                        "🎧 Spotify",
                        url=spotify_url
                    )
                ],
                [
                    InlineKeyboardButton(
                        "📝 Lyrics",
                        url=lyrics_url
                    ),
                    InlineKeyboardButton(
                        "🍎 Apple Music",
                        url=apple_url
                    )
                ]
            ])

            caption = (
                f"🎵 Song: {title}\n"
                f"👤 Artist: {artist}\n"
                f"💿 Album: {album}\n"
                f"📅 Release: {release}\n"
                f"🎼 Genre: {genre}"
            )

            if cover:
                try:
                    await update.message.reply_photo(
                        photo=cover,
                        caption=caption,
                        reply_markup=keyboard
                    )
                except Exception:
                    await update.message.reply_text(
                        caption,
                        reply_markup=keyboard
                    )
            else:
                await update.message.reply_text(
                    caption,
                    reply_markup=keyboard
                )

    except Exception:
        logging.exception("Music search error")

        await message.edit_text(
            "❌ ရှာဖွေရာမှာ အမှားဖြစ်သွားပါတယ်။ "
            "ခဏနေပြီး ပြန်စမ်းကြည့်ပါ။"
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎵 အသုံးပြုပုံ\n\n"
        "သီချင်းနာမည်ကို ရိုက်ပို့ပါ။\n"
        "ဥပမာ - Perfect\n"
        "ဥပမာ - Shape of You\n\n"
        "သီချင်းအချက်အလက်နဲ့ Link တွေ ပြပေးပါမယ်။"
    )


def main():

    if not BOT_TOKEN:
        raise ValueError(
            "BOT_TOKEN environment variable is missing!"
        )

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            search_song
        )
    )

    print("🎵 Music Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
