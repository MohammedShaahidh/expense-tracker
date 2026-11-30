from fastapi.testclient import TestClient

def test_create_ctegory_success(client: TestClient) -> None:
    response = client.post("/categories", json={"name": "Food"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Food"
    assert isinstance(data["id"], int)

def create_duplicate_category_returns_400(client: TestClient) -> None:
    # First, create a category
    response = client.post("/categories", json={"name": "Utilities"})
    assert response.status_code == 201

    # Attempt to create a duplicate category
    response = client.post("/categories", json={"name": "Utilities"})
    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "Category with this name already exists"

def create_blank_category_returns_422(client: TestClient) -> None:
    response = client.post("/categories", json={"name": ""})
    assert response.status_code == 422



def test_list_and_get_category(client: TestClient) -> None:
    # Create a category
    response = client.post("/categories", json={"name": "Transport"})
    assert response.status_code == 201
    category_id = response.json()["id"]

    # List categories and check if the new category is present
    response = client.get("/categories")
    assert response.status_code == 200
    categories = response.json()
    assert any(cat["id"] == category_id and cat["name"] == "Transport" for cat in categories)

    # Get the specific category by ID
    response = client.get(f"/categories/{category_id}")
    assert response.status_code == 200


def test_get_missing_category_returns_404(client: TestClient) -> None:
    response = client.get("/categories/9999")
    assert response.status_code == 404


def test_delete_empty_category_returns_204(client: TestClient) -> None:
    created = client.post("/categories", json={"name": "Temporary"}).json()

    delete_resp = client.delete(f"/categories/{created['id']}")
    assert delete_resp.status_code == 204
    assert delete_resp.text == ""

    get_resp = client.get(f"/categories/{created['id']}")
    assert get_resp.status_code == 404

