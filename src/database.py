"""
DuckDB setup + sample data seeding.
"""
import duckdb
import pandas as pd
import os
from pathlib import Path

_DEFAULT_DB_PATH = Path(__file__).parent.parent / "data" / "analytics.duckdb"
DB_PATH = Path(os.getenv("DUCKDB_PATH", str(_DEFAULT_DB_PATH)))


def get_conn() -> duckdb.DuckDBPyConnection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_PATH))


def seed_sample_data():
    conn = get_conn()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY,
            date DATE,
            product VARCHAR,
            category VARCHAR,
            region VARCHAR,
            quantity INTEGER,
            unit_price DECIMAL(10,2),
            revenue DECIMAL(12,2)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name VARCHAR,
            email VARCHAR,
            region VARCHAR,
            signup_date DATE,
            tier VARCHAR
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name VARCHAR,
            category VARCHAR,
            unit_cost DECIMAL(10,2),
            unit_price DECIMAL(10,2)
        )
    """)

    row_count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    if row_count > 0:
        conn.close()
        return

    conn.execute("""
        INSERT INTO products VALUES
        (1, 'Laptop Pro', 'Electronics', 800.00, 1299.99),
        (2, 'Wireless Mouse', 'Electronics', 12.00, 29.99),
        (3, 'Standing Desk', 'Furniture', 200.00, 449.99),
        (4, 'Office Chair', 'Furniture', 150.00, 349.99),
        (5, 'USB-C Hub', 'Electronics', 20.00, 59.99),
        (6, 'Notebook', 'Stationery', 2.00, 8.99),
        (7, 'Pen Set', 'Stationery', 1.50, 6.99),
        (8, 'Monitor 27"', 'Electronics', 250.00, 499.99)
    """)

    conn.execute("""
        INSERT INTO customers VALUES
        (1, 'Alice Chen', 'alice@example.com', 'West', '2023-01-15', 'Gold'),
        (2, 'Bob Smith', 'bob@example.com', 'East', '2023-03-22', 'Silver'),
        (3, 'Carol White', 'carol@example.com', 'South', '2022-11-05', 'Gold'),
        (4, 'Dan Brown', 'dan@example.com', 'North', '2024-01-10', 'Bronze'),
        (5, 'Eve Davis', 'eve@example.com', 'West', '2023-07-18', 'Gold')
    """)

    conn.execute("""
        INSERT INTO sales VALUES
        (1, '2024-01-05', 'Laptop Pro', 'Electronics', 'West', 5, 1299.99, 6499.95),
        (2, '2024-01-12', 'Wireless Mouse', 'Electronics', 'East', 20, 29.99, 599.80),
        (3, '2024-02-03', 'Standing Desk', 'Furniture', 'South', 3, 449.99, 1349.97),
        (4, '2024-02-14', 'Office Chair', 'Furniture', 'North', 8, 349.99, 2799.92),
        (5, '2024-03-01', 'USB-C Hub', 'Electronics', 'West', 15, 59.99, 899.85),
        (6, '2024-03-15', 'Laptop Pro', 'Electronics', 'East', 3, 1299.99, 3899.97),
        (7, '2024-04-02', 'Notebook', 'Stationery', 'South', 50, 8.99, 449.50),
        (8, '2024-04-20', 'Pen Set', 'Stationery', 'West', 30, 6.99, 209.70),
        (9, '2024-05-10', 'Monitor 27"', 'Electronics', 'North', 4, 499.99, 1999.96),
        (10, '2024-05-25', 'Standing Desk', 'Furniture', 'East', 2, 449.99, 899.98),
        (11, '2024-06-08', 'Laptop Pro', 'Electronics', 'South', 7, 1299.99, 9099.93),
        (12, '2024-06-22', 'Wireless Mouse', 'Electronics', 'West', 12, 29.99, 359.88),
        (13, '2024-07-04', 'Office Chair', 'Furniture', 'East', 5, 349.99, 1749.95),
        (14, '2024-07-19', 'USB-C Hub', 'Electronics', 'North', 25, 59.99, 1499.75),
        (15, '2024-08-05', 'Notebook', 'Stationery', 'West', 100, 8.99, 899.00),
        (16, '2024-08-20', 'Monitor 27"', 'Electronics', 'South', 6, 499.99, 2999.94),
        (17, '2024-09-10', 'Pen Set', 'Stationery', 'East', 40, 6.99, 279.60),
        (18, '2024-09-25', 'Laptop Pro', 'Electronics', 'West', 2, 1299.99, 2599.98),
        (19, '2024-10-12', 'Standing Desk', 'Furniture', 'North', 4, 449.99, 1799.96),
        (20, '2024-11-28', 'Wireless Mouse', 'Electronics', 'South', 35, 29.99, 1049.65)
    """)

    conn.close()


def get_schema() -> str:
    conn = get_conn()
    try:
        tables = conn.execute("SHOW TABLES").fetchall()
        schema_parts = []
        for (table_name,) in tables:
            cols = conn.execute(f"DESCRIBE {table_name}").fetchall()
            col_defs = ", ".join(f"{c[0]} {c[1]}" for c in cols)
            schema_parts.append(f"Table: {table_name}({col_defs})")
        return "\n".join(schema_parts)
    finally:
        conn.close()


def run_query(sql: str) -> pd.DataFrame:
    conn = get_conn()
    try:
        return conn.execute(sql).df()
    finally:
        conn.close()
