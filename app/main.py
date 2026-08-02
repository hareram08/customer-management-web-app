import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import pyodbc
from fastapi import FastAPI
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "customers_data.xlsx"
DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_PORT = os.getenv("DB_PORT", "1433")
DB_USER = os.getenv("DB_USER", "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "hareram@123")
DB_NAME = os.getenv("DB_NAME", "customers")

app = FastAPI(title="Customer CRUD API")


def get_master_conn() -> pyodbc.Connection:
    conn_str = (
        f"DRIVER={{SQL Server}};"
        f"SERVER={DB_SERVER},{DB_PORT};"
        f"UID={DB_USER};"
        f"PWD={DB_PASSWORD};"
        f"TrustServerCertificate=yes;"
    )
    conn = pyodbc.connect(conn_str)
    conn.autocommit = True
    return conn


def get_db_conn() -> pyodbc.Connection:
    conn = get_master_conn()
    conn.cursor().execute(f"USE [{DB_NAME}]")
    return conn


def init_db() -> None:
    master = get_master_conn()
    try:
        cursor = master.cursor()
        cursor.execute("SELECT 1 FROM sys.databases WHERE name = ?", (DB_NAME,))
        exists = cursor.fetchone()
        if not exists:
            cursor.execute(f"CREATE DATABASE [{DB_NAME}]")

        db_conn = get_db_conn()
        try:
            db_cursor = db_conn.cursor()
            db_cursor.execute("SELECT 1 FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'customers'")
            table_exists = db_cursor.fetchone()
            if not table_exists:
                df = pd.read_excel(DATA_FILE)
                columns = [str(col).strip().replace(" ", "_") for col in df.columns]
                create_columns = ["[id] INT IDENTITY(1,1) PRIMARY KEY"] + [f"[{name}] NVARCHAR(255) NULL" for name in columns]
                create_sql = f"CREATE TABLE [dbo].[customers] ({', '.join(create_columns)})"
                db_cursor.execute(create_sql)

                for _, row in df.iterrows():
                    values = []
                    for value in row.tolist():
                        values.append(None if pd.isna(value) else str(value))
                    placeholders = ", ".join(["?" for _ in range(len(values))])
                    cols = ", ".join([f"[{c}]" for c in columns])
                    db_cursor.execute(f"INSERT INTO [dbo].[customers] ({cols}) VALUES ({placeholders})", values)
                db_conn.commit()
            else:
                # Check if table is empty and reload data if so
                db_cursor.execute("SELECT COUNT(*) FROM [dbo].[customers]")
                count = db_cursor.fetchone()[0]
                if count == 0:
                    df = pd.read_excel(DATA_FILE)
                    columns = [str(col).strip().replace(" ", "_") for col in df.columns]
                    for _, row in df.iterrows():
                        values = []
                        for value in row.tolist():
                            values.append(None if pd.isna(value) else str(value))
                        placeholders = ", ".join(["?" for _ in range(len(values))])
                        cols = ", ".join([f"[{c}]" for c in columns])
                        db_cursor.execute(f"INSERT INTO [dbo].[customers] ({cols}) VALUES ({placeholders})", values)
                    db_conn.commit()
        finally:
            db_conn.close()
    finally:
        master.close()


class CustomerCreate(BaseModel):
    data: Dict[str, Any]


class CustomerRead(BaseModel):
    id: Optional[int] = None
    data: Dict[str, Any]


@app.on_event("startup")
def startup_event() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/customers", response_model=List[CustomerRead])
def list_customers() -> List[CustomerRead]:
    conn = get_db_conn()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM [dbo].[customers]")
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        result = []
        for row in rows:
            payload = {col: row[idx] for idx, col in enumerate(columns) if col != "id"}
            result.append(CustomerRead(id=row[0] if columns else None, data=payload))
        return result
    finally:
        conn.close()


@app.post("/customers", response_model=CustomerRead)
def create_customer(payload: CustomerCreate) -> CustomerRead:
    conn = get_db_conn()
    try:
        cursor = conn.cursor()
        columns = list(payload.data.keys())
        values = [payload.data[col] for col in columns]
        placeholders = ", ".join(["?" for _ in range(len(values))])
        cols = ", ".join([f"[{c}]" for c in columns])
        cursor.execute(f"INSERT INTO [dbo].[customers] ({cols}) VALUES ({placeholders})", values)
        conn.commit()
        return CustomerRead(data=payload.data)
    finally:
        conn.close()


@app.put("/customers/{customer_id}", response_model=CustomerRead)
def update_customer(customer_id: int, payload: CustomerCreate) -> CustomerRead:
    conn = get_db_conn()
    try:
        cursor = conn.cursor()
        set_clause = ", ".join([f"[{col}] = ?" for col in payload.data.keys()])
        values = list(payload.data.values()) + [customer_id]
        cursor.execute(f"UPDATE [dbo].[customers] SET {set_clause} WHERE [id] = ?", values)
        conn.commit()
        return CustomerRead(data=payload.data)
    finally:
        conn.close()


@app.delete("/customers/{customer_id}")
def delete_customer(customer_id: int) -> dict:
    conn = get_db_conn()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM [dbo].[customers] WHERE [id] = ?", customer_id)
        conn.commit()
        return {"deleted": True, "customer_id": customer_id}
    finally:
        conn.close()
