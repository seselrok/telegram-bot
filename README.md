# Telegram Bot for RedGIFs + Reddit

## Setup on Render

1. Create a free account on https://render.com
2. Click "New" → "Web Service"
3. Connect your GitHub repo (or upload files)
4. Set:
   - Build Command: `pip install -r requirements.txt && playwright install chromium`
   - Start Command: `python bot.py`
5. Add Environment Variables:
   - `BOT_TOKEN` = your Telegram bot token
   - `REDDIT_COOKIES` = contents of cookies.json (as JSON string)
   - `REDGIFS_COOKIES` = contents of redgifs_cookies.json (as JSON string)
6. Deploy

## Get Bot Token

1. Open Telegram
2. Search @BotFather
3. Send /newbot
4. Follow instructions
5. Copy the token

## Usage

1. Open Telegram
2. Find your bot
3. Send /start
4. Send a video
5. Bot uploads to RedGIFs and posts to Reddit
