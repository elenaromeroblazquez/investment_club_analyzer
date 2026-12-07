

import csv
from datetime import datetime, timezone
from pathlib import Path

import requests

API_URL = "https://api.coingecko.com/api/v3/simple/price"

response = requests.get(
    API_URL,
    params={
        "ids": "bitcoin,ethereum",
        "vs_currencies": "usd",
    },
    timeout=20,
)

response.raise_for_status()
prices = response.json()

data_file = Path(__file__).parent / "data" / "market_prices.csv"
data_file.parent.mkdir(parents=True, exist_ok=True)

fetched_at = datetime.now(timezone.utc).isoformat()

with data_file.open("w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow(["asset_name", "price_usd", "fetched_at"])

    for coin_id, asset_name in [
        ("bitcoin", "Bitcoin"),
        ("ethereum", "Ethereum"),
    ]:
        price = prices[coin_id]["usd"]
        writer.writerow([asset_name, price, fetched_at])
        print(f"{asset_name}: ${price:,.2f}")

print("Real market prices saved successfully!")

