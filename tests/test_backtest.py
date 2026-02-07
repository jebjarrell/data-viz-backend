"""Tests for the backtesting engine."""

from datetime import date

from app.engine.backtest import run_benchmark_simulation, run_simulation
from app.models.portfolio import (
    AssetClass,
    Holding,
    PortfolioSpec,
    SleeveType,
)
from app.models.rules import (
    RebalanceConfig,
    RebalanceFrequency,
    RebalanceRule,
    RuleAction,
    RuleActionType,
    RuleMetric,
    RuleOperator,
)


def _make_portfolio() -> PortfolioSpec:
    return PortfolioSpec(
        name="Test Endowment",
        core_weight=0.70,
        holdings=[
            Holding(ticker="SPY", weight=0.60, sleeve=SleeveType.CORE),
            Holding(ticker="AGG", weight=0.40, sleeve=SleeveType.CORE),
            Holding(ticker="XLK", weight=0.50, sleeve=SleeveType.SATELLITE),
            Holding(ticker="SLV", weight=0.50, sleeve=SleeveType.SATELLITE),
        ],
    )


def test_simulation_produces_equity_curve(sample_prices, start_date, end_date):
    portfolio = _make_portfolio()
    config = RebalanceConfig(frequency=RebalanceFrequency.QUARTERLY)

    result = run_simulation(
        prices=sample_prices,
        portfolio=portfolio,
        rebalance_config=config,
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )

    assert len(result["equity_curve"]) > 200
    assert result["equity_curve"][0].value == 1_000_000.0
    assert len(result["rebalance_events"]) > 0
    assert len(result["annual_returns"]) > 0


def test_simulation_rebalance_events_count(sample_prices, start_date, end_date):
    """Quarterly rebalancing over ~5 years should produce ~19-20 events."""
    portfolio = _make_portfolio()
    config = RebalanceConfig(frequency=RebalanceFrequency.QUARTERLY)

    result = run_simulation(
        prices=sample_prices,
        portfolio=portfolio,
        rebalance_config=config,
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )

    n_events = len(result["rebalance_events"])
    assert 15 <= n_events <= 22, f"Expected ~20 quarterly rebalances, got {n_events}"


def test_simulation_with_rules(sample_prices, start_date, end_date):
    """Backtest with a momentum rule that can fire."""
    portfolio = _make_portfolio()
    config = RebalanceConfig(
        frequency=RebalanceFrequency.QUARTERLY,
        rules=[
            RebalanceRule(
                name="Reduce XLK on weak momentum",
                metric=RuleMetric.MOMENTUM_3M,
                ticker="XLK",
                operator=RuleOperator.LT,
                threshold=-5.0,
                actions=[
                    RuleAction(
                        action_type=RuleActionType.REPLACE_WITH,
                        target_ticker="XLK",
                        value=0,
                        replacement_ticker="SHV",
                    )
                ],
            )
        ],
    )

    result = run_simulation(
        prices=sample_prices,
        portfolio=portfolio,
        rebalance_config=config,
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )

    assert len(result["equity_curve"]) > 200
    # Check that at least some rebalance events occurred
    assert len(result["rebalance_events"]) > 0


def test_benchmark_simulation(sample_prices, start_date, end_date):
    weights = {"SPY": 0.60, "AGG": 0.40}

    result = run_benchmark_simulation(
        prices=sample_prices,
        weights=weights,
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )

    assert len(result["equity_curve"]) > 200
    assert result["equity_curve"][0].value == 1_000_000.0
    assert len(result["annual_returns"]) > 0


def test_monthly_vs_quarterly_rebalance(sample_prices, start_date, end_date):
    """Monthly rebalancing should produce more rebalance events than quarterly."""
    portfolio = _make_portfolio()

    monthly = run_simulation(
        prices=sample_prices,
        portfolio=portfolio,
        rebalance_config=RebalanceConfig(frequency=RebalanceFrequency.MONTHLY),
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )
    quarterly = run_simulation(
        prices=sample_prices,
        portfolio=portfolio,
        rebalance_config=RebalanceConfig(frequency=RebalanceFrequency.QUARTERLY),
        start_date=start_date,
        end_date=end_date,
        initial_capital=1_000_000,
    )

    assert len(monthly["rebalance_events"]) > len(quarterly["rebalance_events"])
