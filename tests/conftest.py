"""Shared test fixtures."""

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sample_prices() -> pd.DataFrame:
    """Generate synthetic daily price data for testing.

    Creates 5 years of daily prices for SPY, AGG, XLK, SLV, SHV
    with realistic-ish return characteristics.
    """
    np.random.seed(42)
    start = date(2018, 1, 2)
    n_days = 252 * 5  # ~5 years

    dates = pd.bdate_range(start=start, periods=n_days)

    # Annual return / vol assumptions
    assets = {
        "SPY": (0.10, 0.16),   # 10% return, 16% vol
        "AGG": (0.03, 0.04),   # 3% return, 4% vol
        "XLK": (0.14, 0.20),   # 14% return, 20% vol
        "SLV": (0.02, 0.25),   # 2% return, 25% vol
        "SHV": (0.015, 0.005), # 1.5% return, 0.5% vol
        "XLE": (0.04, 0.22),   # 4% return, 22% vol
        "PHYS": (0.03, 0.15),  # 3% return, 15% vol
    }

    data = {}
    for ticker, (ann_ret, ann_vol) in assets.items():
        daily_ret = ann_ret / 252
        daily_vol = ann_vol / np.sqrt(252)
        returns = np.random.normal(daily_ret, daily_vol, n_days)
        prices = 100 * np.cumprod(1 + returns)
        data[ticker] = prices

    return pd.DataFrame(data, index=dates)


@pytest.fixture
def start_date() -> date:
    return date(2018, 1, 2)


@pytest.fixture
def end_date() -> date:
    return date(2022, 12, 30)
