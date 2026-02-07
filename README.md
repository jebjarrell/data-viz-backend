# Portfolio BackTester

A backtesting engine for endowment-style portfolio strategies with rules-based rebalancing.

## Features

- **Core/Satellite Portfolio Model**: Configurable allocations between core holdings (index ETFs, liquid alts) and satellite positions (sector rotation, commodities, T-bills)
- **Rules-Based Rebalancing**: Define triggers based on valuation metrics (Forward P/E), momentum signals, and custom thresholds
- **Configurable Rebalance Periods**: Monthly, quarterly, semi-annual, or annual
- **Comprehensive Analytics**: CAGR, max drawdown, Sharpe ratio, Sortino ratio, alpha, beta, tracking error
- **Benchmark Comparison**: Compare strategy performance against a passive 60/40 or any custom benchmark
- **Export & Save**: Save backtest results and export analytics as CSV or JSON

## Quick Start

```bash
# Install dependencies
pip install -e ".[dev]"

# Run the API server
uvicorn app.main:app --reload --port 8000

# Run tests
pytest
```

## API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API docs (Swagger UI).

## Project Structure

```
app/
├── main.py              # FastAPI application entry point
├── models/              # Pydantic schemas and data models
├── engine/              # Backtesting engine core
│   ├── backtest.py      # Main backtest runner
│   ├── rebalancer.py    # Rebalancing logic
│   └── rules.py         # Rules engine for conditional triggers
├── analytics/           # Performance analytics
├── data/                # Market data fetching and caching
├── db/                  # Database persistence
└── api/                 # API route handlers
tests/                   # Test suite
```
