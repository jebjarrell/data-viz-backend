"""Tests for the rules engine."""

from datetime import date

import numpy as np
import pandas as pd

from app.engine.rules import (
    apply_rule_actions,
    compute_metric,
    evaluate_condition,
    evaluate_rules,
)
from app.models.rules import (
    RebalanceRule,
    RuleAction,
    RuleActionType,
    RuleMetric,
    RuleOperator,
)


def test_momentum_metric(sample_prices):
    """3-month momentum should be calculable."""
    val = compute_metric(
        RuleMetric.MOMENTUM_3M, "SPY", sample_prices, date(2019, 6, 1)
    )
    assert val is not None
    assert isinstance(val, float)


def test_volatility_metric(sample_prices):
    val = compute_metric(
        RuleMetric.VOLATILITY_60D, "SPY", sample_prices, date(2019, 6, 1)
    )
    assert val is not None
    assert val > 0  # vol should be positive


def test_drawdown_metric(sample_prices):
    val = compute_metric(
        RuleMetric.DRAWDOWN, "SPY", sample_prices, date(2019, 6, 1)
    )
    assert val is not None
    assert val <= 0  # drawdown is always <= 0


def test_evaluate_condition():
    assert evaluate_condition(RuleOperator.GT, 5.0, 3.0) is True
    assert evaluate_condition(RuleOperator.GT, 3.0, 5.0) is False
    assert evaluate_condition(RuleOperator.LT, 2.0, 5.0) is True
    assert evaluate_condition(RuleOperator.GTE, 5.0, 5.0) is True
    assert evaluate_condition(RuleOperator.LTE, 5.0, 5.0) is True


def test_apply_reduce_weight():
    weights = {"SPY": 0.60, "AGG": 0.40}
    rule = RebalanceRule(
        name="Reduce SPY",
        metric=RuleMetric.MOMENTUM_3M,
        ticker="SPY",
        operator=RuleOperator.LT,
        threshold=-5.0,
        actions=[
            RuleAction(
                action_type=RuleActionType.REDUCE_WEIGHT,
                target_ticker="SPY",
                value=0.50,
            )
        ],
    )
    new_weights = apply_rule_actions(rule, weights)
    assert abs(new_weights["SPY"] - 0.30) < 0.001
    assert abs(new_weights["AGG"] - 0.40) < 0.001


def test_apply_replace_with():
    weights = {"XLK": 0.30, "SPY": 0.70}
    rule = RebalanceRule(
        name="Replace XLK with SHV",
        metric=RuleMetric.MOMENTUM_3M,
        ticker="XLK",
        operator=RuleOperator.LT,
        threshold=-10.0,
        actions=[
            RuleAction(
                action_type=RuleActionType.REPLACE_WITH,
                target_ticker="XLK",
                value=0,
                replacement_ticker="SHV",
            )
        ],
    )
    new_weights = apply_rule_actions(rule, weights)
    assert "XLK" not in new_weights
    assert abs(new_weights["SHV"] - 0.30) < 0.001
    assert abs(new_weights["SPY"] - 0.70) < 0.001


def test_evaluate_rules_renormalizes(sample_prices):
    """After rules fire and modify weights, they should be renormalized to 1.0."""
    rules = [
        RebalanceRule(
            name="Set SPY to 0.20",
            metric=RuleMetric.MOMENTUM_12M,
            ticker="SPY",
            operator=RuleOperator.GT,
            threshold=-999,  # always triggers
            actions=[
                RuleAction(
                    action_type=RuleActionType.SET_WEIGHT,
                    target_ticker="SPY",
                    value=0.20,
                )
            ],
        )
    ]
    weights = {"SPY": 0.60, "AGG": 0.40}
    new_weights, triggered = evaluate_rules(
        rules, weights, sample_prices, date(2020, 6, 1)
    )
    assert len(triggered) == 1
    assert abs(sum(new_weights.values()) - 1.0) < 0.001
