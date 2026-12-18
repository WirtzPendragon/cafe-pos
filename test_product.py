
from logic.product_service import (
    add_product,
    get_all_products
)

print("=== DAFTAR PRODUK AWAL ===")
print(get_all_products())

print("\n=== TAMBAH PRODUK ===")
result = add_product(
    name="Vanilla Latte",
    category_id=1,
    price=25000,
    stock=20,
    description="Kopi dengan rasa vanilla"
)

print(result)

print("\n=== DAFTAR PRODUK SETELAH DITAMBAH ===")
print(get_all_products())

print("\n=== TEST VALIDASI ===")

# Nama kosong
print(add_product("", 1, 25000, 20))

# Kategori tidak tersedia
print(add_product("New Coffee", 99, 25000, 20))

# Harga tidak valid
print(add_product("New Coffee", 1, -1000, 20))

# Stok tidak valid
print(add_product("New Coffee", 1, 25000, -5))
