"""Shared helpers for input validation and filesystem setup."""

from __future__ import annotations

from pathlib import Path


def positive_int(value: str) -> int:
    """Parse a strictly positive integer for CLI arguments."""
    parsed = int(value)
    if parsed <= 0:
        raise ValueError("value must be a positive integer")
    return parsed


def probability(value: str) -> float:
    """Parse a probability value in the open interval (0, 1)."""
    parsed = float(value)
    if not 0.0 < parsed < 1.0:
        raise ValueError("value must be between 0 and 1")
    return parsed


def ensure_output_dir(path: str | Path) -> Path:
    """Create the output directory if it does not already exist."""
    output_dir = Path(path)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def format_currency(value: float) -> str:
    """Format numeric values as USD for readable CLI output."""
    return f"${value:,.2f}"


def format_percent(value: float) -> str:
    """Format decimal values as percentages."""
    return f"{value:.2%}"
