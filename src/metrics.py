"""Summary statistics for the Monte Carlo results."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SimulationMetrics:
    """Distribution metrics computed from final simulated prices."""

    mean_final_price: float
    median_final_price: float
    std_final_price: float
    probability_of_loss: float
    lower_percentile_price: float
    upper_percentile_price: float
    var_cutoff_price: float
    value_at_risk: float
    expected_percent_return: float


def summarize_final_prices(
    final_prices: np.ndarray,
    start_price: float,
    confidence_level: float = 0.95,
) -> SimulationMetrics:
    """Compute summary statistics for the terminal price distribution."""
    if final_prices.ndim != 1:
        raise ValueError("final_prices must be a one-dimensional array")
    if len(final_prices) == 0:
        raise ValueError("final_prices cannot be empty")
    if not 0.0 < confidence_level < 1.0:
        raise ValueError("confidence_level must be between 0 and 1")

    lower_tail = (1.0 - confidence_level) * 100.0
    upper_tail = confidence_level * 100.0
    lower_percentile_price = float(np.percentile(final_prices, lower_tail))
    upper_percentile_price = float(np.percentile(final_prices, upper_tail))
    mean_final_price = float(np.mean(final_prices))
    median_final_price = float(np.median(final_prices))
    std_final_price = float(np.std(final_prices, ddof=1))
    probability_of_loss = float(np.mean(final_prices < start_price))

    # Simple VaR-style interpretation:
    # cutoff price = lower tail price at the selected confidence level
    # VaR amount = max(start_price - cutoff_price, 0)
    var_cutoff_price = lower_percentile_price
    value_at_risk = max(start_price - var_cutoff_price, 0.0)
    expected_percent_return = (mean_final_price / start_price) - 1.0

    return SimulationMetrics(
        mean_final_price=mean_final_price,
        median_final_price=median_final_price,
        std_final_price=std_final_price,
        probability_of_loss=probability_of_loss,
        lower_percentile_price=lower_percentile_price,
        upper_percentile_price=upper_percentile_price,
        var_cutoff_price=var_cutoff_price,
        value_at_risk=value_at_risk,
        expected_percent_return=expected_percent_return,
    )
