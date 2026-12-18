"""Layanan produk via MySQL."""
from database import category_repo, product_repo


def add_product(name, category_id, price, stock, description=None):
    if not isinstance(name, str) or not name.strip():
        return None
    cats = category_repo.get_all_categories()
    if not any(c["id"] == category_id for c in cats):
        return None
    if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
        return None
    if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
        return None
    new_id = product_repo.create_product(
        category_id=category_id,
        name=name.strip(),
        price=price,
        cost=0,
        stock=stock,
        description=description or "",
        is_available=True,
    )
    return product_repo.get_product_by_id(new_id)


def get_all_products():
    return product_repo.get_all_products(only_available=False)


def get_products_by_category(category_id):
    return product_repo.get_products_by_category(category_id, only_available=True)


def get_all_categories():
    return category_repo.get_all_categories()


def calculate_subtotal(price, quantity):
    if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
        return None
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        return None
    return price * quantity
