"""Historical market data download helpers."""

from __future__ import annotations

import pandas as pd
import yfinance as yf


def _extract_adjusted_close(history: pd.DataFrame) -> pd.Series:
    """Return the adjusted close series from a yfinance download result."""
    if history.empty:
        raise ValueError("no price data was returned")

    if isinstance(history.columns, pd.MultiIndex):
        level_zero = history.columns.get_level_values(0)
        if "Adj Close" in level_zero:
            prices = history["Adj Close"].squeeze()
        elif "Close" in level_zero:
            prices = history["Close"].squeeze()
        else:
            raise ValueError("downloaded data did not include an adjusted close column")
    else:
        if "Adj Close" in history.columns:
            prices = history["Adj Close"]
        elif "Close" in history.columns:
            prices = history["Close"]
        else:
            raise ValueError("downloaded data did not include an adjusted close column")

    if isinstance(prices, pd.DataFrame):
        prices = prices.iloc[:, 0]

    return pd.Series(prices, copy=False)


def download_adjusted_close(
    ticker: str,
    lookback: str = "2y",
    min_points: int = 30,
) -> pd.Series:
    """Download and clean a daily adjusted close series for one ticker."""
    normalized_ticker = ticker.strip().upper()
    if not normalized_ticker:
        raise ValueError("ticker cannot be empty")

    history = yf.download(
        tickers=normalized_ticker,
        period=lookback,
        interval="1d",
        progress=False,
        auto_adjust=False,
    )

    prices = _extract_adjusted_close(history).dropna().astype(float)
    prices.index = pd.to_datetime(prices.index).tz_localize(None)
    prices = prices.sort_index()
    prices.name = normalized_ticker

    if len(prices) < min_points:
        raise ValueError(
            f"not enough historical data for {normalized_ticker}; "
            f"received {len(prices)} rows, need at least {min_points}"
        )

    return prices
