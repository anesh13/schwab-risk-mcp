"""Portfolio risk metric calculations."""

import numpy as np
import pandas as pd
from dataclasses import dataclass


TRADING_DAYS_PER_YEAR = 252
RISK_FREE_RATE_ANNUAL = 0.05  # approximate current T-bill rate


@dataclass
class RiskMetrics:
    symbol: str
    annualized_volatility: float
    beta: float | None
    sharpe_ratio: float
    max_drawdown: float
    current_drawdown: float
    annualized_return: float


def _daily_returns(prices: pd.Series) -> pd.Series:
    return prices.pct_change().dropna()


def annualized_volatility(prices: pd.Series) -> float:
    returns = _daily_returns(prices)
    return float(returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR))


def beta(asset_prices: pd.Series, benchmark_prices: pd.Series) -> float | None:
    asset_returns = _daily_returns(asset_prices)
    bench_returns = _daily_returns(benchmark_prices)

    aligned = pd.concat([asset_returns, bench_returns], axis=1).dropna()
    if len(aligned) < 20:
        return None

    cov_matrix = np.cov(aligned.iloc[:, 0], aligned.iloc[:, 1])
    bench_var = cov_matrix[1, 1]
    if bench_var == 0:
        return None
    return float(cov_matrix[0, 1] / bench_var)


def sharpe_ratio(prices: pd.Series) -> float:
    returns = _daily_returns(prices)
    daily_rf = RISK_FREE_RATE_ANNUAL / TRADING_DAYS_PER_YEAR
    excess = returns - daily_rf
    if excess.std() == 0:
        return 0.0
    return float((excess.mean() / excess.std()) * np.sqrt(TRADING_DAYS_PER_YEAR))


def max_drawdown(prices: pd.Series) -> tuple[float, float]:
    """Returns (max_drawdown_pct, current_drawdown_pct). Values are negative."""
    rolling_peak = prices.cummax()
    drawdown = (prices - rolling_peak) / rolling_peak
    return float(drawdown.min()), float(drawdown.iloc[-1])


def annualized_return(prices: pd.Series) -> float:
    if len(prices) < 2:
        return 0.0
    total = (prices.iloc[-1] / prices.iloc[0]) - 1
    years = len(prices) / TRADING_DAYS_PER_YEAR
    if years == 0:
        return 0.0
    return float((1 + total) ** (1 / years) - 1)


def compute_metrics(
    symbol: str,
    prices: pd.Series,
    benchmark_prices: pd.Series | None = None,
) -> RiskMetrics:
    b = beta(prices, benchmark_prices) if benchmark_prices is not None else None
    max_dd, cur_dd = max_drawdown(prices)
    return RiskMetrics(
        symbol=symbol,
        annualized_volatility=annualized_volatility(prices),
        beta=b,
        sharpe_ratio=sharpe_ratio(prices),
        max_drawdown=max_dd,
        current_drawdown=cur_dd,
        annualized_return=annualized_return(prices),
    )


def value_at_risk(prices: pd.Series, confidence: float = 0.95, horizon_days: int = 1) -> float:
    """
    Historical VaR: the loss not exceeded with `confidence` probability over `horizon_days`.
    Returns a positive number representing the loss percentage.
    """
    returns = _daily_returns(prices)
    if len(returns) < 30:
        return float("nan")
    scaled = returns * np.sqrt(horizon_days)
    return float(-np.percentile(scaled, (1 - confidence) * 100))


def conditional_var(prices: pd.Series, confidence: float = 0.95, horizon_days: int = 1) -> float:
    """Expected Shortfall (CVaR): average loss in the worst (1-confidence)% of days."""
    returns = _daily_returns(prices)
    if len(returns) < 30:
        return float("nan")
    scaled = returns * np.sqrt(horizon_days)
    cutoff = np.percentile(scaled, (1 - confidence) * 100)
    tail = scaled[scaled <= cutoff]
    return float(-tail.mean()) if len(tail) > 0 else float("nan")


def correlation_matrix(price_map: dict[str, pd.Series]) -> pd.DataFrame:
    """Returns a correlation matrix of daily returns for the given symbols."""
    returns = {}
    for symbol, prices in price_map.items():
        r = _daily_returns(prices)
        if len(r) >= 20:
            returns[symbol] = r
    if not returns:
        return pd.DataFrame()
    df = pd.DataFrame(returns)
    return df.corr().round(3)


def portfolio_weighted_metrics(
    holdings: list[dict],  # [{"symbol": str, "market_value": float, "metrics": RiskMetrics}]
    total_value: float,
) -> dict:
    """Compute value-weighted portfolio-level risk summary."""
    if total_value == 0:
        return {}

    weighted_beta = 0.0
    weighted_vol = 0.0
    weighted_sharpe = 0.0
    beta_weight_total = 0.0

    for h in holdings:
        w = h["market_value"] / total_value
        m: RiskMetrics = h["metrics"]
        weighted_vol += w * m.annualized_volatility
        weighted_sharpe += w * m.sharpe_ratio
        if m.beta is not None:
            weighted_beta += w * m.beta
            beta_weight_total += w

    return {
        "total_value": total_value,
        "weighted_volatility": round(weighted_vol * 100, 2),
        "weighted_beta": round(weighted_beta / beta_weight_total, 3) if beta_weight_total > 0 else None,
        "weighted_sharpe": round(weighted_sharpe, 3),
        "holdings_analyzed": len(holdings),
    }
