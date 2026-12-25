"""FastAPI backend: REST endpoints for customer CRUD on the SQLite database.

Run locally with:  uvicorn app.main:app --reload --port 8000
API docs:          http://127.0.0.1:8000/docs
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

try:  # run as package (uvicorn app.main:app)
    from app import db
except ImportError:  # run from inside the app folder
    import db

app = FastAPI(title="Customer CRUD API")


class CustomerCreate(BaseModel):
    data: Dict[str, Any]


class CustomerRead(BaseModel):
    id: Optional[int] = None
    data: Dict[str, Any]


@app.on_event("startup")
def startup_event() -> None:
    db.init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/customers", response_model=List[CustomerRead])
def list_customers() -> List[CustomerRead]:
    df = db.list_customers()
    records = df.astype(object).where(df.notna(), None).to_dict(orient="records")
    return [CustomerRead(id=r.pop("id"), data=r) for r in records]


@app.get("/customers/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int) -> CustomerRead:
    record = db.get_customer(customer_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerRead(id=record.pop("id"), data=record)


@app.post("/customers", response_model=CustomerRead)
def create_customer(payload: CustomerCreate) -> CustomerRead:
    try:
        new_id = db.add_customer(payload.data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return CustomerRead(id=new_id, data=payload.data)


@app.put("/customers/{customer_id}", response_model=CustomerRead)
def update_customer(customer_id: int, payload: CustomerCreate) -> CustomerRead:
    try:
        found = db.update_customer(customer_id, payload.data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not found:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerRead(id=customer_id, data=payload.data)


@app.delete("/customers/{customer_id}")
def delete_customer(customer_id: int) -> dict:
    if not db.delete_customer(customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"deleted": True, "customer_id": customer_id}
