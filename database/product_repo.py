from dataclasses import replace
from typing import Optional

from database.connection import execute, fetch_all, fetch_one
from models.entities import Optional

_COLUMNS = "id, category_id, name, price, cost, stock, is_available, description"


def _to_product(row) -> Product:
    return Product(
        id=row["id"],
        category_id=row["category_id"],
        name=row["name"],
        price=row["price"],              # DECIMAL dari MySQL sudah berupa Decimal
        cost=row["cost"],
        stock=row["stock"],
        is_available=bool(row["is_available"]),
        description=row["description"] or "",
    )


def get_products(category_id: Optional[int] = None,
                 only_available: bool = True) -> list[Product]:
    """Daftar produk. category_id=None -> semua kategori.
    only_available=True -> hanya yang is_available dan stock > 0."""
    sql = f"SELECT {_COLUMNS} FROM products WHERE 1=1"
    params = []
    if category_id is not None:
        sql += " AND category_id = %s"
        params.append(category_id)
    if only_available:
        sql += " AND is_available = 1 AND stock > 0"
    sql += " ORDER BY name"
    return [_to_product(r) for r in fetch_all(sql, params)]


def get_product(product_id: int) -> Optional[Product]:
    """Satu produk, atau None."""
    row = fetch_one(f"SELECT {_COLUMNS} FROM products WHERE id = %s", (product_id,))
    return _to_product(row) if row else None


def add_product(product: Product) -> Product:
    """Tambah produk baru, return produk dengan id terisi."""
    new_id, _ = execute(
        "INSERT INTO products (category_id, name, price, cost, stock, is_available, description) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (product.category_id, product.name, product.price, product.cost,
         product.stock, int(product.is_available), product.description or None),
    )
    return replace(product, id=new_id)


def update_product(product: Product) -> None:
    """Ubah produk berdasarkan product.id."""
    execute(
        "UPDATE products SET category_id=%s, name=%s, price=%s, cost=%s, stock=%s, "
        "is_available=%s, description=%s WHERE id=%s",
        (product.category_id, product.name, product.price, product.cost,
         product.stock, int(product.is_available), product.description or None, product.id),
    )
