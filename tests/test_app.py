from simple_app import app
import simple_app


def setup_function():
  """每次运行测试前重置内存订单状态，避免用例之间互相污染。"""
  simple_app.ORDERS.clear()
  simple_app.next_order_id = 1


def test_index_page_renders_products_and_empty_state():
  client = app.test_client()
  res = client.get("/")
  assert res.status_code == 200
  assert b"Mini Cafe" in res.data
  assert b"Americano" in res.data
  assert b"No orders yet." in res.data


def test_health_endpoint():
  client = app.test_client()
  res = client.get("/health")
  assert res.status_code == 200
  assert res.get_json() == {"status": "ok"}


def test_checkout_single_item():
  client = app.test_client()
  res = client.post("/api/checkout", json={"items": [{"id": 1, "qty": 2}]})
  assert res.status_code == 201
  data = res.get_json()
  assert data["id"] == 1
  assert data["total"] == 24.0
  assert len(data["items"]) == 1
  assert data["items"][0]["name"] == "Americano"
  assert data["items"][0]["subtotal"] == 24.0


def test_checkout_multiple_items_calculates_total():
  client = app.test_client()
  res = client.post(
      "/api/checkout",
      json={
          "items": [
              {"id": 1, "qty": 1},  # 12.00
              {"id": 4, "qty": 2},  # 9.50 * 2 = 19.00
          ]
      },
  )
  assert res.status_code == 201
  data = res.get_json()
  assert data["total"] == 31.0
  assert len(data["items"]) == 2


def test_checkout_empty_cart_returns_400():
  client = app.test_client()
  res = client.post("/api/checkout", json={"items": []})
  assert res.status_code == 400
  assert "error" in res.get_json()


def test_checkout_invalid_product_or_zero_qty_returns_400():
  client = app.test_client()
  res = client.post(
      "/api/checkout",
      json={
          "items": [
              {"id": 999, "qty": 1},
              {"id": 2, "qty": 0},
          ]
      },
  )
  assert res.status_code == 400
  assert "error" in res.get_json()
