import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from cofold_qc.schema import ConfidenceRecord

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS qc_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file TEXT NOT NULL,
    model TEXT NOT NULL,
    ptm REAL,
    iptm REAL,
    overall_score REAL,
    has_clash INTEGER,
    status TEXT NOT NULL,
    reasons TEXT NOT NULL,
    checked_at TEXT NOT NULL
);
"""


def init_db(db_path: str | Path) -> None:
    """Create the qc_runs table if it does not already exist."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(SCHEMA_SQL)
        conn.commit()


def save_records(db_path: str | Path, records: list[ConfidenceRecord]) -> int:
    """Insert a batch of evaluated QC records into SQLite."""
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = [
        (
            r.source_file,
            r.model,
            r.ptm,
            r.iptm,
            r.overall_score,
            None if r.has_clash is None else int(r.has_clash),
            r.status,
            "; ".join(r.reasons),
            now,
        )
        for r in records
    ]
    with sqlite3.connect(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO qc_runs (
                source_file, model, ptm, iptm, overall_score,
                has_clash, status, reasons, checked_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
    return len(rows)


def query_records(
    db_path: str | Path,
    status: Optional[str] = None,
    model: Optional[str] = None,
    min_iptm: Optional[float] = None,
) -> list[dict[str, Any]]:
    """Query saved QC runs ordered by highest ipTM first."""
    init_db(db_path)
    clauses: list[str] = []
    params: list[Any] = []

    if status:
        clauses.append("status = ?")
        params.append(status.upper())
    if model:
        clauses.append("model = ?")
        params.append(model.lower())
    if min_iptm is not None:
        clauses.append("iptm >= ?")
        params.append(min_iptm)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = f"""
        SELECT source_file, model, ptm, iptm, overall_score, has_clash, status, reasons, checked_at
        FROM qc_runs
        {where_sql}
        ORDER BY iptm DESC
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]
