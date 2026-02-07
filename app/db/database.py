"""SQLite database for persisting backtest results and portfolio configs."""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path

import aiosqlite

DB_PATH = Path(__file__).resolve().parent.parent.parent / "backtester.db"

CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS backtests (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    name TEXT NOT NULL,
    request_json TEXT NOT NULL,
    result_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS portfolios (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    name TEXT NOT NULL,
    spec_json TEXT NOT NULL
);
"""


async def get_db() -> aiosqlite.Connection:
    db = await aiosqlite.connect(str(DB_PATH))
    db.row_factory = aiosqlite.Row
    await db.executescript(CREATE_TABLES)
    return db


async def save_backtest(request_json: str, result_json: str, name: str = "") -> str:
    """Save a backtest result. Returns the generated ID."""
    bt_id = str(uuid.uuid4())[:8]
    now = datetime.utcnow().isoformat()
    db = await get_db()
    try:
        await db.execute(
            "INSERT INTO backtests (id, created_at, name, request_json, result_json) VALUES (?, ?, ?, ?, ?)",
            (bt_id, now, name, request_json, result_json),
        )
        await db.commit()
    finally:
        await db.close()
    return bt_id


async def get_backtest(bt_id: str) -> dict | None:
    """Retrieve a saved backtest by ID."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM backtests WHERE id = ?", (bt_id,))
        row = await cursor.fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "created_at": row["created_at"],
            "name": row["name"],
            "request": json.loads(row["request_json"]),
            "result": json.loads(row["result_json"]),
        }
    finally:
        await db.close()


async def list_backtests(limit: int = 50) -> list[dict]:
    """List saved backtests (metadata only, no full results)."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, created_at, name FROM backtests ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        rows = await cursor.fetchall()
        return [{"id": row["id"], "created_at": row["created_at"], "name": row["name"]} for row in rows]
    finally:
        await db.close()


async def delete_backtest(bt_id: str) -> bool:
    """Delete a saved backtest. Returns True if it existed."""
    db = await get_db()
    try:
        cursor = await db.execute("DELETE FROM backtests WHERE id = ?", (bt_id,))
        await db.commit()
        return cursor.rowcount > 0
    finally:
        await db.close()


async def save_portfolio(spec_json: str, name: str) -> str:
    """Save a portfolio configuration. Returns the generated ID."""
    p_id = str(uuid.uuid4())[:8]
    now = datetime.utcnow().isoformat()
    db = await get_db()
    try:
        await db.execute(
            "INSERT INTO portfolios (id, created_at, name, spec_json) VALUES (?, ?, ?, ?)",
            (p_id, now, name, spec_json),
        )
        await db.commit()
    finally:
        await db.close()
    return p_id


async def list_portfolios(limit: int = 50) -> list[dict]:
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, created_at, name FROM portfolios ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        rows = await cursor.fetchall()
        return [{"id": row["id"], "created_at": row["created_at"], "name": row["name"]} for row in rows]
    finally:
        await db.close()


async def get_portfolio(p_id: str) -> dict | None:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM portfolios WHERE id = ?", (p_id,))
        row = await cursor.fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "created_at": row["created_at"],
            "name": row["name"],
            "spec": json.loads(row["spec_json"]),
        }
    finally:
        await db.close()


async def delete_portfolio(p_id: str) -> bool:
    db = await get_db()
    try:
        cursor = await db.execute("DELETE FROM portfolios WHERE id = ?", (p_id,))
        await db.commit()
        return cursor.rowcount > 0
    finally:
        await db.close()
