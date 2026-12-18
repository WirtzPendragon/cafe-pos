
from database.seed_dummy import products


def create_product(name, category_id, price, stock, description=None):
    """
    Menambahkan produk baru ke dummy data.
    """

    new_id = max(
        [product["id"] for product in products],
        default=0
    ) + 1

    new_product = {
        "id": new_id,
        "category_id": category_id,
        "name": name,
        "description": description,
        "price": price,
        "stock": stock,
        "is_available": True
    }

    products.append(new_product)

    return new_product


def get_all_products():
    """
    Mengambil seluruh daftar produk.
    """

    return products


def get_product_by_id(product_id):
    for product in products:
        if product["id"] == product_id:
            return product

    return None


def get_products_by_category(category_id):
    return [
        product
        for product in products
        if product["category_id"] == category_id
    ]


def update_product(product_id, name=None, category_id=None,
                   price=None, stock=None, description=None):
    pass


def delete_product(product_id):
    pass
