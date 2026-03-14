"""Parameter estimation helpers for Monte Carlo simulation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252


@dataclass(frozen=True)
class EstimatedParameters:
    """Container for estimated return and volatility inputs."""

    mean_daily_log_return: float
    daily_log_return_std: float
    annualized_drift: float
    annualized_volatility: float


def compute_log_returns(prices: pd.Series) -> pd.Series:
    """Compute daily log returns ln(P_t / P_{t-1}) from a price series."""
    if len(prices) < 2:
        raise ValueError("at least two price points are required to compute returns")

    log_returns = np.log(prices / prices.shift(1)).dropna()
    if log_returns.empty:
        raise ValueError("log return series is empty after cleaning")

    return log_returns


def estimate_gbm_parameters(log_returns: pd.Series) -> EstimatedParameters:
    """Estimate annualized drift and volatility using historical log returns."""
    if len(log_returns) < 2:
        raise ValueError("at least two log returns are required to estimate parameters")

    mean_daily = float(log_returns.mean())
    daily_std = float(log_returns.std(ddof=1))

    # Educational formulas:
    # annualized drift (mu) = mean_daily_log_return * 252
    # annualized volatility (sigma) = std_daily_log_return * sqrt(252)
    annualized_drift = mean_daily * TRADING_DAYS_PER_YEAR
    annualized_volatility = daily_std * np.sqrt(TRADING_DAYS_PER_YEAR)

    return EstimatedParameters(
        mean_daily_log_return=mean_daily,
        daily_log_return_std=daily_std,
        annualized_drift=annualized_drift,
        annualized_volatility=annualized_volatility,
    )
