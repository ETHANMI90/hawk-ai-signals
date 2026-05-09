import ccxt
import pandas as pd
from ta.trend import EMAIndicator
from ta.momentum import RSIIndicator
from telegram import Bot
import asyncio
from flask import Flask
from threading import Thread

# =========================
# TELEGRAM SETTINGS
# =========================

BOT_TOKEN = "YOUR_NEW_TOKEN_HERE"
CHANNEL_USERNAME = "@hawk_ai_signals"

# =========================
# MARKET SETTINGS
# =========================

SYMBOLS = [
    "BTC/USDT",
    "ETH/USDT"
]

TIMEFRAME = "15m"
LIMIT = 200

# =========================
# EXCHANGE
# =========================

exchange = ccxt.binance()

# =========================
# DUPLICATE SIGNAL PROTECTION
# =========================

last_signals = {}

# =========================
# SEND TELEGRAM MESSAGE
# =========================

async def send_message(message):

    bot = Bot(token=BOT_TOKEN)

    await bot.send_message(
        chat_id=CHANNEL_USERNAME,
        text=message
    )

# =========================
# MAIN LOOP
# =========================

async def main():

    while True:

        try:

            for SYMBOL in SYMBOLS:

                bars = exchange.fetch_ohlcv(
                    SYMBOL,
                    timeframe=TIMEFRAME,
                    limit=LIMIT
                )

                df = pd.DataFrame(
                    bars,
                    columns=[
                        "timestamp",
                        "open",
                        "high",
                        "low",
                        "close",
                        "volume"
                    ]
                )

                # =========================
                # INDICATORS
                # =========================

                ema_50 = EMAIndicator(
                    close=df["close"],
                    window=50
                ).ema_indicator()

                ema_200 = EMAIndicator(
                    close=df["close"],
                    window=200
                ).ema_indicator()

                rsi = RSIIndicator(
                    close=df["close"],
                    window=14
                ).rsi()

                df["ema50"] = ema_50
                df["ema200"] = ema_200
                df["rsi"] = rsi

                # =========================
                # LAST VALUES
                # =========================

                last_close = df["close"].iloc[-1]
                last_ema50 = df["ema50"].iloc[-1]
                last_ema200 = df["ema200"].iloc[-1]
                last_rsi = df["rsi"].iloc[-1]

                signal = None

                # =========================
                # BUY CONDITIONS
                # =========================

                if (
                    last_close > last_ema50
                    and last_close > last_ema200
                    and last_rsi > 55
                    and last_rsi < 70
                ):
                    signal = "BUY"

                # =========================
                # SELL CONDITIONS
                # =========================

                elif (
                    last_close < last_ema50
                    and last_close < last_ema200
                    and last_rsi < 45
                    and last_rsi > 30
                ):
                    signal = "SELL"

                # =========================
                # SEND ONLY NEW SIGNALS
                # =========================

                previous_signal = last_signals.get(SYMBOL)

                if signal and signal != previous_signal:

                    entry = round(last_close, 2)

                    # BUY TP/SL
                    if signal == "BUY":

                        sl = round(entry * 0.992, 2)
                        tp1 = round(entry * 1.008, 2)
                        tp2 = round(entry * 1.015, 2)

                    # SELL TP/SL
                    else:

                        sl = round(entry * 1.008, 2)
                        tp1 = round(entry * 0.992, 2)
                        tp2 = round(entry * 0.985, 2)

                    message = f'''
🚀 HAWK AI SIGNALS 🚀

📊 Pair: {SYMBOL}
⏰ Timeframe: {TIMEFRAME}

🔥 SIGNAL: {signal}

💰 Entry: {entry}

🎯 TP1: {tp1}
🎯 TP2: {tp2}

🛑 Stop Loss: {sl}

📈 EMA50: {round(last_ema50, 2)}
📉 EMA200: {round(last_ema200, 2)}
⚡ RSI: {round(last_rsi, 2)}

✅ High Probability Setup
✅ Trend Confirmed
✅ Risk Managed
'''

                    await send_message(message)

                    print(f"{SYMBOL} {signal} signal sent!")

                    last_signals[SYMBOL] = signal

                else:

                    print(f"{SYMBOL} → No new valid setup.")

            await asyncio.sleep(300)

        except Exception as e:

            print("Error:", e)

            await asyncio.sleep(60)

# =========================
# KEEP RENDER ALIVE
# =========================

app = Flask('')

@app.route('/')
def home():
    return "Hawk AI Signals Bot Running!"

def run_web():
    app.run(host='0.0.0.0', port=10000)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

# =========================
# START BOT
# =========================

keep_alive()

asyncio.run(main())