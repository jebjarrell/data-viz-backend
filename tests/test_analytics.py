"""Tests for the analytics module."""

from datetime import date

from app.analytics.metrics import compute_metrics
from app.engine.backtest import run_benchmark_simulation, run_simulation
from app.models.portfolio import Holding, PortfolioSpec, SleeveType
from app.models.rules import RebalanceConfig, RebalanceFrequency


def test_compute_metrics(sample_prices, start_date, end_date):
    """Compute metrics should return plausible values."""
    portfolio = PortfolioSpec(
        core_weight=0.70,
        holdings=[
            Holding(ticker="SPY", weight=0.60, sleeve=SleeveType.CORE),
            Holding(ticker="AGG", weight=0.40, sleeve=SleeveType.CORE),
            Holding(ticker="XLK", weight=0.50, sleeve=SleeveType.SATELLITE),
            Holding(ticker="SLV", weight=0.50, sleeve=SleeveType.SATELLITE),
        ],
    )
    config = RebalanceConfig(frequency=RebalanceFrequency.QUARTERLY)

    strat = run_simulation(
        prices=sample_prices,
        portfolio=portfolio,
        rebalance_config=config,
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )
    bench = run_benchmark_simulation(
        prices=sample_prices,
        weights={"SPY": 0.60, "AGG": 0.40},
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )

    metrics = compute_metrics(
        daily_returns=strat["daily_returns"],
        benchmark_daily_returns=bench["daily_returns"],
        annual_returns=strat["annual_returns"],
    )

    # Sanity checks
    assert -100 < metrics.cagr_pct < 100
    assert metrics.annualized_volatility_pct > 0
    assert metrics.max_drawdown_pct <= 0
    assert metrics.max_drawdown_duration_days >= 0
    assert -10 < metrics.sharpe_ratio < 10
    assert -10 < metrics.sortino_ratio < 10
    assert metrics.beta > 0  # portfolio with SPY should have positive beta
