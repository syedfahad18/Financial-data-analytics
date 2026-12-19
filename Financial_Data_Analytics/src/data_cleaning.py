import numpy as np

NUMBER_COLUMNS = ["open", "high", "low", "close", "volume"]


def to_float(text):
    """Convert text to float. Blank or invalid values become NaN."""
    try:
        return float(text)
    except (TypeError, ValueError):
        return np.nan


def remove_duplicates(rows):
    """Drop repeated ticker/date rows and return the rows plus how many were removed."""
    seen = set()
    unique = []
    for row in rows:
        key = (row["ticker"], row["date"])
        if key not in seen:
            seen.add(key)
            unique.append(row)
    return unique, len(rows) - len(unique)


def fill_missing(values):
    """Fill NaN with the previous day's value (the next value if the first is missing)."""
    values = values.copy()
    for i in np.where(np.isnan(values))[0]:
        values[i] = values[i - 1] if i > 0 else np.nan
    if np.isnan(values[0]):
        values[0] = values[~np.isnan(values)][0]
    return values


def clean_data(rows):
    """Clean raw rows and return (data per ticker, cleaning report)."""
    rows, duplicates = remove_duplicates(rows)
    rows = sorted(rows, key=lambda r: (r["ticker"], r["date"]))

    report = {"rows_loaded": len(rows) + duplicates, "duplicates_removed": duplicates,
              "missing_filled": 0, "price_ranges_fixed": 0}
    data = {}
    for ticker in dict.fromkeys(r["ticker"] for r in rows):
        group = [r for r in rows if r["ticker"] == ticker]
        asset = {"name": group[0]["asset"], "dates": [r["date"] for r in group]}

        for column in NUMBER_COLUMNS:
            values = np.array([to_float(r[column]) for r in group])
            report["missing_filled"] += int(np.sum(np.isnan(values)))
            asset[column] = fill_missing(values)

        # High must be the day's top price and low the bottom one.
        high = np.maximum(asset["high"], np.maximum(asset["open"], asset["close"]))
        low = np.minimum(asset["low"], np.minimum(asset["open"], asset["close"]))
        report["price_ranges_fixed"] += int(np.sum(high != asset["high"]) + np.sum(low != asset["low"]))
        asset["high"], asset["low"] = high, low
        data[ticker] = asset

    report["rows_clean"] = sum(len(a["close"]) for a in data.values())
    return data, report
