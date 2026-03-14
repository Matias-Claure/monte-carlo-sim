"""Command-line entry point for the Monte Carlo market simulator."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.utils import ensure_output_dir, format_currency, format_percent, positive_int, probability


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Run a Monte Carlo stock price simulation using historical market data.",
    )
    parser.add_argument("--ticker", default="AAPL", help="Ticker symbol to simulate.")
    parser.add_argument(
        "--lookback",
        default="2y",
        help="Historical lookback period passed to yfinance, such as 1y, 2y, or 5y.",
    )
    parser.add_argument(
        "--days",
        type=positive_int,
        default=252,
        help="Forecast horizon in trading days.",
    )
    parser.add_argument(
        "--sims",
        type=positive_int,
        default=10000,
        help="Number of Monte Carlo paths to simulate.",
    )
    parser.add_argument(
        "--confidence",
        type=probability,
        default=0.95,
        help="Confidence level used for percentile bounds and VaR-style metric.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible simulations.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory where generated figures will be saved.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display plots interactively in addition to saving them.",
    )
    return parser


def _print_inputs(ticker: str, lookback: str, start_price: float, days: int, sims: int) -> None:
    """Print a quick summary of the simulation inputs."""
    print("Simulation inputs")
    print(f"  Ticker: {ticker}")
    print(f"  Lookback window: {lookback}")
    print(f"  Latest adjusted close: {format_currency(start_price)}")
    print(f"  Forecast horizon: {days} trading days")
    print(f"  Number of simulations: {sims}")
    print()


def _print_parameter_estimates(mu: float, sigma: float) -> None:
    """Print estimated annualized drift and volatility."""
    print("Estimated GBM parameters from historical log returns")
    print(f"  Annualized drift (mu): {format_percent(mu)}")
    print(f"  Annualized volatility (sigma): {format_percent(sigma)}")
    print()


def _print_metrics(metrics: object, confidence: float) -> None:
    """Print summary statistics from the final price distribution."""
    lower_pct = int(round((1.0 - confidence) * 100))
    upper_pct = int(round(confidence * 100))
    print("Final price distribution summary")
    print(f"  Mean final price: {format_currency(metrics.mean_final_price)}")
    print(f"  Median final price: {format_currency(metrics.median_final_price)}")
    print(f"  Standard deviation: {format_currency(metrics.std_final_price)}")
    print(f"  Expected percent return: {format_percent(metrics.expected_percent_return)}")
    print(f"  Probability of loss: {format_percent(metrics.probability_of_loss)}")
    print(f"  {lower_pct}th percentile price: {format_currency(metrics.lower_percentile_price)}")
    print(f"  {upper_pct}th percentile price: {format_currency(metrics.upper_percentile_price)}")
    print(f"  {int(round(confidence * 100))}% VaR-style cutoff price: {format_currency(metrics.var_cutoff_price)}")
    print(f"  {int(round(confidence * 100))}% Value at Risk: {format_currency(metrics.value_at_risk)}")
    print()


def run(args: argparse.Namespace) -> int:
    """Execute the full simulation workflow."""
    try:
        from src.data_loader import download_adjusted_close
        from src.estimators import compute_log_returns, estimate_gbm_parameters
        from src.metrics import summarize_final_prices
        from src.plots import (
            save_all_paths_equity_plot,
            save_final_price_histogram,
            save_simulated_paths_plot,
        )
        from src.simulator import simulate_price_paths
    except ModuleNotFoundError as error:
        missing_package = getattr(error, "name", "a required package")
        raise RuntimeError(
            f"missing dependency '{missing_package}'. Install requirements with "
            "'pip install -r requirements.txt' and try again."
        ) from error

    ticker = args.ticker.strip().upper()
    prices = download_adjusted_close(ticker=ticker, lookback=args.lookback)
    log_returns = compute_log_returns(prices)
    parameters = estimate_gbm_parameters(log_returns)

    start_price = float(prices.iloc[-1])
    _print_inputs(
        ticker=ticker,
        lookback=args.lookback,
        start_price=start_price,
        days=args.days,
        sims=args.sims,
    )
    _print_parameter_estimates(
        mu=parameters.annualized_drift,
        sigma=parameters.annualized_volatility,
    )

    paths = simulate_price_paths(
        start_price=start_price,
        mu=parameters.annualized_drift,
        sigma=parameters.annualized_volatility,
        horizon_days=args.days,
        num_simulations=args.sims,
        seed=args.seed,
    )
    final_prices = paths[-1, :]
    metrics = summarize_final_prices(
        final_prices=final_prices,
        start_price=start_price,
        confidence_level=args.confidence,
    )
    _print_metrics(metrics=metrics, confidence=args.confidence)

    output_dir = ensure_output_dir(args.output_dir)
    paths_path = output_dir / "simulated_paths.png"
    all_paths_path = output_dir / "all_simulated_paths.png"
    histogram_path = output_dir / "final_price_histogram.png"

    save_simulated_paths_plot(
        paths=paths,
        ticker=ticker,
        horizon_days=args.days,
        output_path=paths_path,
        show=args.show,
    )
    save_all_paths_equity_plot(
        paths=paths,
        ticker=ticker,
        horizon_days=args.days,
        output_path=all_paths_path,
        show=args.show,
    )
    save_final_price_histogram(
        final_prices=final_prices,
        ticker=ticker,
        horizon_days=args.days,
        output_path=histogram_path,
        show=args.show,
    )

    print("Saved plots")
    print(f"  Paths chart: {paths_path}")
    print(f"  All outcomes equity chart: {all_paths_path}")
    print(f"  Final price histogram: {histogram_path}")
    return 0


def main() -> int:
    """Parse arguments and run the simulator with basic error handling."""
    parser = build_parser()
    args = parser.parse_args()

    try:
        return run(args)
    except ValueError as error:
        parser.exit(status=1, message=f"Error: {error}\n")
    except RuntimeError as error:
        parser.exit(status=1, message=f"Error: {error}\n")
    except Exception as error:  # pragma: no cover - defensive CLI guardrail
        parser.exit(status=1, message=f"Unexpected error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
