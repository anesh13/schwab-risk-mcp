# schwab-risk-mcp

[![GitHub stars](https://img.shields.io/github/stars/anesh13/schwab-risk-mcp?style=flat-square)](https://github.com/anesh13/schwab-risk-mcp/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/anesh13/schwab-risk-mcp?style=flat-square)](https://github.com/anesh13/schwab-risk-mcp/network)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue?style=flat-square)](https://python.org)
[![MCP](https://img.shields.io/badge/MCP-compatible-blueviolet?style=flat-square)](https://modelcontextprotocol.io)

**Connect your Schwab brokerage and Fidelity retirement accounts to Claude. Ask plain English questions about your portfolio — get institutional-grade risk analysis back.**

> Works today in mock mode with no API keys. Plug in real credentials when you have them.

![demo](demo.gif)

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

## Quickstart — no API keys needed

```bash
git clone https://github.com/anesh13/schwab-risk-mcp
cd schwab-risk-mcp
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "schwab-risk": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["-m", "schwab_risk_mcp.server"],
      "cwd": "/absolute/path/to/schwab-risk-mcp",
      "env": { "MOCK_MODE": "true" }
    }
  }
}
```

Restart Claude Desktop. Ask: *"What's my portfolio beta and where am I most exposed?"*

## Example prompts

- *"Show me my worst drawdowns and flag anything down more than 15% from peak"*
- *"Compare VOO, QQQ, and VTI — which has the best risk-adjusted return?"*
- *"Which of my holdings are highly correlated? Where am I getting no diversification benefit?"*
- *"What's my 1-day VaR at 95% confidence across the whole portfolio?"*
- *"I'm overweight tech — what's the actual dollar risk exposure?"*

## Connecting live accounts

### Schwab

1. Register at [developer.schwab.com](https://developer.schwab.com)
2. Create an app — set Redirect URI to `https://127.0.0.1`
3. Copy your App Key and App Secret into `.env`
4. Run the one-time browser login:
   ```bash
   python -m schwab_risk_mcp.auth
   ```
5. Set `MOCK_MODE=false` in `.env` and restart Claude Desktop

### Fidelity (via Plaid)

1. Sign up at [dashboard.plaid.com](https://dashboard.plaid.com) (free sandbox)
2. Link your Fidelity account through Plaid's Link flow
3. Add your Plaid credentials to `.env`

> Fidelity has no public retail API. Plaid is the standard aggregator used by Mint, Copilot, and YNAB for read-only access.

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

## Risk metrics

| Metric | Meaning |
|--------|---------|
| **Beta** | Sensitivity to S&P 500. 1.5 = moves 50% more than the market |
| **Sharpe ratio** | Return per unit of risk above the risk-free rate |
| **Max drawdown** | Largest peak-to-trough decline in the lookback period |
| **VaR 95%** | Loss not exceeded on 95% of days |
| **CVaR / Expected Shortfall** | Average loss on the worst 5% of days |
| **Correlation** | Near 1.0 = no diversification benefit |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). High-priority: Plaid integration, Monte Carlo projections, rebalancing engine.

---

If this is useful, a ⭐ helps others find it.

> Not affiliated with Charles Schwab or Fidelity. Not financial advice.
