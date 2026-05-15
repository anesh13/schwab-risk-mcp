"""
Realistic sample portfolio for mock mode.
Mirrors what a typical retail investor with a Schwab brokerage + Fidelity 401k might hold.
"""

MOCK_ACCOUNTS = [
    {
        "account_number": "****1234",
        "account_type": "INDIVIDUAL",
        "net_liquidation": 127_450.00,
        "cash_balance": 3_200.00,
        "source": "schwab",
        "positions": [
            {"symbol": "AAPL",  "asset_type": "EQUITY", "quantity": 40,  "average_price": 158.20, "market_value": 7_320.00,  "unrealized_pnl": 984.00},
            {"symbol": "MSFT",  "asset_type": "EQUITY", "quantity": 25,  "average_price": 310.00, "market_value": 10_625.00, "unrealized_pnl": 875.00},
            {"symbol": "VOO",   "asset_type": "ETF",    "quantity": 80,  "average_price": 390.00, "market_value": 38_400.00, "unrealized_pnl": 7_200.00},
            {"symbol": "QQQ",   "asset_type": "ETF",    "quantity": 30,  "average_price": 340.00, "market_value": 12_300.00, "unrealized_pnl": 2_100.00},
            {"symbol": "VTI",   "asset_type": "ETF",    "quantity": 50,  "average_price": 205.00, "market_value": 11_500.00, "unrealized_pnl": 1_750.00},
            {"symbol": "NVDA",  "asset_type": "EQUITY", "quantity": 15,  "average_price": 420.00, "market_value": 13_200.00, "unrealized_pnl": 6_900.00},
            {"symbol": "AMZN",  "asset_type": "EQUITY", "quantity": 20,  "average_price": 175.00, "market_value": 7_600.00,  "unrealized_pnl": 1_100.00},
            {"symbol": "BND",   "asset_type": "ETF",    "quantity": 120, "average_price": 74.00,  "market_value": 9_120.00,  "unrealized_pnl": -240.00},
            {"symbol": "GLD",   "asset_type": "ETF",    "quantity": 25,  "average_price": 175.00, "market_value": 4_850.00,  "unrealized_pnl": 475.00},
            {"symbol": "VNQ",   "asset_type": "ETF",    "quantity": 40,  "average_price": 82.00,  "market_value": 3_480.00,  "unrealized_pnl": -400.00},
            {"symbol": "TSLA",  "asset_type": "EQUITY", "quantity": 10,  "average_price": 210.00, "market_value": 2_450.00,  "unrealized_pnl": -650.00},
        ],
    },
    {
        "account_number": "****5678",
        "account_type": "ROTH_IRA",
        "net_liquidation": 54_800.00,
        "cash_balance": 500.00,
        "source": "fidelity",
        "positions": [
            {"symbol": "FXAIX", "asset_type": "MUTUAL_FUND", "quantity": 120, "average_price": 170.00, "market_value": 24_600.00, "unrealized_pnl": 4_200.00},
            {"symbol": "FSKAX", "asset_type": "MUTUAL_FUND", "quantity": 200, "average_price": 98.00,  "market_value": 21_800.00, "unrealized_pnl": 2_200.00},
            {"symbol": "FTBFX", "asset_type": "MUTUAL_FUND", "quantity": 250, "average_price": 31.00,  "market_value": 7_900.00,  "unrealized_pnl": -350.00},
        ],
    },
]

# Sector mapping for concentration analysis
SECTOR_MAP = {
    "AAPL":  "Technology",
    "MSFT":  "Technology",
    "NVDA":  "Technology",
    "AMZN":  "Consumer Discretionary",
    "TSLA":  "Consumer Discretionary",
    "VOO":   "Broad Market ETF",
    "QQQ":   "Tech-Heavy ETF",
    "VTI":   "Broad Market ETF",
    "BND":   "Fixed Income",
    "GLD":   "Commodities",
    "VNQ":   "Real Estate",
    "FXAIX": "Broad Market (Mutual Fund)",
    "FSKAX": "Broad Market (Mutual Fund)",
    "FTBFX": "Fixed Income (Mutual Fund)",
}
