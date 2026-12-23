import telebot, os, threading, requests
from flask import Flask

TOKEN = os.environ.get("TOKEN")
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Keychele ako online!"

# Bei za zamani - kama backup kama internet imekataa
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

# Yahoo tickers za NSE
yahoo_map = {
    "SCOM": "SCOM.NR",
    "KCB": "KCB.NR",
    "EQTY": "EQTY.NR",
    "KPLC": "KPLC.NR",
    "KQ": "KQ.NR",
    "KNRE": "KNRE.NR",
    "CTUM": "CTUM.NR",
}

def get_live_nse(code):
    try:
        ticker = yahoo_map.get(code)
        if not ticker:
            return None
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
        data = r.json()["chart"]["result"][0]
        meta = data["meta"]
        price = meta.get("regularMarketPrice")
        prev = meta.get("previousClose") or meta.get("chartPreviousClose")
        if price and prev:
            change = round(((price - prev) / prev) * 100, 2)
            return {"price": price, "change": change}
    except Exception as e:
        print(f"Yahoo failed {code}: {e}")
    return None

def get_crypto():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,tether&vs_currencies=usd,kes&include_24hr_change=true"
        r = requests.get(url, timeout=8)
        return r.json()
    except Exception as e:
        print(f"Crypto failed: {e}")
        return None

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Eh msee! Mimi ni Keychele, rafiki yako wa Turbo 🔥\n\nAndika:\n/nse - Bei za NSE Live\n/crypto - Bei za Crypto Live\n/live - Zote pamoja")

@bot.message_handler(commands=['nse', 'live'])
def nse(message):
    text = "📊 NSE WATCHLIST - LIVE\n\n"
    live_count = 0
    for code, data in watchlist.items():
        live = get_live_nse(code)
        if live:
            price = live["price"]
            change = live["change"]
            live_count += 1
        else:
            price = data["price"]
            change = data["change"]
        emoji = "🟢" if change >= 0 else "🔴"
        text += f"{emoji} {data['name']} ({code}): KES {price} ({change}%)\n"
    if live_count > 0:
        text += f"\n✅ {live_count} bei halisi kutoka sokoni"
    else:
        text += "\n⚠️ Bei za backup - soko limefungwa / net imekataa"
    bot.reply_to(message, text)

@bot.message_handler(commands=['crypto'])
def crypto(message):
    data = get_crypto()
    if not data:
        bot.reply_to(message, "Msee, Crypto API imelala kidogo. Jaribu tena baada ya dakika 1.")
        return
    btc = data["bitcoin"]
    eth = data["ethereum"]
    usdt = data["tether"]
    text = "🪙 CRYPTO LIVE\n\n"
    text += f"🟠 Bitcoin: KES {btc['kes']:,.0f} (${btc['usd']:,.0f}) ({btc.get('usd_24h_change', 0):.2f}%)\n"
    text += f"🔵 Ethereum: KES {eth['kes']:,.0f} (${eth['usd']:,.0f}) ({eth.get('usd_24h_change', 0):.2f}%)\n"
    text += f"💵 USDT: KES {usdt['kes']:.2f} (${usdt['usd']:.2f})\n"
    bot.reply_to(message, text)

@bot.message_handler(func=lambda m: True)
def all_messages(message):
    txt = message.text.upper().strip()
    if txt in watchlist:
        live = get_live_nse(txt)
        data = watchlist[txt]
        if live:
            bot.reply_to(message, f"{data['name']} iko KES {live['price']} sai LIVE, change {live['change']}%. 🔥")
        else:
            bot.reply_to(message, f"{data['name']} iko KES {data['price']} (bei ya backup), change {data['change']}%.")
    elif txt == "NSE":
        nse(message)
    elif txt in ["CRYPTO", "BTC", "BITCOIN"]:
        crypto(message)
    else:
        bot.reply_to(message, "Nimeskia msee. Niambie zaidi, niko hapa kama rafiki yako. Jaribu /nse au /crypto nikupe bei halisi.")

def run_bot():
    print("Keychele ako online...")
    bot.infinity_polling()

threading.Thread(target=run_bot).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
