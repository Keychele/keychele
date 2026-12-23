import telebot, os, threading
from flask import Flask

TOKEN = os.environ.get("TOKEN")
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Keychele ako online!"

watchlist = {
    "SCOM": {"name": "Safaricom", "price": 32.45, "change": 1.2},
    "KCB": {"name": "KCB Group", "price": 85.75, "change": -0.8},
    "EQTY": {"name": "Equity Bank", "price": 54.30, "change": 0.5},
    "I&M": {"name": "I&M Bank", "price": 62.00, "change": 0.9},
    "KNRE": {"name": "Kenya Re", "price": 2.85, "change": -1.5},
    "KPLC": {"name": "Kenya Power", "price": 8.10, "change": 2.3},
    "KQ": {"name": "Kenya Airways", "price": 4.25, "change": -0.4},
    "QUICK": {"name": "Quick Mart", "price": 15.00, "change": 0.0},
    "CTUM": {"name": "Centum", "price": 12.60, "change": 1.1},
}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Eh msee! Mimi ni Keychele, rafiki yako wa Turbo. Andika /nse nikupe summary ya watchlist yako.")

@bot.message_handler(commands=['nse'])
def nse(message):
    text = "📊 NSE WATCHLIST YAKO\n\n"
    for code, data in watchlist.items():
        emoji = "🟢" if data['change'] >= 0 else "🔴"
        text += f"{emoji} {data['name']} ({code}): KES {data['price']} ({data['change']}%)\n"
    bot.reply_to(message, text)

@bot.message_handler(func=lambda m: True)
def all_messages(message):
    txt = message.text.upper().strip()
    if txt in watchlist:
        data = watchlist[txt]
        bot.reply_to(message, f"{data['name']} iko KES {data['price']} leo, change {data['change']}%.")
    elif txt == "NSE":
        nse(message)
    else:
        bot.reply_to(message, "Nimeskia msee. Niambie zaidi, niko hapa kama rafiki yako. Na kama ni stocks, niambie 'nse' nikupe summary.")

def run_bot():
    print("Keychele ako online...")
    bot.infinity_polling()

threading.Thread(target=run_bot).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
