"""
Market data layer — abstracts over live (Schwab API) and mock (yfinance) sources.
In mock mode, yfinance provides real historical prices for realistic risk calculations.
"""

import os
import pandas as pd
import yfinance as yf


def get_price_history(symbol: str, days: int = 365, client=None) -> pd.Series:
    """
    Returns a daily closing price Series indexed by date.
    Uses yfinance in mock mode; Schwab API when a client is provided.
    """
    if client is not None:
        from schwab_risk_mcp.schwab_data import get_price_history as schwab_prices
        return schwab_prices(client, symbol, days)

    period = "1y" if days <= 365 else "2y"
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period)
    if hist.empty:
        return pd.Series(dtype=float)
    series = hist["Close"].copy()
    series.index = pd.to_datetime(series.index).tz_localize(None)
    return series.sort_index()


def get_accounts(client=None) -> list[dict]:
    if client is not None:
        from schwab_risk_mcp.schwab_data import get_accounts as schwab_accounts
        return schwab_accounts(client)

    from schwab_risk_mcp.mock_data import MOCK_ACCOUNTS
    return MOCK_ACCOUNTS
