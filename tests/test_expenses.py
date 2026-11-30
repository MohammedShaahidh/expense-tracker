"""Automated tests for Expense REST endpoints and filtering."""

from fastapi.testclient import TestClient


def _create_category(client: TestClient, name: str) -> int:
    response = client.post("/categories", json={"name": name})
    assert response.status_code == 201
    return response.json()["id"]


def test_create_and_read_expense_includes_category(client: TestClient) -> None:
    food_id = _create_category(client, "Food")

    create_resp = client.post(
        "/expenses",
        json={
            "amount": "125.50",
            "description": "  Lunch  ",
            "spent_on": "2026-03-12",
            "category_id": food_id,
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["amount"] == "125.50"
    assert created["description"] == "Lunch"
    assert created["spent_on"] == "2026-03-12"
    assert created["category_id"] == food_id
    assert created["category"] == {"id": food_id, "name": "Food"}

    read_resp = client.get(f"/expenses/{created['id']}")
    assert read_resp.status_code == 200
    assert read_resp.json() == created


def test_filter_expenses_by_category_date_and_combined(client: TestClient) -> None:
    food_id = _create_category(client, "Food")
    transport_id = _create_category(client, "Transport")

    march_food = client.post(
        "/expenses",
        json={
            "amount": "25.00",
            "description": "Groceries",
            "spent_on": "2026-03-01",
            "category_id": food_id,
        },
    ).json()
    april_food = client.post(
        "/expenses",
        json={
            "amount": "30.00",
            "description": "Dinner",
            "spent_on": "2026-04-05",
            "category_id": food_id,
        },
    ).json()
    march_transport = client.post(
        "/expenses",
        json={
            "amount": "45.00",
            "description": "Metro pass",
            "spent_on": "2026-03-31",
            "category_id": transport_id,
        },
    ).json()

    # Category-only filter
    by_cat = client.get(f"/expenses?category_id={food_id}")
    assert by_cat.status_code == 200
    assert {item["id"] for item in by_cat.json()} == {march_food["id"], april_food["id"]}

    # Inclusive date-range filter
    by_dates = client.get("/expenses?from_date=2026-03-01&to_date=2026-03-31")
    assert by_dates.status_code == 200
    assert {item["id"] for item in by_dates.json()} == {
        march_food["id"],
        march_transport["id"],
    }

    # Combined category + date filter
    combined = client.get(
        f"/expenses?category_id={food_id}&from_date=2026-03-01&to_date=2026-03-31"
    )
    assert combined.status_code == 200
    assert [item["id"] for item in combined.json()] == [march_food["id"]]




def test_missing_expense_returns_404(client: TestClient) -> None:
    response = client.get("/expenses/9999")
    assert response.status_code == 404


def test_update_and_delete_expense(client: TestClient) -> None:
    food_id = _create_category(client, "Food")
    fun_id = _create_category(client, "Fun")

    created = client.post(
        "/expenses",
        json={
            "amount": "20.00",
            "description": "Coffee",
            "spent_on": "2026-03-10",
            "category_id": food_id,
        },
    ).json()

    updated = client.put(
        f"/expenses/{created['id']}",
        json={
            "amount": "35.50",
            "description": "Concert snack",
            "spent_on": "2026-03-15",
            "category_id": fun_id,
        },
    )
    assert updated.status_code == 200
    assert updated.json()["amount"] == "35.50"
    assert updated.json()["category"] == {"id": fun_id, "name": "Fun"}

    deleted = client.delete(f"/expenses/{created['id']}")
    assert deleted.status_code == 204
    assert deleted.text == ""

    assert client.get(f"/expenses/{created['id']}").status_code == 404
    assert client.delete(f"/expenses/{created['id']}").status_code == 404
