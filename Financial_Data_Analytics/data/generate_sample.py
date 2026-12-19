"""Builds data/financial_data.csv: SAMPLE data for five fictional companies.
Nothing here comes from a real market. Run it once to recreate the file."""
import csv
import os
import random
from datetime import date, timedelta

random.seed(42)

# ticker, name, start price, daily drift, daily noise, market beta, base volume
ASSETS = [
    ("ARTC", "Aurora Tech", 120.0, 0.0012, 0.014, 1.4, 2_400_000),
    ("NWE", "Northwind Energy", 58.0, 0.0004, 0.012, 0.9, 3_100_000),
    ("HLX", "Helix Health", 84.0, 0.0008, 0.009, 0.6, 1_700_000),
    ("SMR", "Summit Retail", 42.0, 0.0002, 0.013, 1.1, 2_800_000),
    ("CRB", "Crestline Bank", 67.0, 0.0006, 0.008, 0.8, 2_000_000),
]
DAYS = 90


def trading_days(count):
    day = date(2024, 1, 2)
    days = []
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


def main():
    days = trading_days(DAYS)
    market = [random.gauss(0, 0.008) for _ in days]
    rows = []
    for ticker, name, price, drift, noise, beta, base_volume in ASSETS:
        for i, day in enumerate(days):
            opening = price * (1 + random.gauss(0, 0.003))
            change = drift + beta * market[i] + random.gauss(0, noise)
            closing = price * (1 + change)
            high = max(opening, closing) * (1 + random.uniform(0.001, 0.01))
            low = min(opening, closing) * (1 - random.uniform(0.001, 0.01))
            volume = int(base_volume * random.uniform(0.7, 1.4))
            rows.append([ticker, name, day.isoformat(), round(opening, 2),
                         round(high, 2), round(low, 2), round(closing, 2), volume])
            price = closing

    # Real files are messy, so leave a few problems for the cleaning step.
    rows[30][6] = ""            # missing close (ARTC)
    rows[185][7] = ""           # missing volume (SMR)
    rows.insert(61, list(rows[60]))  # duplicated row (ARTC)

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "financial_data.csv")
    with open(path, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["ticker", "asset", "date", "open", "high", "low", "close", "volume"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {path}")


if __name__ == "__main__":
    main()
