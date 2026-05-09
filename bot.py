import ccxt
import pandas as pd
from ta.trend import EMAIndicator
from ta.momentum import RSIIndicator
from telegram import Bot
import asyncio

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
LIMIT = 100

# =========================
# EXCHANGE
# =========================

exchange = ccxt.binance()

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

                rsi = RSIIndicator(
                    close=df["close"],
                    window=14
                ).rsi()

                df["ema50"] = ema_50
                df["rsi"] = rsi

                # =========================
                # LAST VALUES
                # =========================

                last_close = df["close"].iloc[-1]
                last_ema50 = df["ema50"].iloc[-1]
                last_rsi = df["rsi"].iloc[-1]

                # =========================
                # SIGNAL LOGIC
                # =========================

                signal = None

                # BUY CONDITION
                if (
                    last_close > last_ema50
                    and last_rsi > 55
                    and last_rsi < 70
                ):
                    signal = "BUY"

                # SELL CONDITION
                elif (
                    last_close < last_ema50
                    and last_rsi < 45
                    and last_rsi > 30
                ):
                    signal = "SELL"

                # =========================
                # SEND ALERT ONLY IF VALID
                # =========================

                if signal:

                    message = f'''
🚀 HAWK AI SIGNALS 🚀

📊 Pair: {SYMBOL}
⏰ Timeframe: 15m

💰 Price: {round(last_close, 2)}
📈 EMA50: {round(last_ema50, 2)}
⚡ RSI: {round(last_rsi, 2)}

🔥 SIGNAL: {signal}

✅ High Probability Setup Detected
'''

                    await send_message(message)

                    print(f"{SYMBOL} signal sent!")

                else:

                    print(f"{SYMBOL} → No valid setup.")

            # WAIT 5 MINUTES
            await asyncio.sleep(300)

        except Exception as e:

            print("Error:", e)

            await asyncio.sleep(60)

asyncio.run(main())