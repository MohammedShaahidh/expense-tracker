"""Automated tests for Strawberry GraphQL queries, mutations, and DB isolation."""

from fastapi.testclient import TestClient



def test_graphql_delete_expense_success_and_missing_error(client: TestClient) -> None:
    food = client.post("/categories", json={"name": "Food"}).json()
    exp = client.post(
        "/expenses",
        json={
            "amount": "22.00",
            "description": "Snack",
            "spent_on": "2026-03-11",
            "category_id": food["id"],
        },
    ).json()

    del_ok = client.post(
        "/graphql",
        json={"query": f"mutation {{ deleteExpense(id: {exp['id']}) }}"},
    )
    assert del_ok.status_code == 200
    assert del_ok.json().get("errors") is None
    assert del_ok.json()["data"] == {"deleteExpense": True}

    del_missing = client.post(
        "/graphql",
        json={"query": "mutation { deleteExpense(id: 9999) }"},
    )
    assert del_missing.status_code == 200
    missing_payload = del_missing.json()
    assert missing_payload.get("errors")
    assert "not found" in missing_payload["errors"][0]["message"].lower()
