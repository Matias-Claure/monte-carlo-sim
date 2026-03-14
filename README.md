# Monte Carlo Market Simulator

This project downloads real historical stock data, estimates return and volatility from that history, and then uses Monte Carlo simulation to generate many possible future price paths. Instead of pretending there is one "correct" forecast, it shows a distribution of outcomes so you can see uncertainty, downside risk, and a range of plausible prices.

## What the simulator does

Given a ticker such as `AAPL`, `MSFT`, `NVDA`, or `SPY`, the program:

1. Downloads historical adjusted close prices with `yfinance`.
2. Computes daily log returns from those prices.
3. Estimates annualized drift and annualized volatility from the historical returns.
4. Simulates future prices with geometric Brownian motion (GBM).
5. Prints summary risk metrics from the final simulated price distribution.
6. Saves charts to the `outputs/` directory:
   - `simulated_paths.png`
   - `all_simulated_paths.png`
   - `final_price_histogram.png`

## Project structure

```text
monte-carlo-sim/
├── README.md
├── requirements.txt
├── main.py
├── outputs/
└── src/
    ├── __init__.py
    ├── data_loader.py
    ├── estimators.py
    ├── main.py
    ├── metrics.py
    ├── plots.py
    ├── simulator.py
    └── utils.py
```

## Setup

Create and activate a virtual environment, then install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run from the project root with either entry point:

```bash
python3 main.py
```

or:

```bash
python3 -m src.main
```

### Example commands

Default run:

```bash
python3 main.py
```

Custom ticker, lookback, horizon, number of simulations, and seed:

```bash
python3 main.py --ticker NVDA --lookback 5y --days 126 --sims 20000 --seed 7
```

Custom confidence level and output directory:

```bash
python3 main.py --ticker SPY --lookback 2y --days 252 --sims 10000 --confidence 0.95 --output-dir outputs
```

Show plots interactively as well as save them:

```bash
python3 main.py --ticker MSFT --show
```

### CLI options

- `--ticker`: Stock or ETF ticker symbol. Default: `AAPL`
- `--lookback`: Historical period sent to `yfinance`, such as `1y`, `2y`, or `5y`. Default: `2y`
- `--days`: Forecast horizon in trading days. Default: `252`
- `--sims`: Number of Monte Carlo paths. Default: `10000`
- `--confidence`: Confidence level for percentile bounds and VaR-style metric. Default: `0.95`
- `--seed`: Random seed for reproducibility. Default: `42`
- `--output-dir`: Folder for saved charts. Default: `outputs`
- `--show`: Display charts interactively after saving them

## How drift and volatility are estimated

The simulator uses daily log returns:

```text
log_return_t = ln(P_t / P_(t-1))
```

From those historical log returns:

```text
annualized drift (mu) = mean_daily_log_return * 252
annualized volatility (sigma) = std_daily_log_return * sqrt(252)
```

The model then simulates prices with geometric Brownian motion:

```text
S_(t+1) = S_t * exp((mu - 0.5 * sigma^2) * dt + sigma * sqrt(dt) * Z)
```

where:

- `dt = 1 / 252`
- `Z` is a standard normal random shock

## Reported metrics

The CLI summary includes:

- Estimated annualized drift (`mu`)
- Estimated annualized volatility (`sigma`)
- Mean final price
- Median final price
- Standard deviation of final prices
- Expected percent return
- Probability that the final price is below the starting price
- Lower and upper percentile bounds based on the chosen confidence level
- A simple Value at Risk (VaR) style downside estimate

The VaR-style metric is reported as:

- `cutoff price`: the lower-tail percentile price
- `Value at Risk`: `starting_price - cutoff_price`, floored at zero

## What the charts mean

`simulated_paths.png`

- Shows a sample of the simulated paths over the forecast horizon.
- Helps you see the spread of possible trajectories, not just the ending prices.

`all_simulated_paths.png`

- Shows every simulated outcome on a single time-versus-equity graph.
- Lets you see the full envelope of possible paths on one chart.
- Includes a darker median path line to make the center of the distribution easier to read.

`final_price_histogram.png`

- Shows the distribution of simulated final prices.
- Helps you see central tendency, dispersion, and downside tail risk.

## Error handling

The program includes basic safeguards for:

- Empty or invalid ticker downloads
- Too little historical data to estimate returns
- Bad CLI inputs such as non-positive `--days` or `--sims`
- Invalid confidence levels outside `(0, 1)`

## Limitations

This simulator is intentionally simple and educational:

- Geometric Brownian motion is a simplified model of market behavior.
- Historical drift and volatility estimates do not guarantee future performance.
- The model assumes constant volatility and normally distributed shocks.
- It does not model jumps, changing regimes, earnings events, macro shocks, or transaction costs.
- Using `252` trading days per year is a practical convention, not a perfect calendar model.

## Next ideas

Possible extensions include:

- Compare multiple tickers side by side
- Export summary statistics to CSV or JSON
- Let the user choose simple returns vs. log returns
- Overlay confidence markers on the histogram
- Reuse the simulation engine for option pricing experiments
