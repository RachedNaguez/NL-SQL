"""Startup script: ensures sample data + users exist, then runs API server."""

import os
import subprocess
import sys

from nlsql.config import settings
from nlsql.auth import init_auth_db, get_auth_session, User, UserRole, hash_password
from nlsql.permissions import set_user_customer_id
from sqlalchemy import create_engine, text


USERS = [
    {"username": "admin", "password": "admin123", "role": UserRole.ADMIN, "customer_id": None},
    {"username": "alice", "password": "alice123", "role": UserRole.VIEWER, "customer_id": "1"},
    {"username": "bob", "password": "bob123", "role": UserRole.VIEWER, "customer_id": "2"},
    {"username": "analyst", "password": "analyst123", "role": UserRole.ANALYST, "customer_id": None},
    {"username": "editor", "password": "editor123", "role": UserRole.EDITOR, "customer_id": None},
]

SAMPLE_DATA_SQL = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT,
    city TEXT,
    country TEXT,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price REAL,
    stock INTEGER
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date TEXT,
    total REAL,
    status TEXT
);
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL
);
"""

SEED_CUSTOMERS = [
    (1, "Alice Martin", "alice@email.com", "Paris", "France", "2024-01-15"),
    (2, "Bob Smith", "bob@email.com", "London", "UK", "2024-02-20"),
    (3, "Carlos Ruiz", "carlos@email.com", "Madrid", "Spain", "2024-03-10"),
    (4, "Diana Chen", "diana@email.com", "Berlin", "Germany", "2024-04-05"),
    (5, "Eva Kowalski", "eva@email.com", "Warsaw", "Poland", "2024-05-12"),
    (6, "Frank Dubois", "frank@email.com", "Lyon", "France", "2024-06-01"),
    (7, "Grace Tanaka", "grace@email.com", "London", "UK", "2024-07-18"),
    (8, "Hassan Ali", "hassan@email.com", "Paris", "France", "2024-08-22"),
]

SEED_PRODUCTS = [
    (1, "Laptop Pro", "Electronics", 1299.99, 50),
    (2, "Wireless Mouse", "Electronics", 29.99, 200),
    (3, "USB-C Cable", "Electronics", 12.99, 500),
    (4, "Standing Desk", "Furniture", 449.99, 30),
    (5, "Office Chair", "Furniture", 299.99, 45),
    (6, "Monitor 27in", "Electronics", 399.99, 80),
    (7, "Keyboard Mech", "Electronics", 89.99, 120),
    (8, "Desk Lamp", "Furniture", 39.99, 150),
]

SEED_ORDERS = [
    (1, 1, "2024-06-01", 1329.98, "delivered"),
    (2, 2, "2024-06-15", 449.99, "delivered"),
    (3, 1, "2024-07-03", 89.99, "delivered"),
    (4, 3, "2024-07-20", 1699.97, "shipped"),
    (5, 4, "2024-08-01", 299.99, "pending"),
    (6, 5, "2024-08-10", 539.98, "delivered"),
    (7, 2, "2024-08-15", 1299.99, "shipped"),
    (8, 6, "2024-09-01", 439.98, "delivered"),
    (9, 7, "2024-09-10", 89.99, "pending"),
    (10, 8, "2024-09-15", 1749.97, "delivered"),
]

SEED_ORDER_ITEMS = [
    (1, 1, 1, 1, 1299.99), (2, 1, 2, 1, 29.99),
    (3, 2, 4, 1, 449.99),
    (4, 3, 7, 1, 89.99),
    (5, 4, 1, 1, 1299.99), (6, 4, 5, 1, 299.99), (7, 4, 3, 1, 12.99), (8, 4, 2, 2, 29.99),
    (9, 5, 5, 1, 299.99),
    (10, 6, 6, 1, 399.99), (11, 6, 3, 2, 12.99), (12, 6, 8, 1, 39.99),
    (13, 7, 1, 1, 1299.99),
    (18, 8, 6, 1, 399.99), (19, 8, 8, 1, 39.99),
    (20, 9, 7, 1, 89.99),
    (21, 10, 1, 1, 1299.99), (22, 10, 5, 1, 299.99), (23, 10, 2, 5, 29.99),
]


def seed_sample_data():
    engine = create_engine(settings.database_url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='customers'"))
        if result.fetchone():
            print("  Sample data tables exist, skipping")
            return

        print("  Creating sample tables...")
        for stmt in SAMPLE_DATA_SQL.strip().split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(text(stmt))

        for row in SEED_CUSTOMERS:
            conn.execute(text("INSERT INTO customers VALUES (:a,:b,:c,:d,:e,:f)"),
                         {"a": row[0], "b": row[1], "c": row[2], "d": row[3], "e": row[4], "f": row[5]})
        for row in SEED_PRODUCTS:
            conn.execute(text("INSERT INTO products VALUES (:a,:b,:c,:d,:e)"),
                         {"a": row[0], "b": row[1], "c": row[2], "d": row[3], "e": row[4]})
        for row in SEED_ORDERS:
            conn.execute(text("INSERT INTO orders VALUES (:a,:b,:c,:d,:e)"),
                         {"a": row[0], "b": row[1], "c": row[2], "d": row[3], "e": row[4]})
        for row in SEED_ORDER_ITEMS:
            conn.execute(text("INSERT INTO order_items VALUES (:a,:b,:c,:d,:e)"),
                         {"a": row[0], "b": row[1], "c": row[2], "d": row[3], "e": row[4]})
        conn.commit()
        print("  Sample data seeded (8 customers, 8 products, 10 orders, 19 items)")


def seed_users():
    init_auth_db()
    db = get_auth_session()
    try:
        for u in USERS:
            existing = db.query(User).filter(User.username == u["username"]).first()
            if existing:
                continue
            import uuid

            user = User(
                id=str(uuid.uuid4()),
                username=u["username"],
                password_hash=hash_password(u["password"]),
                role=u["role"],
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            if u["customer_id"]:
                set_user_customer_id(user.id, u["customer_id"])
            print(f"  Created: {u['username']} (role={u['role']})")
    finally:
        db.close()


if __name__ == "__main__":
    print("Seeding sample data...")
    seed_sample_data()
    print("Seeding users...")
    seed_users()
    print("Starting API server...")

    port = os.environ.get("API_PORT", "8000")
    host = os.environ.get("API_HOST", "0.0.0.0")
    subprocess.run([
        sys.executable, "-m", "uvicorn",
        "nlsql.api:app",
        "--host", host,
        "--port", port,
    ])
