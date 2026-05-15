# Contributing

Contributions are welcome. Here's what would add the most value:

## High-priority additions

- **Plaid integration** — live Fidelity / 401k data via Plaid API
- **Monte Carlo simulation** — retirement projections with configurable withdrawal rates
- **Rebalancing engine** — given a target allocation, suggest trades to rebalance
- **Tax-loss harvesting scanner** — flag positions with unrealized losses and suggest pairs
- **Options exposure** — Greeks and notional exposure for options positions

## Getting started

```bash
git clone https://github.com/anesh13/schwab-risk-mcp
cd schwab-risk-mcp
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # MOCK_MODE=true works out of the box
python -m schwab_risk_mcp.server
```

## How to add a new tool

1. Add your calculation logic to `schwab_risk_mcp/risk_metrics.py`
2. Register the tool in `list_tools()` in `server.py`
3. Handle the tool call in `call_tool()` in `server.py`
4. Add mock data support in `mock_data.py` if needed
5. Open a PR with a short description of the use case

## Code style

- Python 3.11+
- No external formatters required — just keep it readable
- Prefer explicit over clever

## Issues

Open an issue before starting large changes so we can align on approach.
