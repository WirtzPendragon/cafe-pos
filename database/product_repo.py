"""Query tabel `products` (digabung dengan nama kategori)."""
from typing import Optional

from database.connection import get_cursor
from database.errors import InsufficientStockError, NotFoundError

_SELECT = ("SELECT p.id, p.category_id, c.name AS category_name, p.name, p.price, p.cost, "
           "p.stock, p.is_available, p.description "
           "FROM products p JOIN categories c ON c.id = p.category_id")

# Kolom yang boleh diubah lewat update_product_fields
_EDITABLE = {"category_id", "name", "price", "cost", "stock", "is_available", "description"}


def get_products(category_id: Optional[int] = None, only_available: bool = True, cur=None) -> list[dict]:
    """Daftar produk. only_available=True -> hanya yang is_available dan stok > 0."""
    where, params = [], []
    if category_id is not None:
        where.append("p.category_id = %s")
        params.append(category_id)
    if only_available:
        where.append("p.is_available = 1 AND p.stock > 0")
    sql = _SELECT + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY p.category_id, p.name"
    with get_cursor(cur) as c:
        c.execute(sql, params)
        return c.fetchall()


def get_products_by_category(category_id: int, only_available: bool = True, cur=None) -> list[dict]:
    return get_products(category_id=category_id, only_available=only_available, cur=cur)


def get_all_products(only_available: bool = False, cur=None) -> list[dict]:
    """Semua produk (default termasuk yang habis / nonaktif, untuk menu Kelola Produk)."""
    return get_products(only_available=only_available, cur=cur)


def get_product_by_id(product_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute(_SELECT + " WHERE p.id = %s", (product_id,))
        return c.fetchone()


def create_product(category_id: int, name: str, price, cost=0, stock: int = 0,
                   description: str = "", is_available: bool = True, cur=None) -> int:
    """Tambah produk baru. Return id."""
    with get_cursor(cur) as c:
        c.execute(
            "INSERT INTO products (category_id, name, price, cost, stock, is_available, description) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (category_id, name, price, cost, stock, 1 if is_available else 0, description),
        )
        return c.lastrowid


def update_product_fields(product_id: int, fields: dict, cur=None) -> None:
    """Ubah sebagian kolom produk, mis. {"price": 20000, "stock": 30}."""
    unknown = set(fields) - _EDITABLE
    if unknown or not fields:
        raise ValueError(f"Kolom tidak valid: {sorted(unknown) or 'kosong'}. Boleh: {sorted(_EDITABLE)}")
    with get_cursor(cur) as c:
        if get_product_by_id(product_id, cur=c) is None:
            raise NotFoundError(f"Produk #{product_id} tidak ditemukan.")
        sets = ", ".join(f"{col} = %s" for col in fields)
        values = [(1 if v else 0) if col == "is_available" else v for col, v in fields.items()]
        c.execute(f"UPDATE products SET {sets} WHERE id = %s", values + [product_id])


def update_stock(product_id: int, qty_change: int, cur=None) -> None:
    """Ubah stok: negatif = kurangi (penjualan), positif = tambah (restock).
    Stok tidak boleh jadi minus -> InsufficientStockError."""
    if qty_change == 0:
        return
    with get_cursor(cur) as c:
        c.execute("UPDATE products SET stock = stock + %s WHERE id = %s AND stock + %s >= 0",
                  (qty_change, product_id, qty_change))
        if c.rowcount == 0:
            c.execute("SELECT name, stock FROM products WHERE id = %s", (product_id,))
            row = c.fetchone()
            if row is None:
                raise NotFoundError(f"Produk #{product_id} tidak ditemukan.")
            raise InsufficientStockError(
                f"Stok '{row['name']}' tidak cukup (sisa {row['stock']}, diminta {-qty_change}).")


def is_available(product_id: int, qty: int = 1, cur=None) -> bool:
    """True kalau produk ada, aktif (is_available), dan stoknya >= qty."""
    with get_cursor(cur) as c:
        c.execute("SELECT is_available, stock FROM products WHERE id = %s", (product_id,))
        row = c.fetchone()
    return bool(row and row["is_available"] and row["stock"] >= qty)
