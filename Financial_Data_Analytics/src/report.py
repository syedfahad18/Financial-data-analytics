"""Builds the full analysis result used by the notebook, main.py and the API."""
import ast
import os

import numpy as np

from src.analysis import price_summary, rank_assets, return_histogram
from src.data_cleaning import clean_data
from src.data_loader import default_data_path, load_csv
from src.financial_metrics import (correlation_matrix, daily_changes, daily_returns,
                                   max_drawdown, risk_level, total_return, volatility)
from src.insights import build_insights

SOURCE_FILES = ["data_loader.py", "data_cleaning.py", "analysis.py",
                "financial_metrics.py", "insights.py"]


def analyze_asset(asset):
    close = asset["close"]
    returns = daily_returns(close)
    vol_daily, vol_annual = volatility(returns)
    return {
        "name": asset["name"],
        "dates": asset["dates"],
        "close": np.round(close, 2).tolist(),
        "returns": returns.tolist(),
        "stats": price_summary(close, asset["dates"]),
        "histogram": return_histogram(returns),
        "metrics": {
            "total_return": total_return(close),
            "avg_daily_return": round(float(np.mean(returns)), 3),
            "volatility_daily": vol_daily,
            "volatility_annual": vol_annual,
            "max_drawdown": max_drawdown(close),
            "risk": risk_level(vol_daily),
            "big_drops": int(np.sum(returns < -2)),
        },
    }


def numpy_examples(asset, other):
    """Each example is run for real, so the shown output is a calculated result."""
    close, volume = asset["close"], asset["volume"]
    returns, other_returns = daily_returns(close), daily_returns(other["close"])
    context = {"np": np, "close": close, "volume": volume, "returns": returns,
               "other_returns": other_returns, "raw_closes": close[:5].tolist()}
    items = [
        ("np.array()", "Turn Python lists of prices into arrays so maths works on every value at once.",
         "np.array(raw_closes, dtype=float)", "First five closing prices as a float array."),
        ("np.mean()", "Average closing price.", "np.mean(close)", "The typical price level over the period."),
        ("np.median()", "Middle closing price, less affected by spikes.", "np.median(close)",
         "If the median is far from the mean, a few extreme days are pulling the average."),
        ("np.std()", "How far prices spread around the mean (sample standard deviation).",
         "np.std(close, ddof=1)", "A larger value means a more unstable price."),
        ("np.var()", "Variance of daily returns, the squared spread.", "np.var(returns, ddof=1)",
         "Variance is the base for the volatility figure."),
        ("np.max()", "Highest close.", "np.max(close)", "The peak price in the dataset."),
        ("np.min()", "Lowest close.", "np.min(close)", "The lowest price in the dataset."),
        ("np.sum()", "Total shares traded.", "np.sum(volume)", "Adds up the volume column."),
        ("np.diff()", "Day-to-day price change.", "np.diff(close)[:5]",
         "Each value is today's close minus yesterday's. Used to get daily returns."),
        ("np.percentile()", "Price levels that 25%, 50%, 75% and 95% of days stayed under.",
         "np.percentile(close, [25, 50, 75, 95])", "Shows where prices usually sit."),
        ("np.corrcoef()", "How closely two assets' daily returns move together.",
         f"np.corrcoef(returns, other_returns)[0, 1]",
         "Close to 1 means they rise and fall together. Near 0 means no link."),
        ("np.argmax()", "Position of the highest close.", "np.argmax(close)",
         "The index is used to look up the date of the peak."),
        ("np.argmin()", "Position of the lowest close.", "np.argmin(close)",
         "The index is used to look up the date of the low."),
        ("np.where()", "Find the days when the return fell by more than 2%.",
         "np.where(returns < -2)[0]", "Returns the positions of the big drop days."),
        ("np.sort()", "Three worst daily returns.", "np.sort(returns)[:3]",
         "Sorting puts the biggest losses first."),
        ("np.round()", "Tidy the average daily return to 3 decimals.", "np.round(np.mean(returns), 3)",
         "Keeps displayed results readable."),
    ]
    examples = []
    for name, purpose, code, explanation in items:
        value = eval(code, {}, context)
        if isinstance(value, np.ndarray):
            output = np.array2string(np.round(value, 4), separator=", ")
        else:
            output = str(round(float(value), 4))
        examples.append({"name": name, "purpose": purpose, "code": code,
                         "explanation": explanation, "output": output})
    return examples


def describe_source(root):
    """Read the real source files and list each function with its docstring."""
    sources = []
    for name in SOURCE_FILES:
        with open(os.path.join(root, "src", name)) as file:
            text = file.read()
        functions = [{"name": n.name, "doc": ast.get_docstring(n) or ""}
                     for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)]
        sources.append({"file": f"src/{name}", "code": text, "functions": functions})
    return sources


def add_results(sources, cleaning, assets, comparison, correlation, first):
    """Attach a short real output to each source file for the code showcase."""
    a = assets[first]
    results = {
        "data_loader.py": f"load_csv() returned {cleaning['rows_loaded']} raw rows",
        "data_cleaning.py": (f"duplicates removed: {cleaning['duplicates_removed']}\n"
                             f"missing values filled: {cleaning['missing_filled']}\n"
                             f"clean rows: {cleaning['rows_clean']}"),
        "analysis.py": f"{first} price_summary(): {a['stats']['mean']} mean, {a['stats']['median']} median\n"
                       f"ranking by return: {comparison['ranking']}",
        "financial_metrics.py": f"{first}: {a['metrics']}\ncorrelation tickers: {correlation['tickers']}",
        "insights.py": "build_insights() wrote 5 findings (see Insights section)",
    }
    for source in sources:
        source["result"] = results[source["file"].split("/")[-1]]


def build_report(root):
    rows = load_csv(default_data_path(root))
    data, cleaning = clean_data(rows)
    assets = {t: analyze_asset(a) for t, a in data.items()}

    tickers, matrix = correlation_matrix({t: daily_returns(a["close"]) for t, a in data.items()})
    comparison = {"ranking": rank_assets({t: a["metrics"]["total_return"] for t, a in assets.items()})}
    correlation = {"tickers": tickers, "matrix": matrix}

    first, second = tickers[0], tickers[1]
    sources = describe_source(root)
    explorer = [{"ticker": t, "asset": a["name"], "date": d, "open": round(float(o), 2),
                 "high": round(float(h), 2), "low": round(float(l), 2),
                 "close": round(float(c), 2), "volume": int(v)}
                for t, a in data.items()
                for d, o, h, l, c, v in zip(a["dates"], a["open"], a["high"], a["low"], a["close"], a["volume"])]

    add_results(sources, cleaning, assets, comparison, correlation, first)

    return {
        "meta": {"title": "Financial Data Analytics System", "data_kind": "Sample data (fictional companies, not live market data)",
                 "records": len(explorer), "assets": len(assets), "days": len(data[first]["close"]),
                 "start": data[first]["dates"][0], "end": data[first]["dates"][-1],
                 "numpy_version": np.__version__, "example_asset": first, "example_other": second},
        "cleaning": cleaning,
        "assets": assets,
        "comparison": comparison,
        "correlation": correlation,
        "insights": build_insights(assets, comparison, correlation),
        "numpy_examples": numpy_examples(data[first], data[second]),
        "sources": sources,
        "rows": explorer,
    }
