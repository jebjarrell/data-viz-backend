"""Rules engine: evaluate trading rules against market data."""

from __future__ import annotations

import logging
from datetime import date

import numpy as np
import pandas as pd

from app.models.rules import (
    RebalanceRule,
    RuleActionType,
    RuleMetric,
    RuleOperator,
)

logger = logging.getLogger(__name__)


def compute_metric(
    metric: RuleMetric,
    ticker: str,
    prices: pd.DataFrame,
    as_of: date,
    benchmark_ticker: str = "SPY",
) -> float | None:
    """Compute a rule metric value for a given ticker as of a specific date.

    Returns None if insufficient data.
    """
    if ticker not in prices.columns:
        return None

    ts = prices[ticker]
    # Get data up to as_of date
    ts = ts.loc[:pd.Timestamp(as_of)]

    if ts.empty:
        return None

    current_price = ts.iloc[-1]

    if metric == RuleMetric.MOMENTUM_1M:
        return _momentum(ts, 21)
    elif metric == RuleMetric.MOMENTUM_3M:
        return _momentum(ts, 63)
    elif metric == RuleMetric.MOMENTUM_6M:
        return _momentum(ts, 126)
    elif metric == RuleMetric.MOMENTUM_12M:
        return _momentum(ts, 252)
    elif metric == RuleMetric.REL_MOMENTUM_3M:
        return _relative_momentum(ts, prices, benchmark_ticker, as_of, 63)
    elif metric == RuleMetric.REL_MOMENTUM_6M:
        return _relative_momentum(ts, prices, benchmark_ticker, as_of, 126)
    elif metric == RuleMetric.PRICE_VS_SMA200:
        if len(ts) < 200:
            return None
        sma200 = ts.iloc[-200:].mean()
        return ((current_price / sma200) - 1.0) * 100.0
    elif metric == RuleMetric.VOLATILITY_60D:
        if len(ts) < 61:
            return None
        returns = ts.iloc[-61:].pct_change().dropna()
        return float(returns.std() * np.sqrt(252) * 100.0)
    elif metric == RuleMetric.DRAWDOWN:
        peak = ts.expanding().max()
        dd = (ts / peak - 1.0) * 100.0
        return float(dd.iloc[-1])

    return None


def _momentum(ts: pd.Series, lookback_days: int) -> float | None:
    if len(ts) < lookback_days + 1:
        return None
    return float((ts.iloc[-1] / ts.iloc[-lookback_days - 1] - 1.0) * 100.0)


def _relative_momentum(
    ts: pd.Series,
    prices: pd.DataFrame,
    benchmark_ticker: str,
    as_of: date,
    lookback_days: int,
) -> float | None:
    if benchmark_ticker not in prices.columns:
        return None

    bench = prices[benchmark_ticker].loc[:pd.Timestamp(as_of)]
    asset_mom = _momentum(ts, lookback_days)
    bench_mom = _momentum(bench, lookback_days)

    if asset_mom is None or bench_mom is None:
        return None

    return asset_mom - bench_mom


def evaluate_condition(
    operator: RuleOperator,
    metric_value: float,
    threshold: float,
) -> bool:
    """Check if a rule condition is met."""
    if operator == RuleOperator.GT:
        return metric_value > threshold
    elif operator == RuleOperator.LT:
        return metric_value < threshold
    elif operator == RuleOperator.GTE:
        return metric_value >= threshold
    elif operator == RuleOperator.LTE:
        return metric_value <= threshold
    return False


def apply_rule_actions(
    rule: RebalanceRule,
    current_weights: dict[str, float],
) -> dict[str, float]:
    """Apply rule actions to modify portfolio weights. Returns new weights dict."""
    weights = dict(current_weights)

    for action in rule.actions:
        target = action.target_ticker
        if action.action_type == RuleActionType.REDUCE_WEIGHT:
            if target in weights:
                weights[target] = weights[target] * (1.0 - action.value)

        elif action.action_type == RuleActionType.INCREASE_WEIGHT:
            if target in weights:
                weights[target] = weights[target] * (1.0 + action.value)

        elif action.action_type == RuleActionType.SET_WEIGHT:
            weights[target] = action.value

        elif action.action_type == RuleActionType.REPLACE_WITH:
            if target in weights and action.replacement_ticker:
                old_weight = weights.pop(target)
                replacement = action.replacement_ticker
                weights[replacement] = weights.get(replacement, 0.0) + old_weight

    return weights


def evaluate_rules(
    rules: list[RebalanceRule],
    current_weights: dict[str, float],
    prices: pd.DataFrame,
    as_of: date,
    benchmark_ticker: str = "SPY",
) -> tuple[dict[str, float], list[str]]:
    """Evaluate all rules and apply triggered actions.

    Returns (new_weights, list of triggered rule names).
    """
    # Sort by priority (lower number = higher priority)
    sorted_rules = sorted(rules, key=lambda r: r.priority)
    triggered: list[str] = []
    weights = dict(current_weights)

    for rule in sorted_rules:
        metric_value = compute_metric(
            rule.metric, rule.ticker, prices, as_of, benchmark_ticker
        )
        if metric_value is None:
            logger.debug(f"Rule '{rule.name}': insufficient data for {rule.ticker}")
            continue

        if evaluate_condition(rule.operator, metric_value, rule.threshold):
            logger.info(
                f"Rule '{rule.name}' triggered: {rule.metric.value}({rule.ticker}) = "
                f"{metric_value:.2f} {rule.operator.value} {rule.threshold}"
            )
            weights = apply_rule_actions(rule, weights)
            triggered.append(rule.name)

    # Renormalize weights to sum to 1.0
    if weights:
        total = sum(weights.values())
        if total > 0:
            weights = {k: v / total for k, v in weights.items()}

    return weights, triggered
