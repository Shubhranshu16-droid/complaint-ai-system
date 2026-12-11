import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Dict, Generator, List, Optional

from app.config import settings


@contextmanager
def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Initialize SQLite schema and seed sample tickets if empty."""
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                language TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                department TEXT NOT NULL,
                summary TEXT NOT NULL,
                ai_mode TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open',
                similar_complaints TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]
        if count == 0:
            seed_records = [
                (
                    "Payment gateway timeout during checkout",
                    "I tried paying my monthly invoice twice using my credit card, and the payment gateway timed out both times, yet my bank statement shows a pending charge.",
                    "English",
                    "Billing & Payments",
                    "High",
                    "Finance & Billing Ops",
                    "Payment gateway timed out twice during invoice checkout while showing a pending charge.",
                    "baseline-rules",
                    "Open",
                    "[]",
                    datetime.now(timezone.utc).isoformat(),
                ),
                (
                    "Dashboard login loop and 502 server error",
                    "Since this morning our entire operations team gets a 502 Bad Gateway error when opening the analytics portal. Production workflows are blocked.",
                    "English",
                    "Technical & Outage",
                    "High",
                    "Tier-2 Engineering Support",
                    "Operations team encounters a 502 Bad Gateway error opening the analytics portal, blocking workflows.",
                    "baseline-rules",
                    "In Progress",
                    "[]",
                    datetime.now(timezone.utc).isoformat(),
                ),
                (
                    "Delayed courier delivery for order #8841",
                    "My replacement hardware kit was scheduled to arrive three days ago, but the tracking link has not updated since leaving the regional hub.",
                    "English",
                    "Delivery & Logistics",
                    "Medium",
                    "Supply Chain & Dispatch",
                    "Replacement hardware kit is three days late with stalled tracking at the regional hub.",
                    "baseline-rules",
                    "Open",
                    "[]",
                    datetime.now(timezone.utc).isoformat(),
                ),
            ]
            conn.executemany(
                """
                INSERT INTO complaints (
                    title, description, language, category, priority,
                    department, summary, ai_mode, status, similar_complaints, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                seed_records,
            )


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    item = dict(row)
    item["similar_complaints"] = json.loads(item.get("similar_complaints") or "[]")
    return item


def insert_complaint(record: Dict[str, Any]) -> Dict[str, Any]:
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO complaints (
                title, description, language, category, priority,
                department, summary, ai_mode, status, similar_complaints, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["title"],
                record["description"],
                record["language"],
                record["category"],
                record["priority"],
                record["department"],
                record["summary"],
                record["ai_mode"],
                record.get("status", "Open"),
                json.dumps(record.get("similar_complaints", [])),
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM complaints WHERE id = ?", (new_id,)).fetchone()
        return _row_to_dict(row)


def list_complaints() -> List[Dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM complaints ORDER BY id DESC").fetchall()
        return [_row_to_dict(r) for r in rows]


def update_complaint_status(complaint_id: int, new_status: str) -> Optional[Dict[str, Any]]:
    with get_db() as conn:
        conn.execute(
            "UPDATE complaints SET status = ? WHERE id = ?",
            (new_status, complaint_id),
        )
        row = conn.execute("SELECT * FROM complaints WHERE id = ?", (complaint_id,)).fetchone()
        return _row_to_dict(row) if row else None
