import os
import json
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

# Replace with your Telegram bot token. Use environment variables in production.
BOT_TOKEN = os.getenv("7830000488:AAGxIOg0GHP4kH97ADPFGPFAwgHQaycpfB4")

# Function to scrape Flipkart for product data
def scrape_flipkart(product_name):
    encoded_name = quote_plus(product_name)
    url = f"https://www.flipkart.com/search?q={encoded_name}"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')

        # Find product details (selectors may change over time)
        product_card = soup.find('div', {'class': '_1AtVbE'})
        if not product_card:
            return None

        product_title = product_card.find('a', {'class': 's1Q9rs'}).text.strip()
        product_price_str = product_card.find('div', {'class': '_30jeq3'}).text.strip().replace('₹', '').replace(',', '')
        product_price = float(product_price_str)
        product_link = "https://www.flipkart.com" + product_card.find('a', {'class': 's1Q9rs'})['href']
        product_image = product_card.find('img', {'class': '_39Uj3_'})['src']

        return {
            'name': product_title,
            'price': product_price,
            'link': product_link,
            'image': product_image,
            'platform': 'Flipkart'
        }
    except Exception as e:
        print(f"Error scraping Flipkart: {e}")
        return None

# Placeholder function for Amazon scraping
# Amazon scraping is complex due to aggressive anti-scraping measures.
# For a production bot, consider using a specialized scraping API like Apify or Bright Data.
def scrape_amazon(product_name):
    return None

async def handle_message(update: Update, context):
    product_name = update.message.text
    await update.message.reply_text("Searching for the best prices...")

    flipkart_product = scrape_flipkart(product_name)
    # amazon_product = scrape_amazon(product_name) # Disabled for this basic example

    products = [p for p in [flipkart_product] if p is not None]

    if not products:
        await update.message.reply_text(f"Could not find any products for '{product_name}'.")
        return

    # Find the cheapest product
    cheapest_product = min(products, key=lambda p: p['price'])

    # Format and send the response
    message_text = f"**Cheapest Option Found:**\n"
    message_text += f"*{cheapest_product['name']}*\n"
    message_text += f"**Price:** ₹{cheapest_product['price']}\n"
    message_text += f"**Platform:** {cheapest_product['platform']}\n"
    message_text += f"**Link:** [Click here to buy]({cheapest_product['link']})"

    await update.message.reply_photo(photo=cheapest_product['image'], caption=message_text, parse_mode="Markdown")

async def handler(event, context):
    try:
        # Build the bot application
        application = ApplicationBuilder().token(BOT_TOKEN).build()
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

        # Handle the update from Telegram
        body = json.loads(event.get("body", "{}"))
        update = Update.de_json(body, application.bot)
        await application.process_update(update)

        return {"statusCode": 200, "body": "OK"}
    except Exception as e:
        return {"statusCode": 500, "body": str(e)}

