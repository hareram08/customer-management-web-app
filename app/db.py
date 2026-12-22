"""SQLite storage for the customer app.

The database is a single file (data/customers.db). On first run it is created
and filled from data/customers_data.xlsx, so no database server is needed.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "customers_data.xlsx"
DB_PATH = Path(os.getenv("CUSTOMERS_DB", BASE_DIR / "data" / "customers.db"))

# Column name -> SQLite type. Only these columns can be written.
COLUMNS: Dict[str, str] = {
    "CustomerID": "TEXT",
    "FirstName": "TEXT",
    "LastName": "TEXT",
    "Gender": "TEXT",
    "Age": "INTEGER",
    "Email": "TEXT",
    "Phone": "TEXT",
    "City": "TEXT",
    "State": "TEXT",
    "Country": "TEXT",
    "JoinDate": "TEXT",
    "Segment": "TEXT",
    "Orders": "INTEGER",
    "TotalSpend": "REAL",
    "Satisfaction": "INTEGER",
}


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _clean(data: Dict[str, Any]) -> Dict[str, Any]:
    """Keep known columns only and convert values to the column's type."""
    out: Dict[str, Any] = {}
    for key, value in data.items():
        if key not in COLUMNS:
            continue
        if value is None or (isinstance(value, float) and pd.isna(value)) or str(value).strip() == "":
            out[key] = None
            continue
        kind = COLUMNS[key]
        try:
            if kind == "INTEGER":
                out[key] = int(float(value))
            elif kind == "REAL":
                out[key] = float(value)
            else:
                out[key] = str(value).strip()
        except (TypeError, ValueError):
            raise ValueError(f"{key} must be a number, got {value!r}")
    return out


def init_db() -> None:
    """Create the table if needed and load the Excel data when it is empty."""
    cols_sql = ", ".join(f"[{name}] {kind}" for name, kind in COLUMNS.items())
    with _connect() as conn:
        conn.execute(f"CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY AUTOINCREMENT, {cols_sql})")
        count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        if count == 0 and DATA_FILE.exists():
            df = pd.read_excel(DATA_FILE)
            df.columns = [str(c).strip().replace(" ", "_") for c in df.columns]
            for record in df.to_dict(orient="records"):
                row = _clean(record)
                if row:
                    _insert(conn, row)


def _insert(conn: sqlite3.Connection, row: Dict[str, Any]) -> int:
    cols = ", ".join(f"[{c}]" for c in row)
    marks = ", ".join("?" for _ in row)
    cur = conn.execute(f"INSERT INTO customers ({cols}) VALUES ({marks})", list(row.values()))
    return int(cur.lastrowid)


def list_customers() -> pd.DataFrame:
    with _connect() as conn:
        return pd.read_sql_query("SELECT * FROM customers ORDER BY id", conn)


def get_customer(customer_id: int) -> Optional[Dict[str, Any]]:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
        return dict(row) if row else None


def add_customer(data: Dict[str, Any]) -> int:
    row = _clean(data)
    if not row:
        raise ValueError("No valid customer fields given.")
    with _connect() as conn:
        return _insert(conn, row)


def update_customer(customer_id: int, data: Dict[str, Any]) -> bool:
    row = _clean(data)
    if not row:
        return False
    sets = ", ".join(f"[{c}] = ?" for c in row)
    with _connect() as conn:
        cur = conn.execute(f"UPDATE customers SET {sets} WHERE id = ?", [*row.values(), customer_id])
        return cur.rowcount > 0


def delete_customer(customer_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
        return cur.rowcount > 0


def run_read_only_query(sql: str) -> pd.DataFrame:
    """Run one SQL query on a read-only connection (SELECT works, changes fail)."""
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        cur = conn.execute(sql)
        columns = [d[0] for d in cur.description] if cur.description else []
        return pd.DataFrame(cur.fetchall(), columns=columns)
    finally:
        conn.close()
