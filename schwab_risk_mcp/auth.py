"""
Schwab OAuth2 client setup using schwab-py.
Run this file once directly to complete the browser-based login flow:
    python -m schwab_risk_mcp.auth
"""

import os
import schwab
from dotenv import load_dotenv

load_dotenv()

_client: schwab.client.Client | None = None


def get_client() -> schwab.client.Client:
    global _client
    if _client is not None:
        return _client

    client_id = os.environ["SCHWAB_CLIENT_ID"]
    client_secret = os.environ["SCHWAB_CLIENT_SECRET"]
    redirect_uri = os.environ["SCHWAB_REDIRECT_URI"]
    token_path = os.environ["SCHWAB_TOKEN_PATH"]

    if not os.path.exists(token_path):
        raise RuntimeError(
            f"No token file found at {token_path}. "
            "Run `python -m schwab_risk_mcp.auth` to complete the initial login."
        )

    _client = schwab.auth.client_from_token_file(
        token_path=token_path,
        api_key=client_id,
        app_secret=client_secret,
    )
    return _client


if __name__ == "__main__":
    # Interactive first-time login — opens a browser window
    client_id = os.environ["SCHWAB_CLIENT_ID"]
    client_secret = os.environ["SCHWAB_CLIENT_SECRET"]
    redirect_uri = os.environ["SCHWAB_REDIRECT_URI"]
    token_path = os.environ["SCHWAB_TOKEN_PATH"]

    schwab.auth.client_from_login_flow(
        api_key=client_id,
        app_secret=client_secret,
        callback_url=redirect_uri,
        token_path=token_path,
    )
    print(f"Tokens saved to {token_path}. You can now start the MCP server.")
