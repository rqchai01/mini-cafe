from datetime import datetime
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# 10 fixed products
PRODUCTS = [
    {"id": 1, "name": "Americano", "price": 12.00},
    {"id": 2, "name": "Cafe Latte", "price": 15.00},
    {"id": 3, "name": "Matcha Latte", "price": 16.00},
    {"id": 4, "name": "Croissant", "price": 9.50},
    {"id": 5, "name": "Wheat Sandwich", "price": 14.00},
    {"id": 6, "name": "Blueberry Muffin", "price": 11.00},
    {"id": 7, "name": "Tiramisu", "price": 18.00},
    {"id": 8, "name": "Lemon Iced Tea", "price": 10.00},
    {"id": 9, "name": "Sparkling Water", "price": 8.00},
    {"id": 10, "name": "Choco Cookie", "price": 7.50},
]

# In-memory order storage
ORDERS = []
next_order_id = 1


@app.route("/")
def index():
  return render_template("index.html", products=PRODUCTS, orders=ORDERS)


@app.route("/api/checkout", methods=["POST"])
def checkout():
  global next_order_id
  data = request.get_json()
  cart_items = data.get("items", [])

  if not cart_items:
    return jsonify({"error": "Your cart is empty"}), 400

  product_map = {p["id"]: p for p in PRODUCTS}
  order_items = []
  total = 0.0

  for item in cart_items:
    pid = item.get("id")
    qty = int(item.get("qty", 0))
    if pid in product_map and qty > 0:
      prod = product_map[pid]
      subtotal = round(prod["price"] * qty, 2)
      order_items.append({
          "name": prod["name"],
          "price": prod["price"],
          "qty": qty,
          "subtotal": subtotal,
      })
      total += subtotal

  if not order_items:
    return jsonify({"error": "No valid items found"}), 400

  order = {
      "id": next_order_id,
      "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
      "items": order_items,
      "total": round(total, 2),
  }
  ORDERS.insert(0, order)  # Show latest order first
  next_order_id += 1

  return jsonify(order), 201


@app.route("/health")
def health():
  # Reserved for K8s liveness/readiness probes later
  return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
  # host='0.0.0.0' allows external access inside Docker later
  app.run(host="0.0.0.0", port=5000, debug=True)
