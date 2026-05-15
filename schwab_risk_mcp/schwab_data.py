"""Fetches account and market data from the Schwab API."""

import pandas as pd
from datetime import datetime, timedelta
from schwab.client import Client
import schwab


def get_accounts(client: Client) -> list[dict]:
    """Returns all linked accounts with balances."""
    resp = client.get_accounts(fields=[Client.Account.Fields.POSITIONS])
    resp.raise_for_status()
    data = resp.json()

    accounts = []
    for entry in data:
        acc = entry.get("securitiesAccount", {})
        accounts.append({
            "account_number": acc.get("accountNumber"),
            "account_type": acc.get("type"),
            "net_liquidation": acc.get("currentBalances", {}).get("liquidationValue", 0),
            "cash_balance": acc.get("currentBalances", {}).get("cashBalance", 0),
            "positions": _parse_positions(acc.get("positions", [])),
        })
    return accounts


def _parse_positions(raw: list) -> list[dict]:
    positions = []
    for p in raw:
        instrument = p.get("instrument", {})
        positions.append({
            "symbol": instrument.get("symbol", "UNKNOWN"),
            "asset_type": instrument.get("assetType", ""),
            "quantity": p.get("longQuantity", 0),
            "average_price": p.get("averagePrice", 0),
            "market_value": p.get("marketValue", 0),
            "unrealized_pnl": p.get("currentDayProfitLoss", 0),
        })
    return positions


def get_price_history(client: Client, symbol: str, days: int = 365) -> pd.Series:
    """Returns a daily closing price series for a symbol."""
    end = datetime.now()
    start = end - timedelta(days=days)

    resp = client.get_price_history(
        symbol,
        period_type=Client.PriceHistory.PeriodType.YEAR,
        period=Client.PriceHistory.Period.ONE_YEAR,
        frequency_type=Client.PriceHistory.FrequencyType.DAILY,
        frequency=Client.PriceHistory.Frequency.DAILY,
        start_datetime=start,
        end_datetime=end,
    )
    resp.raise_for_status()
    data = resp.json()

    candles = data.get("candles", [])
    if not candles:
        return pd.Series(dtype=float)

    series = pd.Series(
        {datetime.fromtimestamp(c["datetime"] / 1000): c["close"] for c in candles}
    )
    series.index = pd.to_datetime(series.index)
    return series.sort_index()
