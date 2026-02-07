"""API route handlers."""

from __future__ import annotations

import csv
import io
import json
import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.analytics.metrics import compute_metrics
from app.data.market_data import fetch_prices
from app.db import database as db
from app.engine.backtest import run_benchmark_simulation, run_simulation
from app.models.backtest import BacktestRequest, BacktestResult

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/backtest/run", response_model=BacktestResult)
async def run_backtest(request: BacktestRequest):
    """Run a portfolio backtest and return full results."""
    try:
        # Collect all tickers needed
        strategy_tickers = list(request.portfolio.get_absolute_weights().keys())
        benchmark_tickers = list(request.benchmark.get_weights().keys())

        # Include any tickers referenced in rules (for replacement logic)
        rule_tickers: set[str] = set()
        for rule in request.rebalance_config.rules:
            rule_tickers.add(rule.ticker)
            for action in rule.actions:
                rule_tickers.add(action.target_ticker)
                if action.replacement_ticker:
                    rule_tickers.add(action.replacement_ticker)

        all_tickers = list(set(strategy_tickers + benchmark_tickers + list(rule_tickers)))

        # Fetch price data
        prices = fetch_prices(all_tickers, request.start_date, request.end_date)

        # Determine primary benchmark ticker for relative momentum calcs
        bench_weights = request.benchmark.get_weights()
        primary_bench = max(bench_weights, key=bench_weights.get) if bench_weights else "SPY"

        # Run strategy simulation
        strategy_result = run_simulation(
            prices=prices,
            portfolio=request.portfolio,
            rebalance_config=request.rebalance_config,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_capital=request.initial_capital,
            benchmark_ticker=primary_bench,
        )

        # Run benchmark simulation
        benchmark_result = run_benchmark_simulation(
            prices=prices,
            weights=bench_weights,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_capital=request.initial_capital,
        )

        # Compute analytics
        strategy_metrics = compute_metrics(
            daily_returns=strategy_result["daily_returns"],
            benchmark_daily_returns=benchmark_result["daily_returns"],
            annual_returns=strategy_result["annual_returns"],
        )
        benchmark_metrics = compute_metrics(
            daily_returns=benchmark_result["daily_returns"],
            benchmark_daily_returns=benchmark_result["daily_returns"],
            annual_returns=benchmark_result["annual_returns"],
        )

        result = BacktestResult(
            created_at=datetime.utcnow(),
            request=request,
            strategy_metrics=strategy_metrics,
            benchmark_metrics=benchmark_metrics,
            strategy_equity_curve=strategy_result["equity_curve"],
            benchmark_equity_curve=benchmark_result["equity_curve"],
            strategy_drawdown_series=strategy_result["drawdown_series"],
            rolling_12m_return=strategy_result["rolling_12m_return"],
            annual_returns=strategy_result["annual_returns"],
            benchmark_annual_returns=benchmark_result["annual_returns"],
            rebalance_events=strategy_result["rebalance_events"],
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Backtest failed")
        raise HTTPException(status_code=500, detail=f"Backtest failed: {str(e)}")


@router.post("/backtest/save")
async def save_backtest(result: BacktestResult, name: str = ""):
    """Save a backtest result to the database."""
    bt_name = name or result.request.portfolio.name
    bt_id = await db.save_backtest(
        request_json=result.request.model_dump_json(),
        result_json=result.model_dump_json(),
        name=bt_name,
    )
    return {"id": bt_id, "name": bt_name}


@router.get("/backtest/{bt_id}")
async def get_backtest(bt_id: str):
    """Retrieve a saved backtest."""
    result = await db.get_backtest(bt_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Backtest not found")
    return result


@router.get("/backtests")
async def list_backtests(limit: int = 50):
    """List saved backtests."""
    return await db.list_backtests(limit)


@router.delete("/backtest/{bt_id}")
async def delete_backtest(bt_id: str):
    """Delete a saved backtest."""
    deleted = await db.delete_backtest(bt_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Backtest not found")
    return {"deleted": True}


@router.post("/backtest/export/csv")
async def export_backtest_csv(result: BacktestResult):
    """Export backtest results as CSV."""
    output = io.StringIO()
    writer = csv.writer(output)

    # Summary section
    writer.writerow(["Portfolio BackTester - Results Export"])
    writer.writerow([])
    writer.writerow(["Portfolio", result.request.portfolio.name])
    writer.writerow(["Benchmark", result.request.benchmark.name])
    writer.writerow(["Period", f"{result.request.start_date} to {result.request.end_date}"])
    writer.writerow(["Initial Capital", f"${result.request.initial_capital:,.2f}"])
    writer.writerow([])

    # Metrics comparison
    writer.writerow(["Metric", "Strategy", "Benchmark"])
    sm = result.strategy_metrics
    bm = result.benchmark_metrics
    rows = [
        ("Total Return (%)", sm.total_return_pct, bm.total_return_pct),
        ("CAGR (%)", sm.cagr_pct, bm.cagr_pct),
        ("Volatility (%)", sm.annualized_volatility_pct, bm.annualized_volatility_pct),
        ("Max Drawdown (%)", sm.max_drawdown_pct, bm.max_drawdown_pct),
        ("Max DD Duration (days)", sm.max_drawdown_duration_days, bm.max_drawdown_duration_days),
        ("Sharpe Ratio", sm.sharpe_ratio, bm.sharpe_ratio),
        ("Sortino Ratio", sm.sortino_ratio, bm.sortino_ratio),
        ("Calmar Ratio", sm.calmar_ratio, bm.calmar_ratio),
        ("Alpha (%)", sm.alpha_pct, "—"),
        ("Beta", sm.beta, "—"),
        ("Tracking Error (%)", sm.tracking_error_pct, "—"),
        ("Information Ratio", sm.information_ratio, "—"),
        ("Best Year (%)", sm.best_year_pct, bm.best_year_pct),
        ("Worst Year (%)", sm.worst_year_pct, bm.worst_year_pct),
    ]
    for row in rows:
        writer.writerow(row)

    writer.writerow([])

    # Annual returns
    writer.writerow(["Year", "Strategy Return (%)", "Benchmark Return (%)"])
    all_years = sorted(set(list(result.annual_returns.keys()) + list(result.benchmark_annual_returns.keys())))
    for year in all_years:
        writer.writerow([
            year,
            result.annual_returns.get(year, ""),
            result.benchmark_annual_returns.get(year, ""),
        ])

    writer.writerow([])

    # Equity curve
    writer.writerow(["Date", "Strategy Value", "Benchmark Value"])
    bench_map = {pt.date.isoformat(): pt.value for pt in result.benchmark_equity_curve}
    for pt in result.strategy_equity_curve:
        writer.writerow([
            pt.date.isoformat(),
            pt.value,
            bench_map.get(pt.date.isoformat(), ""),
        ])

    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=backtest_results.csv"},
    )


# ---- Portfolio management ----

@router.post("/portfolio/save")
async def save_portfolio(spec_json: str, name: str):
    """Save a portfolio configuration."""
    p_id = await db.save_portfolio(spec_json, name)
    return {"id": p_id, "name": name}


@router.get("/portfolios")
async def list_portfolios(limit: int = 50):
    return await db.list_portfolios(limit)


@router.get("/portfolio/{p_id}")
async def get_portfolio(p_id: str):
    result = await db.get_portfolio(p_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return result


@router.delete("/portfolio/{p_id}")
async def delete_portfolio(p_id: str):
    deleted = await db.delete_portfolio(p_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return {"deleted": True}
