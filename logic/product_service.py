from products import get_products_by_category as fetch_products_by_category
from categories import get_all_categories as fetch_all_categories


def get_products_by_category(category_id):
    return fetch_products_by_category(category_id)


def get_all_categories():
    return fetch_all_categories()


def calculate_subtotal(price, quantity):
    return price * quantity