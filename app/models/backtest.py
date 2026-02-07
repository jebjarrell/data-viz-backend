"""Backtest request and result models."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field

from app.models.portfolio import BenchmarkSpec, PortfolioSpec
from app.models.rules import RebalanceConfig


class BacktestRequest(BaseModel):
    """Input to run a backtest."""

    portfolio: PortfolioSpec
    benchmark: BenchmarkSpec = Field(default_factory=BenchmarkSpec)
    rebalance_config: RebalanceConfig = Field(default_factory=RebalanceConfig)
    start_date: date = Field(default=date(1995, 1, 1))
    end_date: date = Field(default_factory=date.today)
    initial_capital: float = Field(default=1_000_000.0, gt=0)


class PerformanceMetrics(BaseModel):
    """Computed analytics for a backtest run."""

    # Returns
    total_return_pct: float = Field(description="Cumulative return (%)")
    cagr_pct: float = Field(description="Compound annual growth rate (%)")
    best_year_pct: float = Field(description="Best calendar year return (%)")
    worst_year_pct: float = Field(description="Worst calendar year return (%)")

    # Risk
    annualized_volatility_pct: float
    max_drawdown_pct: float = Field(description="Maximum peak-to-trough drawdown (%)")
    max_drawdown_duration_days: int = Field(description="Longest drawdown duration in days")

    # Risk-adjusted
    sharpe_ratio: float = Field(description="Sharpe ratio (rf=risk-free rate)")
    sortino_ratio: float = Field(description="Sortino ratio (downside deviation)")
    calmar_ratio: float = Field(description="CAGR / max drawdown")

    # Vs benchmark
    alpha_pct: float = Field(description="Annualized alpha vs benchmark (%)")
    beta: float = Field(description="Portfolio beta vs benchmark")
    tracking_error_pct: float = Field(description="Annualized tracking error (%)")
    information_ratio: float = Field(description="Excess return / tracking error")


class TimeSeriesPoint(BaseModel):
    """A single point in a time series."""

    date: date
    value: float


class RebalanceEvent(BaseModel):
    """Record of a rebalance action taken."""

    date: date
    rule_name: str | None = Field(
        default=None, description="Rule that triggered this, or None for scheduled rebalance"
    )
    old_weights: dict[str, float]
    new_weights: dict[str, float]
    trades: dict[str, float] = Field(
        description="Ticker -> dollar amount traded (positive=buy, negative=sell)"
    )


class BacktestResult(BaseModel):
    """Full backtest output."""

    # Metadata
    id: str | None = None
    created_at: datetime | None = None
    request: BacktestRequest

    # Strategy results
    strategy_metrics: PerformanceMetrics
    benchmark_metrics: PerformanceMetrics

    # Time series for charting
    strategy_equity_curve: list[TimeSeriesPoint]
    benchmark_equity_curve: list[TimeSeriesPoint]
    strategy_drawdown_series: list[TimeSeriesPoint]
    rolling_12m_return: list[TimeSeriesPoint]

    # Calendar year returns
    annual_returns: dict[int, float] = Field(description="Year -> return %")
    benchmark_annual_returns: dict[int, float]

    # Rebalance log
    rebalance_events: list[RebalanceEvent]
