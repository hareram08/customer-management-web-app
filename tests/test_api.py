from fastapi.testclient import TestClient

from app import db
from app.main import app


def test_get_customer_returns_not_found(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "customers.db")
    db.init_db()

    with TestClient(app) as client:
        response = client.get("/customers/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Customer not found"}


def test_get_customer_returns_record(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "customers.db")
    db.init_db()
    customer_id = db.add_customer({"FirstName": "Ada", "Email": "ada@example.com"})

    with TestClient(app) as client:
        response = client.get(f"/customers/{customer_id}")

    assert response.status_code == 200
    assert response.json()["id"] == customer_id
    assert response.json()["data"]["FirstName"] == "Ada"
