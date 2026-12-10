
import os
import requests

API_KEY = os.getenv("ALPACA_API_KEY")
SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")

url = "https://data.alpaca.markets/v1beta1/forex/latest/rates"

params = {
    "currency_pairs": "EUR/USD,GBP/USD,USD/JPY"
}

headers = {
    "APCA-API-KEY-ID": API_KEY,
    "APCA-API-SECRET-KEY": SECRET_KEY
}

response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=20
)

print("HTTP:", response.status_code)
print(response.text)
