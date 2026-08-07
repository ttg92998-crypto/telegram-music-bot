import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from yt_dlp import YoutubeDL

# Logging setup
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    if query.startswith('/'):
        if query == '/start':
            await update.message.reply_text("မင်္ဂလာပါ။ သီချင်း သို့မဟုတ် သီချင်းစာသား (Lyrics) ရှာရန် သီချင်းနာမည် ရိုက်ပို့ပေးပါ။")
        return

    await update.message.reply_text(f"🔍 '{query}' အတွက် သီချင်းရှာဖွေနေပါပြီ...")

    try:
        ydl_opts = {
            'format': 'bestaudio/best',
            'default_search': 'ytsearch1',
            'outtmpl': 'downloads/%(id)s.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'noplaylist': True,
        }

        os.makedirs('downloads', exist_ok=True)
        
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch:{query}", download=True)
            if 'entries' in info:
                info = info['entries'][0]
            
            filename = ydl.prepare_filename(info)
            audio_file = os.path.splitext(filename)[0] + ".mp3"
            title = info.get('title', query)
            duration = info.get('duration', 0)

        if os.path.exists(audio_file):
            with open(audio_file, 'rb') as audio:
                await context.bot.send_audio(
                    chat_id=update.effective_chat.id,
                    audio=audio,
                    title=title,
                    duration=duration
                )
            os.remove(audio_file)
        else:
            await update.message.reply_text("❌ သီချင်း ရှာမတွေ့ပါ။ အခြားနာမည်ဖြင့် ထပ်ကြိုးစားပါ။")

    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("❌ သီချင်း ဒေါင်းလုဒ်လုပ်ရာတွင် အမှားအယွင်း ရှိသွားပါသည်။ နောက်တစ်ကြိမ် ထပ်ကြိုးစားပါ။")

if __name__ == '__main__':
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN environment variable is missing!")
    
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    
    print("Bot is starting...")
    application.run_polling()
