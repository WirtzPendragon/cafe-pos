import os
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP

import bcrypt
import pymysql
from dotenv import load_dotenv

load_dotenv()

TAX_RATE = Decimal("11.00")

TABLE_REVERSE = [
    "transaction_items", "transactions", "customers", "payment_methods", 
    "discounts", "products", "categories", "shifts", "users", "roles",
]


def connect():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port:int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "cafe_pos_db"),
        charset="utf8mb4",
    )


def hash_pw(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def money(x) -> Decimal:
        return Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def insert(cur, sql, params) -> int:
    cur.execute(sql, params)
    return cur.lastrowid


def reset(cur):
    fot t in TABLE_REVERSE:
    cur.execute(f"DELETE FROM {t}")
    cur.execute(f"ALTER TABLE {t} AUTO_INCREMENT = 1")


def seed(cur:
    today = date.today()
    yesterday = today - timedelta(days=1)

    # ---------------------------------------------------------- roles
    role = {}
    for name, desc in [
        ("Admin", "Mengelola user, produk, dan seluruh pengaturan"),
        ("kasir", "Melayani penjualan dan membuka/menutup shift"),
        ("Manager", "Melihat laporan dan memantau operasional"),
    ]:
        role[name] = insert(cur, "INSERT INTO roles (name, description) VALUES (%s,%s)", (name, desc))

    # ---------------------------------------------------------- users
    user = {}
    for username, pw, full, r in [
        ("admin", "admin123", "Administrator", "Admin"),
        ("manager", "manager123", "Budi Manager", "Manager"),
        ("kasir1", "kasir123", "Ayu Kasir", "Kasir"),
        ("kasir2", "kasir123", "Wayan Kasir", "Kasir"),
    ]:
        user[username] = insert(
            cur,
            "INSERT INTO users (role_id, username, password, full_name)" VALUES (%s,%s,%s,%s),
            (role[r], username, hash_pw(pw), full),
        )
    # ---------------------------------------------------------- categories
    cat = {}
    for name, desc in[
        ("Coffee", "Minuman berbahan dasar kopi"),
        ("Non-Coffee", "Minuman tanpa kopi"),
        ("Food", "Makanan berat"),
        ("Snack", "Makanan ringan"),
    ]:
        cat[name] = insert (cur, "INSERT INTO categories (name, description) VALUES (%s,%s)", (name, desc))

    # ---------------------------------------------------------- products
    prod = {}
    stock_left = {}
    for c, name, price, cost, stock,  avail in [
        ("Coffee", "Espresso", 18000, 7000, 100, 1),
        ("Coffee", "Americano", 20000, 8000, 100, 1),
        ("Coffee", "Cafe Latte", 28000, 11000, 80, 1), 
        ("Coffee", ""),
        ("Coffee", ""),
    ] 
