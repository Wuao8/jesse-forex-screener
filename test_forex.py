
import os
import requests

API_KEY = os.getenv("TWELVE_DATA_API_KEY")

url = "https://api.twelvedata.com/time_series"

pairs = ["EUR/USD", "GBP/USD", "USD/JPY"]

for pair in pairs:
    print(f"\nScanning {pair}...")

    params = {
        "symbol": pair,
        "interval": "1day",
        "outputsize": 5,
        "apikey": API_KEY
    }

    response = requests.get(url, params=params, timeout=20)
    data = response.json()

    if "values" in data:
        print("SUCCESS!")
        for candle in data["values"]:
            print(candle["datetime"], candle["close"])
    else:
        print("ERROR:", data)
