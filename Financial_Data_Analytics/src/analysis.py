import numpy as np


def price_summary(close, dates):
    """Basic statistics for one asset's closing prices."""
    top, bottom = np.argmax(close), np.argmin(close)
    p25, p50, p75, p95 = np.percentile(close, [25, 50, 75, 95])
    return {
        "mean": round(float(np.mean(close)), 2),
        "median": round(float(np.median(close)), 2),
        "max": round(float(np.max(close)), 2),
        "max_date": dates[top],
        "min": round(float(np.min(close)), 2),
        "min_date": dates[bottom],
        "std": round(float(np.std(close, ddof=1)), 2),
        "variance": round(float(np.var(close, ddof=1)), 2),
        "percentiles": {"p25": round(float(p25), 2), "p50": round(float(p50), 2),
                        "p75": round(float(p75), 2), "p95": round(float(p95), 2)},
    }


def return_histogram(returns, bins=10):
    """Count daily returns in equal-width bins for the distribution chart."""
    counts, edges = np.histogram(returns, bins=bins)
    return {"counts": counts.tolist(), "edges": np.round(edges, 2).tolist()}


def rank_assets(values_by_ticker):
    """Return tickers ordered from the highest value to the lowest."""
    tickers = list(values_by_ticker)
    values = np.array([values_by_ticker[t] for t in tickers])
    order = np.argsort(values)[::-1]
    return [tickers[i] for i in order]
