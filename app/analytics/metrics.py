"""Portfolio performance analytics."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.models.backtest import PerformanceMetrics


def compute_metrics(
    daily_returns: pd.Series,
    benchmark_daily_returns: pd.Series,
    annual_returns: dict[int, float],
    risk_free_rate: float = 0.03,
) -> PerformanceMetrics:
    """Compute full performance metrics from daily return series.

    Args:
        daily_returns: Daily portfolio returns (as decimals, not %)
        benchmark_daily_returns: Daily benchmark returns
        annual_returns: {year: return_pct} dict
        risk_free_rate: Annual risk-free rate (default 3%)
    """
    trading_days_per_year = 252
    n_days = len(daily_returns)
    n_years = n_days / trading_days_per_year

    # ---- Returns ----
    cumulative = (1 + daily_returns).prod() - 1
    total_return_pct = round(cumulative * 100, 2)

    cagr = (1 + cumulative) ** (1 / n_years) - 1 if n_years > 0 else 0.0
    cagr_pct = round(cagr * 100, 2)

    best_year = max(annual_returns.values()) if annual_returns else 0.0
    worst_year = min(annual_returns.values()) if annual_returns else 0.0

    # ---- Risk ----
    vol = daily_returns.std() * np.sqrt(trading_days_per_year)
    annualized_vol_pct = round(vol * 100, 2)

    # Max drawdown
    cumulative_series = (1 + daily_returns).cumprod()
    peak = cumulative_series.expanding().max()
    drawdown = cumulative_series / peak - 1
    max_dd = drawdown.min()
    max_drawdown_pct = round(max_dd * 100, 2)

    # Max drawdown duration
    max_dd_duration = _max_drawdown_duration(drawdown)

    # ---- Risk-adjusted ----
    daily_rf = risk_free_rate / trading_days_per_year
    excess_returns = daily_returns - daily_rf

    sharpe = (excess_returns.mean() / excess_returns.std() * np.sqrt(trading_days_per_year)
              if excess_returns.std() > 0 else 0.0)
    sharpe = round(float(sharpe), 2)

    # Sortino: use downside deviation
    downside = excess_returns[excess_returns < 0]
    downside_std = np.sqrt((downside ** 2).mean()) if len(downside) > 0 else 0.0
    sortino = (excess_returns.mean() / downside_std * np.sqrt(trading_days_per_year)
               if downside_std > 0 else 0.0)
    sortino = round(float(sortino), 2)

    calmar = abs(cagr / max_dd) if max_dd != 0 else 0.0
    calmar = round(float(calmar), 2)

    # ---- Vs Benchmark ----
    alpha, beta, tracking_error, info_ratio = _benchmark_stats(
        daily_returns, benchmark_daily_returns, risk_free_rate
    )

    return PerformanceMetrics(
        total_return_pct=total_return_pct,
        cagr_pct=cagr_pct,
        best_year_pct=best_year,
        worst_year_pct=worst_year,
        annualized_volatility_pct=annualized_vol_pct,
        max_drawdown_pct=max_drawdown_pct,
        max_drawdown_duration_days=max_dd_duration,
        sharpe_ratio=sharpe,
        sortino_ratio=sortino,
        calmar_ratio=calmar,
        alpha_pct=alpha,
        beta=beta,
        tracking_error_pct=tracking_error,
        information_ratio=info_ratio,
    )


def _max_drawdown_duration(drawdown: pd.Series) -> int:
    """Find the longest streak of consecutive drawdown (not at peak)."""
    in_drawdown = drawdown < 0
    max_duration = 0
    current = 0
    for val in in_drawdown:
        if val:
            current += 1
            max_duration = max(max_duration, current)
        else:
            current = 0
    return max_duration


def _benchmark_stats(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    risk_free_rate: float,
) -> tuple[float, float, float, float]:
    """Compute alpha, beta, tracking error, information ratio.

    Returns (alpha_pct, beta, tracking_error_pct, information_ratio)
    """
    # Align the two series
    aligned = pd.DataFrame({
        "port": portfolio_returns,
        "bench": benchmark_returns,
    }).dropna()

    if len(aligned) < 30:
        return 0.0, 1.0, 0.0, 0.0

    port = aligned["port"]
    bench = aligned["bench"]

    # Beta = Cov(port, bench) / Var(bench)
    cov_matrix = np.cov(port, bench)
    beta = cov_matrix[0, 1] / cov_matrix[1, 1] if cov_matrix[1, 1] > 0 else 1.0
    beta = round(float(beta), 3)

    # Alpha (annualized Jensen's alpha)
    daily_rf = risk_free_rate / 252
    port_excess = port.mean() - daily_rf
    bench_excess = bench.mean() - daily_rf
    daily_alpha = port_excess - beta * bench_excess
    alpha_pct = round(daily_alpha * 252 * 100, 2)

    # Tracking error
    active_returns = port - bench
    tracking_error = active_returns.std() * np.sqrt(252) * 100
    tracking_error = round(float(tracking_error), 2)

    # Information ratio
    info_ratio = (active_returns.mean() / active_returns.std() * np.sqrt(252)
                  if active_returns.std() > 0 else 0.0)
    info_ratio = round(float(info_ratio), 2)

    return alpha_pct, beta, tracking_error, info_ratio
