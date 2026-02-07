"""Rebalancing rules and trading logic models."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class RebalanceFrequency(str, Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMIANNUAL = "semiannual"
    ANNUAL = "annual"


class RuleOperator(str, Enum):
    """Comparison operator for rule conditions."""

    GT = "gt"   # greater than
    LT = "lt"   # less than
    GTE = "gte"  # greater than or equal
    LTE = "lte"  # less than or equal


class RuleMetric(str, Enum):
    """Metrics that can trigger rebalancing adjustments."""

    # Price-based momentum
    MOMENTUM_1M = "momentum_1m"    # 1-month return
    MOMENTUM_3M = "momentum_3m"    # 3-month return
    MOMENTUM_6M = "momentum_6m"    # 6-month return
    MOMENTUM_12M = "momentum_12m"  # 12-month return

    # Relative momentum (vs benchmark)
    REL_MOMENTUM_3M = "rel_momentum_3m"
    REL_MOMENTUM_6M = "rel_momentum_6m"

    # Trend / moving average signals
    PRICE_VS_SMA200 = "price_vs_sma200"  # % above/below 200-day SMA

    # Volatility
    VOLATILITY_60D = "volatility_60d"   # 60-day realized vol (annualized)

    # Drawdown
    DRAWDOWN = "drawdown"  # current drawdown from peak


class RuleActionType(str, Enum):
    """What to do when a rule fires."""

    REDUCE_WEIGHT = "reduce_weight"      # reduce a holding's weight by a factor
    INCREASE_WEIGHT = "increase_weight"  # increase a holding's weight by a factor
    REPLACE_WITH = "replace_with"        # swap one holding for another
    SET_WEIGHT = "set_weight"            # set to exact weight


class RuleAction(BaseModel):
    """What happens when the rule condition is met."""

    action_type: RuleActionType
    target_ticker: str = Field(description="Ticker this action applies to")
    value: float = Field(
        description=(
            "For reduce/increase: factor (0.5 = reduce by half). "
            "For set_weight: new weight. "
            "For replace_with: ignored (use replacement_ticker)."
        )
    )
    replacement_ticker: str | None = Field(
        default=None,
        description="Ticker to replace with (only for REPLACE_WITH action)",
    )


class RebalanceRule(BaseModel):
    """A single conditional rebalancing rule.

    Example: 'If SPY 3-month momentum < -5%, reduce SPY weight by 50% and
    replace with SHV (short-term treasuries).'
    """

    name: str = Field(description="Human-readable rule name")
    description: str = ""

    # Condition
    metric: RuleMetric
    ticker: str = Field(description="Ticker to evaluate the metric on")
    operator: RuleOperator
    threshold: float = Field(
        description="Threshold value (in percentage points for returns/momentum, absolute for ratios)"
    )

    # Action when condition is true
    actions: list[RuleAction] = Field(min_length=1)

    # Priority — lower number fires first if multiple rules conflict
    priority: int = Field(default=100, ge=0)


class RebalanceConfig(BaseModel):
    """Full rebalancing configuration."""

    frequency: RebalanceFrequency = RebalanceFrequency.QUARTERLY
    rules: list[RebalanceRule] = Field(default_factory=list)
    # If true, always rebalance back to target weights even if no rules fire
    drift_rebalance: bool = Field(
        default=True,
        description="Rebalance to target weights at each period even without rule triggers",
    )
    # Maximum drift allowed before forced rebalance (ignored if drift_rebalance is True)
    max_drift_pct: float = Field(
        default=0.05,
        description="Max allowed drift from target before forced rebalance (e.g., 0.05 = 5%)",
    )
