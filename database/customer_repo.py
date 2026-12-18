"""Query tabel `customers`."""
from typing import Optional

from database.connection import get_cursor

_COLUMNS = "id, name, phone, email, created_at"


def get_all_customers(cur=None) -> list[dict]:
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLUMNS} FROM customers ORDER BY name")
        return c.fetchall()


def get_customer_by_id(customer_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLUMNS} FROM customers WHERE id = %s", (customer_id,))
        return c.fetchone()


def find_customer_by_phone(phone: str, cur=None) -> Optional[dict]:
    """Cari member berdasarkan nomor HP yang persis sama."""
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLUMNS} FROM customers WHERE phone = %s LIMIT 1", (phone,))
        return c.fetchone()


def search_customer(keyword: str, cur=None) -> list[dict]:
    """Cari berdasarkan sebagian nama atau nomor HP."""
    like = f"%{keyword}%"
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLUMNS} FROM customers WHERE name LIKE %s OR phone LIKE %s ORDER BY name",
                  (like, like))
        return c.fetchall()


def create_customer(name: str, phone: str = "", email: Optional[str] = None, cur=None) -> int:
    """Daftarkan pelanggan baru. Return id."""
    with get_cursor(cur) as c:
        c.execute("INSERT INTO customers (name, phone, email) VALUES (%s, %s, %s)", (name, phone, email))
        return c.lastrowid
