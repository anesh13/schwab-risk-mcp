# Schwab + Fidelity Risk MCP

An MCP server that connects your Schwab brokerage and Fidelity retirement accounts to Claude, turning it into a personal portfolio risk analyst.

Ask Claude things like:
- *"What's my portfolio beta and where is my risk concentrated?"*
- *"Show me my worst drawdowns and VaR across all accounts"*
- *"Compare VOO vs QQQ vs VTI — which has the best risk-adjusted return?"*
- *"Which of my holdings are highly correlated — where am I getting no diversification benefit?"*

![schwab-risk-mcp demo](demo.gif)

## Features

| Tool | What it does |
|------|-------------|
| `get_portfolio_summary` | All accounts, balances, and positions (Schwab + Fidelity) |
| `get_position_risk` | Volatility, beta, Sharpe ratio, max drawdown, VaR, CVaR for any ticker |
| `get_portfolio_risk` | Value-weighted risk across all holdings in an account |
| `get_sector_concentration` | Sector breakdown — flags over-concentration |
| `get_correlation_matrix` | Daily return correlations — shows true diversification |
| `get_value_at_risk` | Portfolio-level VaR and Expected Shortfall at 95% and 99% |
| `compare_symbols_risk` | Side-by-side risk comparison of any set of tickers |

---

## Quickstart (mock mode — no API keys needed)

```bash
git clone https://github.com/anesh13/schwab-risk-mcp
cd schwab-risk-mcp

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # MOCK_MODE=true is the default
```

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "schwab-risk": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["-m", "schwab_risk_mcp.server"],
      "cwd": "/absolute/path/to/schwab-risk-mcp",
      "env": {
        "MOCK_MODE": "true"
      }
    }
  }
}
```

Restart Claude Desktop. The tools appear immediately and work with realistic sample data.

---

## Connecting live accounts

### Schwab

1. Register at [developer.schwab.com](https://developer.schwab.com)
2. Create an app — set Redirect URI to `https://127.0.0.1`
3. Copy your App Key and App Secret into `.env`
4. Run the one-time browser login:
   ```bash
   source .venv/bin/activate
   python -m schwab_risk_mcp.auth
   ```
5. Set `MOCK_MODE=false` in `.env` and restart Claude Desktop

### Fidelity (via Plaid)

1. Sign up at [dashboard.plaid.com](https://dashboard.plaid.com) (free sandbox)
2. Link your Fidelity account through Plaid's Link flow
3. Add your Plaid credentials to `.env`

> Fidelity does not offer a public retail API. Plaid is the standard aggregator used by apps like Mint, Copilot, and YNAB for read-only account access.

---

## Risk metrics explained

| Metric | What it means |
|--------|--------------|
| **Annualized volatility** | Std dev of daily returns × √252. Higher = more price swings |
| **Beta** | Sensitivity to S&P 500. Beta 1.5 = moves 50% more than the market |
| **Sharpe ratio** | Return per unit of risk (vs risk-free rate). Higher is better |
| **Max drawdown** | Largest peak-to-trough decline in the lookback period |
| **VaR 95%** | On 95% of days, loss should not exceed this % of position value |
| **CVaR / Expected Shortfall** | Average loss on the worst 5% of days — more tail-sensitive than VaR |
| **Correlation** | How much two assets move together. Near 1.0 = no diversification benefit |

---

## Architecture

```
Claude Desktop
     │  MCP protocol (stdio)
     ▼
server.py          ← tool definitions and routing
     │
     ├── market_data.py    ← abstraction over Schwab API / yfinance (mock)
     ├── schwab_data.py    ← live Schwab API calls
     ├── risk_metrics.py   ← beta, Sharpe, VaR, CVaR, drawdown, correlation
     └── mock_data.py      ← sample portfolio for demo/dev
```

`MOCK_MODE=true` routes all data through `yfinance` with a hardcoded sample portfolio.  
`MOCK_MODE=false` routes through the real Schwab API (Fidelity via Plaid coming soon).

---

## Contributing

PRs welcome. The most useful next additions:
- Plaid integration for live Fidelity data
- Monte Carlo simulation for retirement projections
- Rebalancing suggestions based on target allocation
- Tax-loss harvesting scanner
