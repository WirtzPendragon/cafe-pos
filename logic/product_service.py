
from .dummy_data import products, categories


def get_products_by_category(category_id):
    """
    Mengambil produk berdasarkan ID kategori.
    """

    result = []

    for product in products:
        if product["category_id"] == category_id and product["is_available"]:
            result.append(product)

    return result


def get_all_categories():
    """
    Mengambil seluruh kategori produk.
    """

    return categories


def calculate_subtotal(price, quantity):
    """
    Menghitung subtotal harga produk.
    """

    return price * quantity
