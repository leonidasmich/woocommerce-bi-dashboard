from transform import normalize_orders, normalize_products, build_customers_from_orders, normalize_order_items
from load import save_df
from extract import fetch_orders, fetch_products
from config import DB_PATH

def run_etl():
    print("Fetching orders...")
    orders = fetch_orders()
    print(f"Fetched {len(orders)} orders")

    print("Fetching products...")
    products = fetch_products()
    print(f"Fetched {len(products)} products")

    # Transform
    df_orders = normalize_orders(orders)
    df_products = normalize_products(products)
    df_customers = build_customers_from_orders(orders)
    df_order_items = normalize_order_items(orders, products)

    # Load
    save_df(df_orders, "orders", DB_PATH)
    save_df(df_products, "products", DB_PATH)
    save_df(df_customers, "customers", DB_PATH)
    save_df(df_order_items, "order_items", DB_PATH)

    print("ETL complete. Data saved in", DB_PATH)

if __name__ == "__main__":
    run_etl()
