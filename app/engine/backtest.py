"""Core backtesting engine."""

from __future__ import annotations

import logging
from datetime import date

import numpy as np
import pandas as pd
from dateutil.relativedelta import relativedelta

from app.models.backtest import RebalanceEvent, TimeSeriesPoint
from app.models.portfolio import PortfolioSpec
from app.models.rules import RebalanceConfig, RebalanceFrequency
from app.engine.rules import evaluate_rules

logger = logging.getLogger(__name__)


def _next_rebalance_dates(
    start: date, end: date, frequency: RebalanceFrequency
) -> list[date]:
    """Generate rebalance dates from start to end at the given frequency."""
    delta_map = {
        RebalanceFrequency.MONTHLY: relativedelta(months=1),
        RebalanceFrequency.QUARTERLY: relativedelta(months=3),
        RebalanceFrequency.SEMIANNUAL: relativedelta(months=6),
        RebalanceFrequency.ANNUAL: relativedelta(years=1),
    }
    delta = delta_map[frequency]
    dates: list[date] = []
    current = start + delta
    while current <= end:
        dates.append(current)
        current = current + delta
    return dates


def _find_trading_day(target: date, trading_days: pd.DatetimeIndex) -> pd.Timestamp | None:
    """Find the nearest trading day on or after the target date."""
    candidates = trading_days[trading_days >= pd.Timestamp(target)]
    if len(candidates) == 0:
        return None
    return candidates[0]


def run_simulation(
    prices: pd.DataFrame,
    portfolio: PortfolioSpec,
    rebalance_config: RebalanceConfig,
    start_date: date,
    end_date: date,
    initial_capital: float,
    benchmark_ticker: str = "SPY",
) -> dict:
    """Run a day-by-day portfolio simulation.

    Returns a dict with:
      - equity_curve: list[TimeSeriesPoint]
      - drawdown_series: list[TimeSeriesPoint]
      - rebalance_events: list[RebalanceEvent]
      - daily_returns: pd.Series
      - annual_returns: dict[int, float]
    """
    # Filter prices to the simulation window
    sim_prices = prices.loc[
        (prices.index >= pd.Timestamp(start_date))
        & (prices.index <= pd.Timestamp(end_date))
    ].copy()

    if sim_prices.empty:
        raise ValueError("No price data available for the simulation period.")

    trading_days = sim_prices.index
    target_weights = portfolio.get_absolute_weights()

    # Ensure all tickers have data
    missing = [t for t in target_weights if t not in sim_prices.columns]
    if missing:
        raise ValueError(f"No price data for tickers: {missing}")

    # Generate rebalance schedule
    rebal_dates_raw = _next_rebalance_dates(start_date, end_date, rebalance_config.frequency)
    rebal_dates: set[pd.Timestamp] = set()
    for d in rebal_dates_raw:
        td = _find_trading_day(d, trading_days)
        if td is not None:
            rebal_dates.add(td)

    # ---- Simulation state ----
    tickers = list(target_weights.keys())
    # Number of shares held (fractional allowed)
    shares: dict[str, float] = {}
    cash = initial_capital

    # Initial allocation
    first_day = trading_days[0]
    first_prices = sim_prices.loc[first_day]
    for ticker in tickers:
        alloc = initial_capital * target_weights[ticker]
        price = first_prices[ticker]
        shares[ticker] = alloc / price
    cash = 0.0

    # Tracking arrays
    equity_values: list[float] = []
    equity_dates: list[date] = []
    rebalance_events: list[RebalanceEvent] = []

    # ---- Day-by-day loop ----
    for i, day in enumerate(trading_days):
        day_prices = sim_prices.loc[day]

        # Portfolio value
        portfolio_value = cash + sum(
            shares.get(t, 0.0) * day_prices.get(t, 0.0) for t in tickers
        )
        equity_values.append(portfolio_value)
        equity_dates.append(day.date())

        # Check for rebalance
        if day in rebal_dates and i > 0:
            old_weights = _current_weights(shares, day_prices, portfolio_value, tickers)

            # Evaluate rules
            new_weights, triggered_rules = evaluate_rules(
                rebalance_config.rules,
                dict(target_weights),
                prices,
                day.date(),
                benchmark_ticker,
            )

            if not triggered_rules and rebalance_config.drift_rebalance:
                # No rules fired, rebalance to target
                new_weights = dict(target_weights)
                rule_name = None
            elif triggered_rules:
                rule_name = ", ".join(triggered_rules)
            else:
                # No rebalance needed
                continue

            # Handle any new tickers introduced by rules (e.g., REPLACE_WITH)
            for ticker in new_weights:
                if ticker not in tickers:
                    tickers.append(ticker)
                if ticker not in shares:
                    shares[ticker] = 0.0

            # Execute rebalance trades
            trades: dict[str, float] = {}
            for ticker in list(new_weights.keys()):
                target_value = portfolio_value * new_weights.get(ticker, 0.0)
                current_value = shares.get(ticker, 0.0) * day_prices.get(ticker, 0.0)
                trade_value = target_value - current_value
                if abs(trade_value) > 0.01:
                    price = day_prices.get(ticker, 0.0)
                    if price > 0:
                        shares[ticker] = shares.get(ticker, 0.0) + trade_value / price
                        trades[ticker] = round(trade_value, 2)

            # Remove tickers with zero weight
            for ticker in list(shares.keys()):
                if ticker not in new_weights or new_weights[ticker] == 0:
                    if shares[ticker] > 0:
                        sell_value = shares[ticker] * day_prices.get(ticker, 0.0)
                        trades[ticker] = round(-sell_value, 2)
                    shares[ticker] = 0.0

            rebalance_events.append(
                RebalanceEvent(
                    date=day.date(),
                    rule_name=rule_name,
                    old_weights={k: round(v, 6) for k, v in old_weights.items()},
                    new_weights={k: round(v, 6) for k, v in new_weights.items()},
                    trades=trades,
                )
            )

    # ---- Build results ----
    equity_series = pd.Series(equity_values, index=pd.DatetimeIndex(equity_dates))
    daily_returns = equity_series.pct_change().dropna()

    # Drawdown series
    peak = equity_series.expanding().max()
    drawdown = (equity_series / peak - 1.0) * 100.0

    # Annual returns
    annual_returns: dict[int, float] = {}
    for year in range(equity_dates[0].year, equity_dates[-1].year + 1):
        year_data = equity_series.loc[
            (equity_series.index >= pd.Timestamp(date(year, 1, 1)))
            & (equity_series.index <= pd.Timestamp(date(year, 12, 31)))
        ]
        if len(year_data) >= 2:
            annual_returns[year] = round((year_data.iloc[-1] / year_data.iloc[0] - 1.0) * 100, 2)

    # Equity curve as TimeSeriesPoints
    equity_curve = [
        TimeSeriesPoint(date=d, value=round(v, 2))
        for d, v in zip(equity_dates, equity_values)
    ]
    drawdown_series_pts = [
        TimeSeriesPoint(date=d, value=round(float(drawdown.iloc[i]), 4))
        for i, d in enumerate(equity_dates)
    ]

    # Rolling 12-month return
    rolling_12m: list[TimeSeriesPoint] = []
    for i in range(252, len(equity_values)):
        ret = (equity_values[i] / equity_values[i - 252] - 1.0) * 100
        rolling_12m.append(TimeSeriesPoint(date=equity_dates[i], value=round(ret, 2)))

    return {
        "equity_curve": equity_curve,
        "drawdown_series": drawdown_series_pts,
        "rebalance_events": rebalance_events,
        "daily_returns": daily_returns,
        "annual_returns": annual_returns,
        "rolling_12m_return": rolling_12m,
    }


