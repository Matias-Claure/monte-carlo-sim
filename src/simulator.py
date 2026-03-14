"""Geometric Brownian motion Monte Carlo engine."""

from __future__ import annotations

import numpy as np

from .estimators import TRADING_DAYS_PER_YEAR


def simulate_price_paths(
    start_price: float,
    mu: float,
    sigma: float,
    horizon_days: int,
    num_simulations: int,
    seed: int | None = None,
) -> np.ndarray:
    """Simulate future prices using geometric Brownian motion.

    Uses the discrete-time GBM formula:
    S_{t+1} = S_t * exp((mu - 0.5 * sigma^2) * dt + sigma * sqrt(dt) * Z)
    """
    if start_price <= 0:
        raise ValueError("starting price must be positive")
    if horizon_days <= 0:
        raise ValueError("horizon_days must be positive")
    if num_simulations <= 0:
        raise ValueError("num_simulations must be positive")
    if sigma < 0:
        raise ValueError("sigma cannot be negative")

    dt = 1.0 / TRADING_DAYS_PER_YEAR
    generator = np.random.default_rng(seed)
    shocks = generator.standard_normal(size=(horizon_days, num_simulations))
    increments = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * shocks

    log_paths = np.vstack(
        [np.zeros((1, num_simulations), dtype=float), np.cumsum(increments, axis=0)]
    )

    return start_price * np.exp(log_paths)
