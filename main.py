import asyncio
import logging
import os
from datetime import datetime, time
from telegram import Update, Bot
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from db import get_user_status, update_user_status, reset_all_users
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)

# Env Vars
BOT_TOKEN = os.getenv('TELEGRAM_TOKEN')
USER_ID = os.getenv('USER_ID')

bot = Bot(BOT_TOKEN)

# Post Schedule
POST_SCHEDULE = {
    'Monday': 'Deep dive into latest landing page concept.',
    'Tuesday': 'Screen capture of building UI animation',
    'Wednesday': 'Funny dev meme / new happenings in tech',
    'Thursday': "Tools in tech that I'm using",
    'Friday': 'Spotlight Friday',
    'Saturday': 'Random post',
    'Sunday': 'Honest reflection / book post'
}

# Reminder hours
START_HOUR = 8
END_HOUR = 22

async def send_reminder(bot_instance):
    from pytz import timezone
    wat = timezone('Africa/Lagos')
    now = datetime.now(wat)
    current_time = now.time()
    current_day = now.strftime('%A')
    
    # if current_time < time(8, 30) or current_time > time(22, 30):
    #     return
    
    user_status = get_user_status(USER_ID)
    if user_status and user_status['last_post_date'] == str(now.date()) and user_status['has_posted_today']:
        return
    
    message = f"It's *{current_day}*! \nToday's post: _{POST_SCHEDULE[current_day]}_ \n\nHave you posted yet? (Reply with 'yes' to stop reminders)"
    await bot_instance.send_message(chat_id=USER_ID, text=message, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower().strip()
    if text == 'yes':
        update_user_status(update.message.from_user.id, True)
        await update.message.reply_text("Nice one! I'll stop bugging you for today ✅")
    else:
        await update.message.reply_text("Alright, I'll check in again later ⏳")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey! I'm CommitBot. I'll remind you to post everyday. Reply 'yes' once you've done it.")

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_reminder(context.bot)
    await update.message.reply_text("Manual reminder sent!")
        
async def main():
    from pytz import timezone
    
    wat = timezone('Africa/Lagos')
    
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('ping', ping))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    
    scheduler = AsyncIOScheduler(timezone=wat)
    for hour in range(START_HOUR, END_HOUR + 1):
        scheduler.add_job(send_reminder, 'cron', hour=hour, minute=30, args=[app.bot])
    
    # Schedule daily reset at midnight
    scheduler.add_job(reset_all_users, 'cron', hour=0, minute=0)
    
    scheduler.start()
    
    print('CommitBot is running...')
    await app.run_polling()

if __name__ == '__main__':
    import nest_asyncio
    nest_asyncio.apply()
    
    loop =asyncio.get_event_loop()
    loop.run_until_complete(main())