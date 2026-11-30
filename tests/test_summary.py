"""Automated tests for the monthly summary REST endpoint."""

from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Category, Expense



def test_monthly_summary_empty_month(client: TestClient) -> None:
    response = client.get("/summary?month=2026-01")
    assert response.status_code == 200
    assert response.json() == {
        "month": "2026-01",
        "total": "0.00",
        "breakdown": [],
    }


def test_monthly_summary_missing_or_invalid_month_returns_400(
    client: TestClient,
) -> None:
    for query in ["", "?month=", "?month=2026-3", "?month=2026-13", "?month=march"]:
        response = client.get(f"/summary{query}")
        assert response.status_code == 400
        assert "detail" in response.json()
