"""Market data fetching and caching via yfinance."""

from __future__ import annotations

import logging
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)

CACHE_DIR = Path(__file__).resolve().parent.parent.parent / ".cache" / "prices"


def _cache_path(ticker: str) -> Path:
    return CACHE_DIR / f"{ticker.upper()}.parquet"


def fetch_prices(
    tickers: list[str],
    start: date,
    end: date,
    cache: bool = True,
) -> pd.DataFrame:
    """Fetch adjusted close prices for the given tickers.

    Returns a DataFrame with DatetimeIndex and one column per ticker (adjusted close).
    Missing data (e.g., ticker didn't exist yet) is forward-filled then back-filled.
    """
    # We request extra history for computing long lookback indicators (SMA200, 12m momentum)
    fetch_start = start - timedelta(days=400)

    all_series: dict[str, pd.Series] = {}
    tickers_to_download: list[str] = []

    if cache:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    for ticker in tickers:
        ticker = ticker.upper()
        cached = _try_load_cache(ticker, fetch_start, end) if cache else None
        if cached is not None:
            all_series[ticker] = cached
        else:
            tickers_to_download.append(ticker)

    if tickers_to_download:
        downloaded = _download_batch(tickers_to_download, fetch_start, end)
        for ticker, series in downloaded.items():
            all_series[ticker] = series
            if cache:
                _save_cache(ticker, series)

    if not all_series:
        raise ValueError("No price data could be fetched for the given tickers.")

    df = pd.DataFrame(all_series)
    df = df.sort_index()
    df = df.ffill().bfill()
    return df


def _try_load_cache(ticker: str, start: date, end: date) -> pd.Series | None:
    """Load cached parquet if it covers the requested range and is fresh (< 1 day old)."""
    path = _cache_path(ticker)
    if not path.exists():
        return None

    try:
        cached = pd.read_parquet(path)
        series = cached["close"]

        # Check if cache covers the range
        cached_start = series.index.min().date()
        cached_end = series.index.max().date()

        if cached_start <= start and cached_end >= end - timedelta(days=5):
            logger.debug(f"Cache hit for {ticker}")
            return series
    except Exception:
        logger.debug(f"Cache read failed for {ticker}, will re-download")

    return None


def _save_cache(ticker: str, series: pd.Series) -> None:
    path = _cache_path(ticker)
    df = pd.DataFrame({"close": series})
    df.to_parquet(path)


def _download_batch(tickers: list[str], start: date, end: date) -> dict[str, pd.Series]:
    """Download price data from Yahoo Finance."""
    result: dict[str, pd.Series] = {}

    logger.info(f"Downloading price data for {tickers} from {start} to {end}")

    if len(tickers) == 1:
        data = yf.download(
            tickers[0],
            start=start.isoformat(),
            end=end.isoformat(),
            auto_adjust=True,
            progress=False,
        )
        if data is not None and not data.empty:
            close = data["Close"]
            if isinstance(close, pd.DataFrame):
                close = close.iloc[:, 0]
            close.name = tickers[0]
            result[tickers[0]] = close
    else:
        data = yf.download(
            tickers,
            start=start.isoformat(),
            end=end.isoformat(),
            auto_adjust=True,
            progress=False,
            group_by="ticker",
        )
        if data is not None and not data.empty:
            for ticker in tickers:
                try:
                    if ticker in data.columns.get_level_values(0):
                        close = data[ticker]["Close"]
                        if isinstance(close, pd.DataFrame):
                            close = close.iloc[:, 0]
                        close = close.dropna()
                        if not close.empty:
                            result[ticker] = close
                            result[ticker].name = ticker
                        else:
                            logger.warning(f"No data for {ticker}")
                    else:
                        logger.warning(f"Ticker {ticker} not found in download results")
                except Exception as e:
                    logger.warning(f"Failed to extract data for {ticker}: {e}")

    return result
