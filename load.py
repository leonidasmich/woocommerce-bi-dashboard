import sqlite3

def save_df(df, table_name, db_path="store.db"):
    if df.empty:
        print(f"⚠️ Skipping {table_name}, dataframe is empty.")
        return
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()
