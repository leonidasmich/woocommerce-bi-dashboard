import sqlite3
import pandas as pd
import json

DB_PATH = "store.db"

def get_df(query, params=None):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(query, conn, params=params or [])
    conn.close()
    return df

def date_filter_sql(start_date=None, end_date=None, column="date_created"):
    """Builds WHERE clause for optional date filtering."""
    conditions = []
    params = []
    if start_date:
        conditions.append(f"{column} >= ?")
        params.append(start_date)
    if end_date:
        conditions.append(f"{column} <= ?")
        params.append(end_date)
    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    return where_clause, params

# ======================
# 🔹 Core Sales KPIs
# ======================
def total_revenue(start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date)
    q = f"SELECT SUM(total) as revenue FROM orders {where}"
    return get_df(q, params)["revenue"][0] or 0

def total_orders(start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date)
    q = f"SELECT COUNT(*) as orders FROM orders {where}"
    return get_df(q, params)["orders"][0] or 0

def average_order_value(start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date)
    q = f"SELECT AVG(total) as aov FROM orders {where}"
    return get_df(q, params)["aov"][0] or 0

def revenue_per_month(start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date)
    q = f"""
    SELECT strftime('%Y-%m', date_created) as month, SUM(total) as revenue, COUNT(*) as orders
    FROM orders
    {where}
    GROUP BY month ORDER BY month
    """
    return get_df(q, params)

def revenue_growth(start_date=None, end_date=None):
    df = revenue_per_month(start_date, end_date)
    if not df.empty:
        df["growth_pct"] = df["revenue"].pct_change() * 100
    return df

# ======================
# 🔹 Customer KPIs
# ======================
def total_customers(start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date, column="last_order")
    q = f"SELECT COUNT(*) as customers FROM customers {where}"
    return get_df(q, params)["customers"][0] or 0

def repeat_purchase_rate(start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date, column="last_order")

    q1 = f"SELECT COUNT(*) as repeaters FROM customers {where} AND num_orders > 1" if where else \
         "SELECT COUNT(*) as repeaters FROM customers WHERE num_orders > 1"

    q2 = f"SELECT COUNT(*) as total FROM customers {where}" if where else \
         "SELECT COUNT(*) as total FROM customers"

    repeaters = get_df(q1, params)["repeaters"][0] or 0
    total = get_df(q2, params)["total"][0] or 0

    return repeaters / total if total > 0 else 0


def top_customers(limit=10, start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date, column="last_order")
    q = f"""
    SELECT name, email, num_orders, total_spent, aov, products
    FROM customers
    {where}
    ORDER BY total_spent DESC
    LIMIT {limit}
    """
    df = get_df(q, params)
    if not df.empty:
        df["products"] = df["products"].apply(lambda x: json.loads(x) if x else [])
    return df

def churned_customers(months=6):
    q = f"""
    SELECT name, email, last_order, total_spent, num_orders
    FROM customers
    WHERE julianday('now') - julianday(last_order) > {months * 30}
    ORDER BY last_order ASC
    """
    return get_df(q)

def segment_customers(start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date, column="last_order")
    q = f"""
    SELECT name, email, num_orders, total_spent,
    CASE
        WHEN total_spent >= (SELECT MAX(total_spent)*0.9 FROM customers) THEN 'VIP'
        WHEN num_orders > 1 THEN 'Regular'
        ELSE 'One-timer'
    END as segment
    FROM customers
    {where}
    """
    return get_df(q, params)

# ======================
# 🔹 Product KPIs
# ======================
def best_selling_products(limit=10, start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date, column="o.date_created")
    q = f"""
    SELECT oi.product_name as name,
           SUM(oi.quantity) as quantity,
           SUM(oi.subtotal) as revenue
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.id
    {where}
    GROUP BY oi.product_name
    ORDER BY revenue DESC
    LIMIT {limit}
    """
    return get_df(q, params)

def low_stock_products(threshold=5):
    q = f"""
    SELECT name, stock_quantity
    FROM products
    WHERE stock_quantity IS NOT NULL AND stock_quantity < {threshold}
    ORDER BY stock_quantity ASC
    """
    return get_df(q)

# ======================
# 🔹 Advanced KPIs
# ======================
def customer_cohorts():
    """
    Cohort analysis: first purchase month vs active months
    """
    q = """
    SELECT 
        strftime('%Y-%m', first_order) as cohort_month,
        strftime('%Y-%m', last_order) as active_month,
        COUNT(*) as customers
    FROM customers
    GROUP BY cohort_month, active_month
    ORDER BY cohort_month, active_month
    """
    return get_df(q)

def rfm_scores():
    """
    RFM Analysis: Recency, Frequency, Monetary
    """
    q = """
    SELECT 
        name, email, 
        julianday('now') - julianday(last_order) as recency,
        num_orders as frequency,
        total_spent as monetary
    FROM customers
    """
    df = get_df(q)
    if df.empty:
        return df

    # Score each dimension into 1–5 buckets
    df["R"] = pd.qcut(df["recency"], 5, labels=[5,4,3,2,1]).astype(int)
    df["F"] = pd.qcut(df["frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    df["M"] = pd.qcut(df["monetary"], 5, labels=[1,2,3,4,5]).astype(int)

    df["RFM_Score"] = df["R"].astype(str) + df["F"].astype(str) + df["M"].astype(str)
    return df

def product_affinity():
    """
    Simple affinity: which products are most often bought by the same customer.
    """
    q = """
    SELECT products
    FROM customers
    """
    df = get_df(q)
    if df.empty:
        return pd.DataFrame()

    pairs = {}
    for row in df["products"]:
        prods = json.loads(row) if row else []
        for i in range(len(prods)):
            for j in range(i+1, len(prods)):
                pair = tuple(sorted([prods[i], prods[j]]))
                pairs[pair] = pairs.get(pair, 0) + 1

    result = pd.DataFrame(
        [{"pair": p, "count": c} for p, c in pairs.items()]
    ).sort_values("count", ascending=False)

    return result

def revenue_per_category(limit=10, start_date=None, end_date=None):
    where, params = date_filter_sql(start_date, end_date, column="o.date_created")
    q = f"""
    SELECT oi.categories, SUM(oi.quantity) as quantity, SUM(oi.subtotal) as revenue
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.id
    {where}
    GROUP BY oi.categories
    ORDER BY revenue DESC
    LIMIT {limit}
    """
    return get_df(q, params)
