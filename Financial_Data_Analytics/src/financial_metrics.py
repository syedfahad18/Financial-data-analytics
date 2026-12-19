import numpy as np

TRADING_DAYS = 252


def daily_changes(close):
    """Price change from one day to the next."""
    return np.diff(close)


def daily_returns(close):
    """Daily percentage return."""
    return np.round(np.diff(close) / close[:-1] * 100, 4)


def total_return(close):
    """Percentage gain or loss between the first and last close."""
    return round(float((close[-1] / close[0] - 1) * 100), 2)


def volatility(returns):
    """Standard deviation of daily returns, daily and annualised."""
    daily = np.std(returns, ddof=1)
    return round(float(daily), 3), round(float(daily * np.sqrt(TRADING_DAYS)), 2)


def max_drawdown(close):
    """Largest drop from a previous peak, as a negative percentage."""
    peaks = np.maximum.accumulate(close)
    return round(float(np.min((close - peaks) / peaks) * 100), 2)


def risk_level(daily_volatility):
    """Label risk from daily volatility (% per day)."""
    return str(np.where(daily_volatility < 1.0, "Low",
                        np.where(daily_volatility < 1.4, "Moderate", "High")))


def correlation_matrix(returns_by_ticker):
    """Correlation of daily returns between every pair of assets."""
    tickers = list(returns_by_ticker)
    matrix = np.corrcoef(np.array([returns_by_ticker[t] for t in tickers]))
    return tickers, np.round(matrix, 2).tolist()
