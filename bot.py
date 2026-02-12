import requests
import asyncio
import os
from telegram import Bot
from datetime import datetime

# ====== CONFIG (do NOT touch) ======
TOKEN = os.getenv("TOKEN")        # Your bot token from BotFather
CHAT_ID = int(os.getenv("CHAT_ID"))  # Your Telegram chat ID

bot = Bot(token=TOKEN)

URL = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"
HEADERS = {"Content-Type": "application/json"}

# ====== Fetch Offers Function ======
def fetch_offers(trade_type, top_n=10):
    payload = {
        "asset": "USDT",
        "fiat": "TND",
        "merchantCheck": False,
        "payTypes": ["PostePay"],
        "tradeType": trade_type,
        "page": 1,
        "rows": top_n
    }

    response = requests.post(URL, json=payload, headers=HEADERS)
    data = response.json()

    offers = []
    if "data" in data:
        for item in data["data"]:
            adv = item["adv"]
            price = float(adv["price"])
            min_limit = float(adv.get("minSingleTransAmount", 0))
            max_limit = float(adv.get("maxSingleTransAmount", 0))
            offers.append({
                "price": price,
                "min_limit": min_limit,
                "max_limit": max_limit
            })

    return offers

# ====== MAIN BOT LOOP ======
async def main_loop():
    while True:
        try:
            # SELL TAB on Binance == Your Customers (people who want to buy USDT)
            sell_tab = fetch_offers("SELL", 10)
            sell_tab.sort(key=lambda x: x["price"], reverse=True)

            # BUY TAB on Binance == Your Competition (people selling USDT)
            buy_tab = fetch_offers("BUY", 10)
            buy_tab.sort(key=lambda x: x["price"])

            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"💹 USDT/TND P2P Market (PostePay)\n🕒 {now}\n\n"

            # 🟢 SELL TAB (Your Customers)
            if sell_tab:
                message += "🟢 SELL TAB (Your Customers)\n"
                message += f"💎 Highest Buyer Price: {sell_tab[0]['price']} TND\n\n"
                for i, offer in enumerate(sell_tab[:10], start=1):
                    min_tnd = f"{offer['min_limit']:.2f}"
                    max_tnd = f"{offer['max_limit']:.2f}"
                    message += f"{i}. 💰 {offer['price']} TND | Min: {min_tnd} | Max: {max_tnd} USDT\n"

            # 🔴 BUY TAB (Your Competition)
            if buy_tab:
                message += "\n🔴 BUY TAB (Your Competition)\n"
                message += f"📉 Lowest Seller Price: {buy_tab[0]['price']} TND\n\n"
                for i, offer in enumerate(buy_tab[:10], start=1):
                    message += f"{i}. 💵 {offer['price']} TND\n"

            await bot.send_message(chat_id=CHAT_ID, text=message)

        except Exception as e:
            await bot.send_message(chat_id=CHAT_ID, text=f"⚠️ Error: {e}")

        await asyncio.sleep(60)  # update every minute

if __name__ == "__main__":
    asyncio.run(main_loop())