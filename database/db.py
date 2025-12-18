from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Optional


def connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: str | Path, schema_path: str | Path) -> None:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with connect(db_path) as conn:
        schema_sql = Path(schema_path).read_text(encoding="utf-8")
        conn.executescript(schema_sql)


def insert_document(conn: sqlite3.Connection, *, text: str, source_file: Optional[str], source_row: Optional[int]) -> int:
    cur = conn.execute(
        "INSERT INTO documents (source_file, source_row, text) VALUES (?, ?, ?)",
        (source_file, source_row, text),
    )
    return int(cur.lastrowid)


def insert_sentiment(
    conn: sqlite3.Connection,
    *,
    document_id: int,
    score: float,
    label: str,
    analyzer: str,
) -> int:
    cur = conn.execute(
        "INSERT INTO sentiments (document_id, score, label, analyzer) VALUES (?, ?, ?, ?)",
        (document_id, float(score), str(label), str(analyzer)),
    )
    return int(cur.lastrowid)


def fetch_recent(conn: sqlite3.Connection, limit: int = 50) -> list[sqlite3.Row]:
    cur = conn.execute(
        """
        SELECT d.id AS document_id, d.text, d.source_file, d.source_row,
               s.score, s.label, s.analyzer, s.created_at
        FROM sentiments s
        JOIN documents d ON d.id = s.document_id
        ORDER BY s.id DESC
        LIMIT ?
        """,
        (int(limit),),
    )
    return list(cur.fetchall())


def upsert_batch(
    conn: sqlite3.Connection,
    *,
    rows: Iterable[dict],
    analyzer: str,
) -> int:
    """
    Insert a batch of rows: each row should have:
      - text (str)
      - source_file (str|None)
      - source_row (int|None)
      - score (float)
      - label (str)
    """
    inserted = 0
    for r in rows:
        doc_id = insert_document(
            conn,
            text=str(r["text"]),
            source_file=r.get("source_file"),
            source_row=r.get("source_row"),
        )
        insert_sentiment(
            conn,
            document_id=doc_id,
            score=float(r["score"]),
            label=str(r["label"]),
            analyzer=analyzer,
        )
        inserted += 1
    return inserted


