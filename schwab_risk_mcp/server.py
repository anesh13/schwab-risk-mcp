"""
Schwab + Fidelity Risk MCP Server

Set MOCK_MODE=true in .env to run with sample data (no API keys required).
Remove it and add real credentials to connect live accounts.
"""

import os
import json
import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
from dotenv import load_dotenv

from schwab_risk_mcp import market_data, risk_metrics
from schwab_risk_mcp.mock_data import SECTOR_MAP

load_dotenv()

app = Server("schwab-risk")

MOCK_MODE = os.environ.get("MOCK_MODE", "false").lower() == "true"


def _get_client():
    if MOCK_MODE:
        return None
    from schwab_risk_mcp.auth import get_client
    return get_client()


def _fmt_pct(v: float) -> str:
    return f"{v * 100:.1f}%"


def _fmt_dollar(v: float) -> str:
    return f"${v:,.2f}"


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_portfolio_summary",
            description=(
                "Returns all linked brokerage and retirement accounts with balances and positions. "
                "Call this first to understand what the user holds across Schwab and Fidelity."
            ),
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="get_position_risk",
            description=(
                "Calculates full risk metrics for a single ticker: annualized return, volatility, "
                "beta vs S&P 500, Sharpe ratio, max drawdown, current drawdown, "
                "Value at Risk (95%), and Conditional VaR (Expected Shortfall)."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {"type": "string", "description": "Ticker symbol (e.g. AAPL, VOO)"},
                    "lookback_days": {"type": "integer", "description": "Days of history. Default 365.", "default": 365},
                    "var_confidence": {"type": "number", "description": "VaR confidence level (0-1). Default 0.95.", "default": 0.95},
                },
                "required": ["symbol"],
            },
        ),
        types.Tool(
            name="get_portfolio_risk",
            description=(
                "Computes value-weighted portfolio risk across all equity positions in an account: "
                "weighted volatility, portfolio beta, weighted Sharpe, and per-position breakdown."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "account_number": {"type": "string", "description": "Account number. Leave empty to use first account."},
                    "lookback_days": {"type": "integer", "description": "Days of history. Default 365.", "default": 365},
                },
                "required": [],
            },
        ),
        types.Tool(
            name="get_sector_concentration",
            description=(
                "Shows how portfolio value is distributed across sectors. "
                "Identifies over-concentration risks (e.g. too much tech exposure)."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "account_number": {"type": "string", "description": "Account number. Leave empty to use all accounts."},
                },
                "required": [],
            },
        ),
        types.Tool(
            name="get_correlation_matrix",
            description=(
                "Returns a correlation matrix of daily returns for portfolio holdings or a custom list of symbols. "
                "Values near 1.0 mean assets move together (low diversification benefit). "
                "Values near 0 or negative mean better diversification."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "symbols": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Symbols to correlate. Leave empty to use all portfolio holdings.",
                    },
                    "lookback_days": {"type": "integer", "description": "Days of history. Default 365.", "default": 365},
                },
                "required": [],
            },
        ),
        types.Tool(
            name="get_value_at_risk",
            description=(
                "Calculates portfolio-level Value at Risk (VaR) and Expected Shortfall (CVaR) "
                "at 95% and 99% confidence. Answers: 'What is the worst expected loss on a bad day?'"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "account_number": {"type": "string", "description": "Account number. Leave empty for first account."},
                    "horizon_days": {"type": "integer", "description": "Risk horizon in days. Default 1.", "default": 1},
                    "lookback_days": {"type": "integer", "description": "Days of history. Default 365.", "default": 365},
                },
                "required": [],
            },
        ),
        types.Tool(
            name="compare_symbols_risk",
            description=(
                "Side-by-side risk comparison for a list of tickers. "
                "Useful for evaluating fund alternatives or stocks before buying."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "symbols": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Ticker symbols to compare",
                    },
                    "lookback_days": {"type": "integer", "description": "Days of history. Default 365.", "default": 365},
                },
                "required": ["symbols"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    client = _get_client()

    # ── get_portfolio_summary ──────────────────────────────────────────────────
    if name == "get_portfolio_summary":
        accounts = market_data.get_accounts(client)
        result = []
        for acc in accounts:
            result.append({
                "account_number": acc["account_number"],
                "account_type": acc["account_type"],
                "source": acc.get("source", "schwab"),
                "net_liquidation": _fmt_dollar(acc["net_liquidation"]),
                "cash_balance": _fmt_dollar(acc["cash_balance"]),
                "positions": [
                    {
                        "symbol": p["symbol"],
                        "asset_type": p["asset_type"],
                        "quantity": p["quantity"],
                        "market_value": _fmt_dollar(p["market_value"]),
                        "average_price": _fmt_dollar(p["average_price"]),
                        "unrealized_pnl": _fmt_dollar(p["unrealized_pnl"]),
                    }
                    for p in acc["positions"]
                ],
            })
        mode_note = " [MOCK DATA — set MOCK_MODE=false and add credentials for live data]" if MOCK_MODE else ""
        return [types.TextContent(type="text", text=json.dumps(result, indent=2) + mode_note)]

    # ── get_position_risk ──────────────────────────────────────────────────────
    if name == "get_position_risk":
        symbol = arguments["symbol"].upper()
        days = arguments.get("lookback_days", 365)
        confidence = arguments.get("var_confidence", 0.95)

        prices = market_data.get_price_history(symbol, days, client)
        spy = market_data.get_price_history("SPY", days, client)

        if prices.empty:
            return [types.TextContent(type="text", text=f"No price data found for {symbol}.")]

        m = risk_metrics.compute_metrics(symbol, prices, spy if not spy.empty else None)
        var_95 = risk_metrics.value_at_risk(prices, confidence=0.95)
        var_99 = risk_metrics.value_at_risk(prices, confidence=0.99)
        cvar_95 = risk_metrics.conditional_var(prices, confidence=0.95)

        result = {
            "symbol": m.symbol,
            "lookback_days": days,
            "annualized_return": _fmt_pct(m.annualized_return),
            "annualized_volatility": _fmt_pct(m.annualized_volatility),
            "beta_vs_spy": round(m.beta, 3) if m.beta is not None else "N/A",
            "sharpe_ratio": round(m.sharpe_ratio, 3),
            "max_drawdown": _fmt_pct(m.max_drawdown),
            "current_drawdown_from_peak": _fmt_pct(m.current_drawdown),
            "value_at_risk_95": _fmt_pct(var_95),
            "value_at_risk_99": _fmt_pct(var_99),
            "expected_shortfall_cvar_95": _fmt_pct(cvar_95),
            "interpretation": {
                "var_95": f"On 95% of days, losses should not exceed {_fmt_pct(var_95)} of position value",
                "cvar_95": f"On the worst 5% of days, average loss is expected to be {_fmt_pct(cvar_95)}",
            },
        }
        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    # ── get_portfolio_risk ─────────────────────────────────────────────────────
    if name == "get_portfolio_risk":
        accounts = market_data.get_accounts(client)
        if not accounts:
            return [types.TextContent(type="text", text="No accounts found.")]

        account_number = arguments.get("account_number")
        account = next((a for a in accounts if a["account_number"] == account_number), accounts[0])
        days = arguments.get("lookback_days", 365)

        tradable_types = {"EQUITY", "ETF", "MUTUAL_FUND", ""}
        positions = [p for p in account["positions"] if p["asset_type"] in tradable_types]

        if not positions:
            return [types.TextContent(type="text", text="No tradable positions found in account.")]

        spy = market_data.get_price_history("SPY", days, client)
        holdings, failed = [], []

        for pos in positions:
            symbol = pos["symbol"]
            try:
                prices = market_data.get_price_history(symbol, days, client)
                if prices.empty:
                    failed.append(symbol)
                    continue
                m = risk_metrics.compute_metrics(symbol, prices, spy if not spy.empty else None)
                holdings.append({"symbol": symbol, "market_value": pos["market_value"], "metrics": m})
            except Exception:
                failed.append(symbol)

        total_value = sum(h["market_value"] for h in holdings)
        portfolio = risk_metrics.portfolio_weighted_metrics(holdings, total_value)

        per_position = [
            {
                "symbol": h["symbol"],
                "weight": _fmt_pct(h["market_value"] / total_value),
                "market_value": _fmt_dollar(h["market_value"]),
                "volatility": _fmt_pct(h["metrics"].annualized_volatility),
                "beta": round(h["metrics"].beta, 3) if h["metrics"].beta is not None else "N/A",
                "sharpe": round(h["metrics"].sharpe_ratio, 3),
                "max_drawdown": _fmt_pct(h["metrics"].max_drawdown),
                "annualized_return": _fmt_pct(h["metrics"].annualized_return),
            }
            for h in holdings
        ]

        result = {
            "account_number": account["account_number"],
            "portfolio_summary": portfolio,
            "positions": per_position,
        }
        if failed:
            result["symbols_skipped"] = failed
        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    # ── get_sector_concentration ───────────────────────────────────────────────
    if name == "get_sector_concentration":
        accounts = market_data.get_accounts(client)
        account_number = arguments.get("account_number")

        if account_number:
            accounts = [a for a in accounts if a["account_number"] == account_number]

        sector_values: dict[str, float] = {}
        total_value = 0.0
        unmapped = []

        for acc in accounts:
            for pos in acc["positions"]:
                mv = pos["market_value"]
                total_value += mv
                sector = SECTOR_MAP.get(pos["symbol"])
                if sector:
                    sector_values[sector] = sector_values.get(sector, 0.0) + mv
                else:
                    unmapped.append(pos["symbol"])
                    sector_values["Unknown"] = sector_values.get("Unknown", 0.0) + mv

        if total_value == 0:
            return [types.TextContent(type="text", text="No positions found.")]

        breakdown = sorted(
            [
                {"sector": s, "value": _fmt_dollar(v), "weight": _fmt_pct(v / total_value)}
                for s, v in sector_values.items()
            ],
            key=lambda x: -sector_values[x["sector"]],
        )

        result = {
            "total_portfolio_value": _fmt_dollar(total_value),
            "sector_breakdown": breakdown,
        }
        if unmapped:
            result["symbols_without_sector_mapping"] = list(set(unmapped))

        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    # ── get_correlation_matrix ─────────────────────────────────────────────────
    if name == "get_correlation_matrix":
        days = arguments.get("lookback_days", 365)
        symbols = [s.upper() for s in arguments.get("symbols", [])]

        if not symbols:
            accounts = market_data.get_accounts(client)
            seen = set()
            for acc in accounts:
                for pos in acc["positions"]:
                    if pos["asset_type"] in ("EQUITY", "ETF", "MUTUAL_FUND", ""):
                        seen.add(pos["symbol"])
            symbols = list(seen)

        price_map = {}
        for symbol in symbols:
            prices = market_data.get_price_history(symbol, days, client)
            if not prices.empty:
                price_map[symbol] = prices

        if len(price_map) < 2:
            return [types.TextContent(type="text", text="Need at least 2 symbols with data to compute correlation.")]

        corr = risk_metrics.correlation_matrix(price_map)

        result = {
            "symbols": list(corr.columns),
            "lookback_days": days,
            "correlation_matrix": corr.to_dict(),
            "note": "Values near 1.0 = highly correlated (low diversification). Near 0 or negative = better diversification.",
        }
        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    # ── get_value_at_risk ──────────────────────────────────────────────────────
    if name == "get_value_at_risk":
        accounts = market_data.get_accounts(client)
        account_number = arguments.get("account_number")
        account = next((a for a in accounts if a["account_number"] == account_number), accounts[0])
        days = arguments.get("lookback_days", 365)
        horizon = arguments.get("horizon_days", 1)

        tradable_types = {"EQUITY", "ETF", "MUTUAL_FUND", ""}
        positions = [p for p in account["positions"] if p["asset_type"] in tradable_types]
        total_value = sum(p["market_value"] for p in positions)

        per_position = []
        failed = []
        for pos in positions:
            symbol = pos["symbol"]
            try:
                prices = market_data.get_price_history(symbol, days, client)
                if prices.empty:
                    failed.append(symbol)
                    continue
                weight = pos["market_value"] / total_value if total_value > 0 else 0
                var_95 = risk_metrics.value_at_risk(prices, 0.95, horizon)
                var_99 = risk_metrics.value_at_risk(prices, 0.99, horizon)
                cvar_95 = risk_metrics.conditional_var(prices, 0.95, horizon)
                per_position.append({
                    "symbol": symbol,
                    "market_value": _fmt_dollar(pos["market_value"]),
                    "weight": _fmt_pct(weight),
                    "var_95_pct": _fmt_pct(var_95),
                    "var_95_dollar": _fmt_dollar(pos["market_value"] * var_95),
                    "var_99_pct": _fmt_pct(var_99),
                    "cvar_95_pct": _fmt_pct(cvar_95),
                })
            except Exception:
                failed.append(symbol)

        # Portfolio-level VaR (approximation: sum of weighted VaRs — conservative, ignores correlation)
        portfolio_var_95 = sum(
            float(p["var_95_pct"].rstrip("%")) / 100 * (total_value * float(p["weight"].rstrip("%")) / 100)
            for p in per_position
            if p.get("var_95_pct") != "nan%"
        )

        result = {
            "account_number": account["account_number"],
            "total_portfolio_value": _fmt_dollar(total_value),
            "horizon_days": horizon,
            "portfolio_var_95_dollar_conservative": _fmt_dollar(portfolio_var_95),
            "note": "Portfolio VaR shown is a conservative sum-of-parts estimate. Use get_correlation_matrix to understand diversification offsets.",
            "positions": per_position,
        }
        if failed:
            result["symbols_skipped"] = failed
        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    # ── compare_symbols_risk ───────────────────────────────────────────────────
    if name == "compare_symbols_risk":
        symbols = [s.upper() for s in arguments["symbols"]]
        days = arguments.get("lookback_days", 365)
        spy = market_data.get_price_history("SPY", days, client)

        comparison = []
        for symbol in symbols:
            prices = market_data.get_price_history(symbol, days, client)
            if prices.empty:
                comparison.append({"symbol": symbol, "error": "no data"})
                continue
            m = risk_metrics.compute_metrics(symbol, prices, spy if not spy.empty else None)
            comparison.append({
                "symbol": m.symbol,
                "annualized_return": _fmt_pct(m.annualized_return),
                "annualized_volatility": _fmt_pct(m.annualized_volatility),
                "beta_vs_spy": round(m.beta, 3) if m.beta is not None else "N/A",
                "sharpe_ratio": round(m.sharpe_ratio, 3),
                "max_drawdown": _fmt_pct(m.max_drawdown),
                "var_95": _fmt_pct(risk_metrics.value_at_risk(prices, 0.95)),
            })

        return [types.TextContent(type="text", text=json.dumps(comparison, indent=2))]

    return [types.TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
