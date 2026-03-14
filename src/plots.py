"""Plot generation for simulated paths and terminal prices."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import matplotlib

_mpl_config_dir = Path(tempfile.gettempdir()) / "monte-carlo-sim-mplconfig"
_mpl_config_dir.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_mpl_config_dir))

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


def save_simulated_paths_plot(
    paths: np.ndarray,
    ticker: str,
    horizon_days: int,
    output_path: Path,
    max_paths: int = 50,
    show: bool = False,
) -> None:
    """Save a line chart of a sample of simulated price paths."""
    sample_count = min(max_paths, paths.shape[1])
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.plot(paths[:, :sample_count], linewidth=1.0, alpha=0.85)
    ax.set_title(
        f"{ticker} Monte Carlo Simulated Paths ({horizon_days} trading days, {sample_count} shown)"
    )
    ax.set_xlabel("Trading Days")
    ax.set_ylabel("Simulated Price")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)

    if show:
        plt.show()

    plt.close(fig)


def save_final_price_histogram(
    final_prices: np.ndarray,
    ticker: str,
    horizon_days: int,
    output_path: Path,
    show: bool = False,
) -> None:
    """Save a histogram of final simulated prices."""
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.hist(final_prices, bins=40, color="#1f77b4", edgecolor="white", alpha=0.9)
    ax.set_title(f"{ticker} Final Simulated Prices After {horizon_days} Trading Days")
    ax.set_xlabel("Final Simulated Price")
    ax.set_ylabel("Frequency")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)

    if show:
        plt.show()

    plt.close(fig)
