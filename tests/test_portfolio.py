"""Tests for portfolio models."""

import pytest

from app.models.portfolio import (
    AssetClass,
    BenchmarkSpec,
    Holding,
    PortfolioSpec,
    SleeveType,
)


def test_portfolio_absolute_weights():
    """Core 70% / satellite 30% weights should compute correctly."""
    portfolio = PortfolioSpec(
        name="Test Portfolio",
        core_weight=0.70,
        holdings=[
            Holding(ticker="SPY", weight=0.60, sleeve=SleeveType.CORE),
            Holding(ticker="AGG", weight=0.40, sleeve=SleeveType.CORE),
            Holding(ticker="XLK", weight=0.50, sleeve=SleeveType.SATELLITE),
            Holding(ticker="SLV", weight=0.50, sleeve=SleeveType.SATELLITE),
        ],
    )

    weights = portfolio.get_absolute_weights()
    assert abs(weights["SPY"] - 0.42) < 0.001  # 0.60 * 0.70
    assert abs(weights["AGG"] - 0.28) < 0.001  # 0.40 * 0.70
    assert abs(weights["XLK"] - 0.15) < 0.001  # 0.50 * 0.30
    assert abs(weights["SLV"] - 0.15) < 0.001  # 0.50 * 0.30
    assert abs(sum(weights.values()) - 1.0) < 0.001


def test_portfolio_sleeve_validation_fails():
    """Sleeve weights that don't sum to 1 should raise."""
    with pytest.raises(ValueError, match="core sleeve weights"):
        PortfolioSpec(
            holdings=[
                Holding(ticker="SPY", weight=0.50, sleeve=SleeveType.CORE),
                Holding(ticker="AGG", weight=0.30, sleeve=SleeveType.CORE),
            ],
        )


def test_benchmark_default_weights():
    bench = BenchmarkSpec()
    weights = bench.get_weights()
    assert abs(weights["SPY"] - 0.60) < 0.001
    assert abs(weights["AGG"] - 0.40) < 0.001


def test_satellite_weight_property():
    p = PortfolioSpec(
        core_weight=0.65,
        holdings=[
            Holding(ticker="SPY", weight=1.0, sleeve=SleeveType.CORE),
            Holding(ticker="XLK", weight=1.0, sleeve=SleeveType.SATELLITE),
        ],
    )
    assert abs(p.satellite_weight - 0.35) < 0.001
