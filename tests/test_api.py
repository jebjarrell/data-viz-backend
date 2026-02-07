"""Tests for the API endpoints (using synthetic data)."""

from datetime import date
from unittest.mock import patch

import pandas as pd
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from tests.conftest import *  # noqa: import fixtures


@pytest.fixture
def backtest_payload():
    return {
        "portfolio": {
            "name": "Test Endowment",
            "core_weight": 0.70,
            "holdings": [
                {"ticker": "SPY", "weight": 0.60, "asset_class": "equity", "sleeve": "core"},
                {"ticker": "AGG", "weight": 0.40, "asset_class": "fixed_income", "sleeve": "core"},
                {"ticker": "XLK", "weight": 0.50, "asset_class": "equity", "sleeve": "satellite"},
                {"ticker": "SLV", "weight": 0.50, "asset_class": "commodity", "sleeve": "satellite"},
            ],
        },
        "benchmark": {
            "name": "60/40",
            "holdings": [
                {"ticker": "SPY", "weight": 0.60, "asset_class": "equity", "sleeve": "core"},
                {"ticker": "AGG", "weight": 0.40, "asset_class": "fixed_income", "sleeve": "core"},
            ],
        },
        "rebalance_config": {
            "frequency": "quarterly",
            "rules": [],
            "drift_rebalance": True,
        },
        "start_date": "2018-01-02",
        "end_date": "2022-12-30",
        "initial_capital": 1000000,
    }


@pytest.mark.asyncio
async def test_health_check():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_run_backtest_endpoint(sample_prices, backtest_payload):
    """Test the backtest endpoint with mocked price data."""

    def mock_fetch(tickers, start, end, cache=True):
        return sample_prices[[t for t in tickers if t in sample_prices.columns]]

    with patch("app.api.routes.fetch_prices", side_effect=mock_fetch):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post("/api/backtest/run", json=backtest_payload)
            assert resp.status_code == 200
            data = resp.json()
            assert "strategy_metrics" in data
            assert "benchmark_metrics" in data
            assert "strategy_equity_curve" in data
            assert len(data["strategy_equity_curve"]) > 100
            assert data["strategy_metrics"]["cagr_pct"] is not None
