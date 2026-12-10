
import os
import requests
import json
from datetime import datetime
from zoneinfo import ZoneInfo

API_KEY = os.getenv("TWELVE_DATA_API_KEY")

PAIRS = [
    "EUR/USD", "GBP/USD", "USD/JPY",
    "USD/CAD", "GBP/JPY", "USD/CHF",
    "AUD/USD", "NZD/USD", "EUR/GBP"
]

URL = "https://api.twelvedata.com/time_series"
results = []

def calculate_ema(prices, period=20):
    multiplier = 2 / (period + 1)
    ema_values = [None] * len(prices)

    ema = sum(prices[:period]) / period
    ema_values[period - 1] = ema

    for i in range(period, len(prices)):
        ema = prices[i] * multiplier + ema * (1 - multiplier)
        ema_values[i] = ema

    return ema_values

today_sydney = datetime.now(
    ZoneInfo("Australia/Sydney")
).date()

for pair in PAIRS:
    print(f"\nScanning {pair}...")

    params = {
        "symbol": pair,
        "interval": "1day",
        "outputsize": 100,
        "apikey": API_KEY
    }

    try:
        response = requests.get(URL, params=params, timeout=30)
        data = response.json()

        if "values" not in data:
            print("ERROR:", data)
            continue

        candles = sorted(
            data["values"],
            key=lambda x: x["datetime"]
        )

        completed = [
            c for c in candles
            if datetime.strptime(
                c["datetime"], "%Y-%m-%d"
            ).date() < today_sydney
        ]

        if len(completed) < 22:
            print("Not enough completed candles")
            continue

        closes = [float(c["close"]) for c in completed]
        emas = calculate_ema(closes)

        previous_price = closes[-2]
        current_price = closes[-1]

        previous_ema = emas[-2]
        current_ema = emas[-1]

        signal = None

        if previous_price <= previous_ema and current_price > current_ema:
            signal = "UP"

        elif previous_price >= previous_ema and current_price < current_ema:
            signal = "DOWN"

        if signal:
            results.append({
                "pair": pair.replace("/", ""),
                "signal": signal,
                "price": round(current_price, 6),
                "ema20": round(current_ema, 6),
                "date": completed[-1]["datetime"]
            })
            print("NEW CROSS:", signal)
        else:
            print("No new cross")

    except Exception as e:
        print("ERROR:", e)

output = {
    "updated": datetime.now().isoformat(),
    "total_signals": len(results),
    "signals": results
}

with open("forex.json", "w") as f:
    json.dump(output, f, indent=2)

print("\nTOTAL NEW CROSSES:", len(results))
