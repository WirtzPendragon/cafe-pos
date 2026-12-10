
from logic.product_service import (
    get_products_by_category,
    get_all_categories,
    calculate_subtotal
)

print("=== SEMUA KATEGORI ===")
print(get_all_categories())

print("\n=== PRODUK KATEGORI COFFEE ===")
print(get_products_by_category(1))

print("\n=== HITUNG SUBTOTAL ===")
print(calculate_subtotal(15000, 2))
