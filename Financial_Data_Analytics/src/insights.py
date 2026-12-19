import numpy as np


def build_insights(assets, comparison, correlation):
    """Turn the calculated numbers into short written findings."""
    returns = {t: a["metrics"]["total_return"] for t, a in assets.items()}
    vols = {t: a["metrics"]["volatility_daily"] for t, a in assets.items()}
    best, worst = max(returns, key=returns.get), min(returns, key=returns.get)
    steady, wild = min(vols, key=vols.get), max(vols, key=vols.get)

    tickers, matrix = correlation["tickers"], np.array(correlation["matrix"])
    upper = np.triu_indices(len(tickers), k=1)
    pair = int(np.argmax(matrix[upper]))
    top_pair = (tickers[upper[0][pair]], tickers[upper[1][pair]], float(matrix[upper][pair]))

    return [
        f"{best} had the best total return at {returns[best]}%, while {worst} returned {returns[worst]}%.",
        f"{steady} was the steadiest asset (daily volatility {vols[steady]}%). {wild} swung the most ({vols[wild]}%).",
        f"{top_pair[0]} and {top_pair[1]} moved together most closely (correlation {top_pair[2]:.2f}).",
        f"{comparison['ranking'][0]} ranks first on return; {comparison['ranking'][-1]} ranks last.",
        f"Average total return across all assets was {round(float(np.mean(list(returns.values()))), 2)}%.",
    ]
