#!/usr/bin/env python3
"""
Telegram bot for posting videos to RedGIFs and Reddit.
"""

import os
import json
import tempfile
import asyncio
from pathlib import Path
from aiohttp import web

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from playwright.async_api import async_playwright

BOT_TOKEN = os.environ.get("BOT_TOKEN")
REDDIT_COOKIES = json.loads(os.environ.get("REDDIT_COOKIES", "[]"))
REDGIFS_COOKIES = json.loads(os.environ.get("REDGIFS_COOKIES", "[]"))

SUBREDDITS = ["AIPorn", "nsfwAI", "GOONED"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Pošlji mi video in ga bom naložil na RedGIFs in objavil na Reddit."
    )

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    video = update.message.video or update.message.document
    if not video:
        await update.message.reply_text("Pošlji video datoteko.")
        return
    
    await update.message.reply_text("Prenašam video...")
    
    file = await context.bot.get_file(video.file_id)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        video_path = Path(temp_dir) / "video.mp4"
        await file.download_to_drive(video_path)
        
        await update.message.reply_text("Nalagam na RedGIFs...")
        
        try:
            redgifs_url = await upload_to_redgifs(video_path)
            await update.message.reply_text(f"RedGIFs: {redgifs_url}")
            
            await update.message.reply_text("Objavljam na Reddit...")
            
            for sub in SUBREDDITS:
                try:
                    url = await post_to_reddit(sub, redgifs_url)
                    await update.message.reply_text(f"r/{sub}: {url}")
                except Exception as e:
                    await update.message.reply_text(f"r/{sub} napaka: {e}")
            
            await update.message.reply_text("Končano!")
            
        except Exception as e:
            await update.message.reply_text(f"Napaka: {e}")

async def upload_to_redgifs(video_path):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        await context.add_cookies(REDGIFS_COOKIES)
        page = await context.new_page()
        
        await page.goto("https://www.redgifs.com/upload", timeout=60000)
        await asyncio.sleep(2)
        
        file_input = page.locator('input[type="file"]')
        await file_input.set_input_files(str(video_path))
        await asyncio.sleep(3)
        
        await page.locator('button:has-text("Upload")').click()
        await asyncio.sleep(10)
        
        url = page.url
        await browser.close()
        return url

async def post_to_reddit(subreddit, url):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        await context.add_cookies(REDDIT_COOKIES)
        page = await context.new_page()
        
        await page.goto(f"https://www.reddit.com/r/{subreddit}/submit", timeout=60000)
        await asyncio.sleep(2)
        
        await page.locator('input[placeholder*="Title"]').fill(f"Check this out")
        await page.locator('input[placeholder*="url"]').fill(url)
        await asyncio.sleep(1)
        
        await page.locator('button:has-text("Post")').click()
        await asyncio.sleep(5)
        
        final_url = page.url
        await browser.close()
        return final_url

async def health_check(request):
    return web.Response(text="OK")

async def main():
    # Health check server for Render
    app_web = web.Application()
    app_web.router.add_get("/", health_check)
    app_web.router.add_get("/health", health_check)
    runner = web.AppRunner(app_web)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"Health check server running on port {port}")
    
    # Telegram bot
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, handle_video))
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
