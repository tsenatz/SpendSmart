import pytest
import spendsmart.backend.app as api
from spendsmart.manager import ExpenseManager

@pytest.fixture
def client():
    api.manager = ExpenseManager()
    return api.app.test_client()

item = {"amount": 50, "category": "food", "date": "2026-12-22"}

def test_add_list_delete(client):
    r = client.post("/expenses", json=item)
    assert r.status_code == 201
    assert len(client.get("/expenses").get_json()) == 1
    url = f"/expenses/{r.get_json()['id']}"
    assert client.delete(url).status_code == 204
    assert client.delete(url).status_code == 404

def test_totals(client):
    client.post("/expenses", json=item)
    r = client.get("/summary?year=2026&month=12")
    assert r.get_json()["monthly_total"] == 50
    assert client.get("/categories/food/total").get_json()["total"] == 50

@pytest.mark.parametrize("change", [{"amount": -1}, {"date": "bad"}, {"category": ""}])
def test_bad_input(client, change):
    assert client.post("/expenses", json={**item, **change}).status_code == 400

def test_edit(client):
    new_id = client.post("/expenses", json=item).get_json()["id"]
    r = client.put(f"/expenses/{new_id}", json={"amount": 80})
    assert r.status_code == 200
    assert r.get_json()["amount"] == 80
    assert r.get_json()["category"] == "Food"  # unchanged
    assert client.put("/expenses/999", json={"amount": 1}).status_code == 404
