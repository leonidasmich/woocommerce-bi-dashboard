import json
import pandas as pd

def normalize_orders(raw_orders):
    rows = []
    for o in raw_orders:
        rows.append({
            "id": o["id"],
            "date_created": o["date_created"],
            "status": o["status"],
            "total": float(o["total"]),
            "customer_id": o["customer_id"],
            "billing_name": (o.get("billing", {}).get("first_name", "") + " " +
                             o.get("billing", {}).get("last_name", "")).strip(),
            "billing_email": o.get("billing", {}).get("email", "").lower().strip()
        })
    return pd.DataFrame(rows)

import pandas as pd

def normalize_order_items(raw_orders, products):
    # Create lookup dict: product_id → category string
    product_categories = {}
    for p in products:
        cats = [c["name"] for c in p.get("categories", [])]
        product_categories[p["id"]] = ", ".join(cats) if cats else "Uncategorized"

    rows = []
    for o in raw_orders:
        for item in o.get("line_items", []):
            pid = item["product_id"]
            rows.append({
                "order_id": o["id"],
                "product_id": pid,
                "product_name": item["name"],
                "quantity": item["quantity"],
                "subtotal": float(item["subtotal"]) if item.get("subtotal") else 0.0,
                "categories": product_categories.get(pid, "Uncategorized")
            })
    return pd.DataFrame(rows)

def normalize_products(raw_products):
    rows = []
    for p in raw_products:
        rows.append({
            "id": p["id"],
            "name": p["name"],
            "price": float(p["price"]) if p["price"] else 0.0,
            "stock_quantity": p.get("stock_quantity"),
            "status": p["status"]
        })
    return pd.DataFrame(rows)

def build_customers_from_orders(raw_orders):
    rows = []
    for o in raw_orders:
        billing = o.get("billing", {})
        name = (billing.get("first_name", "") + " " + billing.get("last_name", "")).strip()
        email = billing.get("email", "").lower().strip()

        key = (name.lower(), email)

        rows.append({
            "key": key,
            "name": name.title(),
            "email": email,
            "order_id": o["id"],
            "date_created": o["date_created"],
            "total": float(o["total"]),
            "products": [item["name"] for item in o.get("line_items", [])]
        })

    df = pd.DataFrame(rows)

    if df.empty:
        return pd.DataFrame()

    grouped = df.groupby("key").agg({
        "name": "last",
        "email": "last",
        "order_id": "count",
        "total": "sum",
        "date_created": ["min", "max"],
        "products": lambda x: list(set(sum(x, [])))
    })

    grouped.columns = ["name", "email", "num_orders", "total_spent", "first_order", "last_order", "products"]
    grouped = grouped.reset_index(drop=True)

    grouped["aov"] = grouped["total_spent"] / grouped["num_orders"]

    grouped["products"] = grouped["products"].apply(lambda x: json.dumps(x))

    return grouped
