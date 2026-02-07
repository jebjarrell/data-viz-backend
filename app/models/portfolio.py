"""Portfolio and asset allocation models."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, model_validator


class AssetClass(str, Enum):
    EQUITY = "equity"
    FIXED_INCOME = "fixed_income"
    COMMODITY = "commodity"
    ALTERNATIVE = "alternative"
    CASH = "cash"


class SleeveType(str, Enum):
    CORE = "core"
    SATELLITE = "satellite"


class Holding(BaseModel):
    """A single position in the portfolio, identified by ticker."""

    ticker: str = Field(description="Ticker symbol (e.g., SPY, AGG, SLV)")
    weight: float = Field(ge=0.0, le=1.0, description="Target weight within its sleeve (0-1)")
    asset_class: AssetClass = AssetClass.EQUITY
    sleeve: SleeveType = SleeveType.CORE


class PortfolioSpec(BaseModel):
    """Full portfolio specification with core and satellite sleeves."""

    name: str = "My Portfolio"
    core_weight: float = Field(
        default=0.70, ge=0.0, le=1.0, description="Weight allocated to core sleeve"
    )
    holdings: list[Holding] = Field(min_length=1)

    @property
    def satellite_weight(self) -> float:
        return round(1.0 - self.core_weight, 10)

    @model_validator(mode="after")
    def validate_sleeve_weights(self) -> PortfolioSpec:
        for sleeve_type in SleeveType:
            sleeve_holdings = [h for h in self.holdings if h.sleeve == sleeve_type]
            if not sleeve_holdings:
                continue
            total = sum(h.weight for h in sleeve_holdings)
            if abs(total - 1.0) > 0.01:
                raise ValueError(
                    f"{sleeve_type.value} sleeve weights sum to {total:.4f}, must sum to 1.0"
                )
        return self

    def get_absolute_weights(self) -> dict[str, float]:
        """Return {ticker: absolute_weight} across the full portfolio."""
        weights: dict[str, float] = {}
        for h in self.holdings:
            sleeve_alloc = self.core_weight if h.sleeve == SleeveType.CORE else self.satellite_weight
            weights[h.ticker] = h.weight * sleeve_alloc
        return weights


class BenchmarkSpec(BaseModel):
    """Benchmark portfolio for comparison (e.g., 60/40)."""

    name: str = "60/40 Benchmark"
    holdings: list[Holding] = Field(
        default_factory=lambda: [
            Holding(ticker="SPY", weight=0.60, asset_class=AssetClass.EQUITY, sleeve=SleeveType.CORE),
            Holding(ticker="AGG", weight=0.40, asset_class=AssetClass.FIXED_INCOME, sleeve=SleeveType.CORE),
        ]
    )

    def get_weights(self) -> dict[str, float]:
        return {h.ticker: h.weight for h in self.holdings}