def run_benchmark_simulation(
    prices: pd.DataFrame,
    weights: dict[str, float],
    start_date: date,
    end_date: date,
    initial_capital: float,
) -> dict:
    """Run a simple buy-and-hold (or annual rebalance) benchmark simulation."""
    sim_prices = prices.loc[
        (prices.index >= pd.Timestamp(start_date))
        & (prices.index <= pd.Timestamp(end_date))
    ].copy()

    if sim_prices.empty:
        raise ValueError("No price data for benchmark simulation period.")

    trading_days = sim_prices.index
    tickers = list(weights.keys())
    missing = [t for t in tickers if t not in sim_prices.columns]
    if missing:
        raise ValueError(f"No price data for benchmark tickers: {missing}")

    # Annual rebalance dates for the benchmark
    rebal_dates: set[pd.Timestamp] = set()
    for d in _next_rebalance_dates(start_date, end_date, RebalanceFrequency.ANNUAL):
        td = _find_trading_day(d, trading_days)
        if td is not None:
            rebal_dates.add(td)

    shares: dict[str, float] = {}
    first_prices = sim_prices.loc[trading_days[0]]
    for ticker in tickers:
        alloc = initial_capital * weights[ticker]
        shares[ticker] = alloc / first_prices[ticker]

    equity_values: list[float] = []
    equity_dates: list[date] = []

    for i, day in enumerate(trading_days):
        day_prices = sim_prices.loc[day]
        pv = sum(shares[t] * day_prices[t] for t in tickers)
        equity_values.append(pv)
        equity_dates.append(day.date())

        if day in rebal_dates and i > 0:
            for ticker in tickers:
                target_value = pv * weights[ticker]
                shares[ticker] = target_value / day_prices[ticker]

    equity_series = pd.Series(equity_values, index=pd.DatetimeIndex(equity_dates))
    daily_returns = equity_series.pct_change().dropna()

    peak = equity_series.expanding().max()
    drawdown = (equity_series / peak - 1.0) * 100.0

    annual_returns: dict[int, float] = {}
    for year in range(equity_dates[0].year, equity_dates[-1].year + 1):
        year_data = equity_series.loc[
            (equity_series.index >= pd.Timestamp(date(year, 1, 1)))
            & (equity_series.index <= pd.Timestamp(date(year, 12, 31)))
        ]
        if len(year_data) >= 2:
            annual_returns[year] = round((year_data.iloc[-1] / year_data.iloc[0] - 1.0) * 100, 2)

    equity_curve = [
        TimeSeriesPoint(date=d, value=round(v, 2))
        for d, v in zip(equity_dates, equity_values)
    ]

    return {
        "equity_curve": equity_curve,
        "daily_returns": daily_returns,
        "annual_returns": annual_returns,
    }


def _current_weights(
    shares: dict[str, float],
    prices: pd.Series,
    portfolio_value: float,
    tickers: list[str],
) -> dict[str, float]:
    """Calculate current portfolio weights."""
    if portfolio_value == 0:
        return {t: 0.0 for t in tickers}
    return {
        t: (shares.get(t, 0.0) * prices.get(t, 0.0)) / portfolio_value
        for t in tickers
        if shares.get(t, 0.0) > 0
    }
