
import os
import requests
import json
from datetime import datetime, timezone

API_KEY = os.getenv("TWELVE_DATA_API_KEY")

PAIRS = [
    "EUR/USD",
    "GBP/USD",
    "USD/JPY",
    "USD/CAD",
    "GBP/JPY",
    "USD/CHF",
    "AUD/USD",
    "NZD/USD",
    "EUR/GBP"
]

BASE_URL = "https://api.twelvedata.com/time_series"

results = []

def calculate_ema(prices, period=20):
    multiplier = 2 / (period + 1)
    ema = prices[0]

    for price in prices[1:]:
        ema = (price * multiplier) + (ema * (1 - multiplier))

    return ema

for pair in PAIRS:
    print(f"Scanning {pair}...")

    params = {
        "symbol": pair,
        "interval": "1day",
        "outputsize": 60,
        "apikey": API_KEY
    }

    response = requests.get(BASE_URL, params=params, timeout=30)
    data = response.json()

    if "values" not in data:
        print("ERROR:", data)
        continue

    candles = sorted(
        data["values"],
        key=lambda x: x["datetime"]
    )

    # Escludiamo la candela giornaliera ancora aperta.
    today = datetime.now(timezone.utc).date()

    completed = [
        c for c in candles
        if datetime.strptime(
            c["datetime"], "%Y-%m-%d"
        ).date() < today
    ]

    if len(completed) < 22:
        print("Not enough data")
        continue

    closes = [float(c["close"]) for c in completed]

    previous_ema = calculate_ema(closes[:-1][-20:])
    current_ema = calculate_ema(closes[-20:])

    previous_price = closes[-2]
    current_price = closes[-1]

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

output = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "total_signals": len(results),
    "signals": results
}

with open("forex.json", "w") as f:
    json.dump(output, f, indent=2)

print("\nTOTAL NEW CROSSES:", len(results))
