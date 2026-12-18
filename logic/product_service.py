
from database.seed_dummy import categories
from .products import (
    create_product,
    get_all_products as fetch_all_products,
    get_products_by_category as fetch_products_by_category
)


def add_product(name, category_id, price, stock, description=None):
    """
    Menambahkan produk baru dengan validasi input.
    """

    # Validasi nama produk
    if not isinstance(name, str) or not name.strip():
        return None

    # Validasi kategori
    category_exists = any(
        category["id"] == category_id
        for category in categories
    )

    if not category_exists:
        return None

    # Validasi harga
    if (
        isinstance(price, bool)
        or not isinstance(price, (int, float))
        or price <= 0
    ):
        return None

    # Validasi stok
    if (
        isinstance(stock, bool)
        or not isinstance(stock, int)
        or stock < 0
    ):
        return None

    return create_product(
        name.strip(),
        category_id,
        price,
        stock,
        description
    )


def get_all_products():
    """
    Mengambil seluruh data produk.
    """
    return fetch_all_products()


def get_products_by_category(category_id):
    """
    Mengambil produk berdasarkan kategori.
    """
    if not any(c["id"] == category_id for c in categories):
        return []

    return fetch_products_by_category(category_id)


def get_all_categories():
    """
    Mengambil seluruh data kategori.
    """
    return categories


def calculate_subtotal(price, quantity):
    """
    Menghitung subtotal berdasarkan harga dan jumlah produk.
    """
    if (
        isinstance(price, bool)
        or not isinstance(price, (int, float))
        or price < 0
    ):
        return None

    if (
        isinstance(quantity, bool)
        or not isinstance(quantity, int)
        or quantity <= 0
    ):
        return None

    return price * quantity
