"""Isi database dengan data dummy secukupnya.

    python -m database.seed            # isi kalau database masih kosong
    python -m database.seed --force    # kosongkan semua tabel lalu isi ulang

Akun untuk login:
    admin / admin123      (Admin)
    kasir1 / kasir123     (Kasir)
    kasir2 / kasir123     (Kasir)
    manager / manager123  (Manager)
"""
import sys

from database.connection import get_connection
from database.security import hash_password

ROLES = [
    (1, "Admin", "Akses penuh"),
    (2, "Kasir", "Transaksi dan shift"),
    (3, "Manager", "Laporan dan kelola produk"),
]

# (id, role_id, username, password polos, nama lengkap)
USERS = [
    (1, 1, "admin", "admin123", "Administrator"),
    (2, 2, "kasir1", "kasir123", "Kasir Satu"),
    (3, 2, "kasir2", "kasir123", "Kasir Dua"),
    (4, 3, "manager", "manager123", "Manager Cafe"),
]

CATEGORIES = [
    (1, "Coffee", "Minuman kopi"),
    (2, "Non-Coffee", "Minuman non kopi"),
    (3, "Food", "Makanan"),
]

# (id, category_id, nama, harga jual, harga modal, stok)
PRODUCTS = [
    (1, 1, "Espresso", 18000, 7000, 50),
    (2, 1, "Americano", 20000, 7500, 50),
    (3, 1, "Cafe Latte", 25000, 10000, 40),
    (4, 1, "Cappuccino", 25000, 10000, 40),
    (5, 1, "Caramel Macchiato", 30000, 12500, 30),
    (6, 2, "Matcha Latte", 27000, 12000, 30),
    (7, 2, "Lemon Tea", 15000, 5000, 60),
    (8, 2, "Chocolate", 24000, 10000, 35),
    (9, 3, "Nasi Goreng", 28000, 14000, 20),
    (10, 3, "Mie Goreng", 26000, 13000, 20),
    (11, 3, "French Fries", 18000, 8000, 35),
    (12, 3, "Roti Bakar", 16000, 7000, 25),
]

# (id, nama, tipe, nilai, minimal belanja)
DISCOUNTS = [
    (1, "Member 10%", "percentage", 10, 0),
    (2, "Promo Rp5.000", "fixed", 5000, 30000),
    (3, "Diskon Akhir Pekan 15%", "percentage", 15, 50000),
]

PAYMENT_METHODS = [(1, "Cash"), (2, "QRIS"), (3, "Transfer"), (4, "Debit")]

CUSTOMERS = [
    (1, "Budi Santoso", "081234567890", "budi@example.com"),
    (2, "Ayu Lestari", "081298765432", None),
    (3, "Komang Putra", "082112345678", None),
]

SETTINGS = [
    ("tax_rate", "11", "Persentase pajak (PPN)"),
    ("store_name", "Cafe POS", "Nama toko di struk"),
    ("store_address", "Jl. Contoh No. 1, Denpasar", "Alamat toko di struk"),
    ("receipt_footer", "Terima kasih sudah berkunjung!", "Teks penutup struk"),
]

# Urutan hapus: anak dulu, induk belakangan (karena foreign key)
_CLEAR_ORDER = ["transaction_items", "transactions", "shifts", "customers", "payment_methods",
                "discounts", "products", "categories", "users", "roles", "settings"]


def seed_all(force: bool = False) -> bool:
    """Isi data dummy. Return True kalau data dimasukkan, False kalau dilewati."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM roles")
            if cur.fetchone()["n"] > 0 and not force:
                print("Database sudah berisi data, seed dilewati (pakai --force untuk isi ulang).")
                return False
            if force:
                for table in _CLEAR_ORDER:
                    cur.execute(f"DELETE FROM {table}")

            cur.executemany("INSERT INTO roles (id, name, description) VALUES (%s, %s, %s)", ROLES)
            cur.executemany(
                "INSERT INTO users (id, role_id, username, password, full_name) VALUES (%s, %s, %s, %s, %s)",
                [(i, r, u, hash_password(p), n) for i, r, u, p, n in USERS],
            )
            cur.executemany("INSERT INTO categories (id, name, description) VALUES (%s, %s, %s)", CATEGORIES)
            cur.executemany(
                "INSERT INTO products (id, category_id, name, price, cost, stock) VALUES (%s, %s, %s, %s, %s, %s)",
                PRODUCTS,
            )
            cur.executemany(
                "INSERT INTO discounts (id, name, type, value, min_purchase) VALUES (%s, %s, %s, %s, %s)",
                DISCOUNTS,
            )
            cur.executemany("INSERT INTO payment_methods (id, name) VALUES (%s, %s)", PAYMENT_METHODS)
            cur.executemany("INSERT INTO customers (id, name, phone, email) VALUES (%s, %s, %s, %s)", CUSTOMERS)
            cur.executemany(
                "INSERT INTO settings (setting_key, setting_value, description) VALUES (%s, %s, %s)", SETTINGS
            )
    print(f"Seed selesai: {len(ROLES)} role, {len(USERS)} user, {len(CATEGORIES)} kategori, "
          f"{len(PRODUCTS)} produk, {len(DISCOUNTS)} diskon, {len(PAYMENT_METHODS)} metode bayar, "
          f"{len(CUSTOMERS)} customer, {len(SETTINGS)} pengaturan.")
    return True


if __name__ == "__main__":
    seed_all(force="--force" in sys.argv)
