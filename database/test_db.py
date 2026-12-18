"""Tes semua fungsi database. Jalankan dari folder utama proyek:

    python -m database.test_db

Aman: tes memakai database TERPISAH bernama `<DB_NAME>_test` (mis. cafe_pos_test),
dibuat ulang dari nol setiap kali dijalankan. Database asli tidak disentuh.
"""
import sys
from datetime import date
from decimal import Decimal as D

from config import settings

# Pakai database khusus tes SEBELUM modul lain membuka koneksi
settings.DB_NAME = f"{settings.DB_NAME}_test"

from database import connection, setup_db                       # noqa: E402
from database.errors import (DuplicateError, InsufficientStockError, ShiftError)  # noqa: E402
from database.mysql_repo import MySQLRepository                 # noqa: E402
from database import (category_repo, customer_repo, discount_repo,  # noqa: E402
                                    payment_method_repo, product_repo, settings_repo,
                                    shift_repo, transaction_repo, user_repo)
from models.entities import Product, Transaction, TransactionItem  # noqa: E402
from services.repository import Repository                       # noqa: E402

PASSED, FAILED = [], []


def check(name: str, condition: bool, detail: str = "") -> None:
    (PASSED if condition else FAILED).append(name)
    print(f"  {'OK  ' if condition else 'GAGAL'}  {name}" + (f"   <- {detail}" if detail and not condition else ""))


def raises(exc_type, func, *args, **kwargs) -> bool:
    try:
        func(*args, **kwargs)
    except exc_type:
        return True
    except Exception as exc:                                     # exception lain = tidak sesuai harapan
        print(f"        (exception tak terduga: {type(exc).__name__}: {exc})")
        return False
    return False


def main() -> int:
    print(f"== Tes database '{settings.DB_NAME}' ==")

    print("\n[1] Koneksi & setup")
    setup_db.setup(reset=True, seed=True)
    check("bisa konek ke database", connection.test_connection())

    print("\n[2] Login (user_repo)")
    u = user_repo.verify_login("kasir1", "kasir123")
    check("login benar -> user + role", bool(u) and u["role"] == "Kasir")
    check("password tidak ikut dikembalikan", u is not None and "password_hash" not in u)
    check("password salah -> None", user_repo.verify_login("kasir1", "salah") is None)
    check("username tidak ada -> None", user_repo.verify_login("hantu", "x") is None)
    check("get_all_users = 4", len(user_repo.get_all_users()) == 4)
    check("username ganda -> DuplicateError", raises(DuplicateError, user_repo.create_user, 2, "kasir1", "x", "Dobel"))
    new_user = user_repo.create_user(2, "kasir3", "rahasia", "Kasir Tiga")
    check("create_user + login", user_repo.verify_login("kasir3", "rahasia") is not None)
    user_repo.set_user_active(new_user, False)
    check("user nonaktif tidak bisa login", user_repo.verify_login("kasir3", "rahasia") is None)

    print("\n[3] Kategori & produk")
    check("3 kategori", len(category_repo.get_all_categories()) == 3)
    check("get_category_by_id", category_repo.get_category_by_id(1)["name"] == "Coffee")
    check("12 produk", len(product_repo.get_all_products()) == 12)
    check("5 produk Coffee", len(product_repo.get_products_by_category(1)) == 5)
    p = product_repo.get_product_by_id(3)
    check("get_product_by_id (nama kategori ikut)", p["name"] == "Cafe Latte" and p["category_name"] == "Coffee")
    check("produk tidak ada -> None", product_repo.get_product_by_id(999) is None)
    check("is_available stok cukup", product_repo.is_available(3, 5))
    check("is_available stok kurang", not product_repo.is_available(3, 9999))
    check("is_available produk tak ada", not product_repo.is_available(999))
    pid = product_repo.create_product(3, "Kentang Goreng Keju", D("22000"), D("9000"), 10)
    product_repo.update_product_fields(pid, {"price": D("23000"), "stock": 12})
    check("create + update produk", product_repo.get_product_by_id(pid)["price"] == D("23000"))
    product_repo.update_product_fields(pid, {"is_available": False})
    check("produk nonaktif tidak muncul di daftar", all(x["id"] != pid for x in product_repo.get_products()))
    check("kolom tak valid -> ValueError", raises(ValueError, product_repo.update_product_fields, pid, {"x": 1}))
    product_repo.update_stock(1, -5)
    check("update_stock mengurangi", product_repo.get_product_by_id(1)["stock"] == 45)
    product_repo.update_stock(1, +5)
    check("update_stock menambah", product_repo.get_product_by_id(1)["stock"] == 50)
    check("stok minus ditolak", raises(InsufficientStockError, product_repo.update_stock, 1, -9999))

    print("\n[4] Diskon, metode bayar, customer, settings")
    check("3 diskon aktif", len(discount_repo.get_active_discounts()) == 3)
    check("get_discount_by_id", discount_repo.get_discount_by_id(1)["type"] == "percentage")
    check("4 metode bayar", len(payment_method_repo.get_active_payment_methods()) == 4)
    check("get_payment_method_by_id", payment_method_repo.get_payment_method_by_id(2)["name"] == "QRIS")
    check("3 customer", len(customer_repo.get_all_customers()) == 3)
    check("cari customer by phone", customer_repo.find_customer_by_phone("081234567890")["name"] == "Budi Santoso")
    check("search_customer 'ayu'", [c["name"] for c in customer_repo.search_customer("ayu")] == ["Ayu Lestari"])
    cid = customer_repo.create_customer("Tamu Baru", "080000000")
    check("create_customer", customer_repo.get_customer_by_id(cid)["name"] == "Tamu Baru")
    check("tax_rate = 11", settings_repo.get_tax_rate() == D("11"))
    check("get_setting store_name", settings_repo.get_setting("store_name") == "Cafe POS")
    settings_repo.set_setting("tax_rate", "10")
    check("set_setting mengubah tax_rate", settings_repo.get_tax_rate() == D("10"))
    settings_repo.set_setting("tax_rate", "11")
    settings_repo.set_setting("kunci_baru", "abc", "uji")
    check("set_setting membuat key baru", settings_repo.get_setting("kunci_baru") == "abc")

    print("\n[5] Shift")
    check("belum ada shift aktif", shift_repo.get_active_shift(2) is None)
    shift = shift_repo.open_shift(2, D("100000"))
    check("open_shift -> status open", shift["status"] == "open" and shift["opening_cash"] == D("100000"))
    check("buka shift dobel ditolak", raises(ShiftError, shift_repo.open_shift, 2, D("1")))
    check("get_active_shift", shift_repo.get_active_shift(2)["id"] == shift["id"])
    check("get_shift_by_id", shift_repo.get_shift_by_id(shift["id"])["user_id"] == 2)
    check("get_shifts_by_date hari ini", len(shift_repo.get_shifts_by_date(date.today())) == 1)

    print("\n[6] Transaksi lewat MySQLRepository (sesuai kontrak)")
    repo = MySQLRepository()
    check("MySQLRepository memenuhi kontrak Repository", isinstance(repo, Repository))
    latte, fries = repo.get_product(3), repo.get_product(11)
    items = [TransactionItem(product_id=3, quantity=2, price=latte.price, subtotal=latte.price * 2),
             TransactionItem(product_id=11, quantity=1, price=fries.price, subtotal=fries.price)]
    # contoh di docs/ALUR_APLIKASI.md: subtotal 68.000, diskon 10% = 6.800, pajak 11% = 6.732, total 67.932
    trx = Transaction(shift_id=shift["id"], user_id=2, invoice_number="", subtotal=D("68000"),
                      discount_id=1, discount_amount=D("6800"), taxable_amount=D("61200"),
                      tax_rate=D("11"), tax_amount=D("6732"), total=D("67932"), payment_method_id=1,
                      paid_amount=D("70000"), change_amount=D("2068"), customer_id=1, items=items)
    saved = repo.save_transaction(trx)
    check("transaksi tersimpan (id terisi)", saved.id > 0)
    check("invoice otomatis berformat INV-YYYYMMDD-0001",
          saved.invoice_number == f"INV-{date.today():%Y%m%d}-0001", saved.invoice_number)
    check("angka transaksi benar", saved.total == D("67932") and saved.change_amount == D("2068"))
    check("2 item tersimpan + nama produk", [i.product_name for i in saved.items] == ["Cafe Latte", "French Fries"])
    check("stok Latte berkurang 2", repo.get_product(3).stock == 38)
    check("stok Fries berkurang 1", repo.get_product(11).stock == 34)
    sh = repo.get_shift_by_id(shift["id"])
    check("total shift ter-update", sh.total_sales == D("67932") and sh.total_transactions == 1)

    trx2 = Transaction(shift_id=shift["id"], user_id=2, invoice_number="", subtotal=D("18000"),
                       discount_amount=D("0"), taxable_amount=D("18000"), tax_rate=D("11"),
                       tax_amount=D("1980"), total=D("19980"), payment_method_id=2,
                       paid_amount=D("19980"), change_amount=D("0"),
                       items=[TransactionItem(product_id=1, quantity=1, price=D("18000"), subtotal=D("18000"))])
    saved2 = repo.save_transaction(trx2)
    check("invoice kedua = 0002 (unik)", saved2.invoice_number.endswith("-0002"), saved2.invoice_number)
    check("get_next_invoice_number = 0003", repo.get_next_invoice_number().endswith("-0003"))
    dup = Transaction(shift_id=shift["id"], user_id=2, invoice_number=saved.invoice_number, subtotal=D("1"),
                      discount_amount=D("0"), taxable_amount=D("1"), tax_rate=D("11"), tax_amount=D("0"),
                      total=D("1"), payment_method_id=1, paid_amount=D("1"), change_amount=D("0"),
                      items=[TransactionItem(product_id=1, quantity=1, price=D("1"), subtotal=D("1"))])
    check("invoice ganda ditolak", raises(DuplicateError, repo.save_transaction, dup))

    print("\n[7] Transaksi gagal harus dibatalkan total (rollback)")
    stock_before, count_before = repo.get_product(2).stock, len(repo.list_transactions())
    bad = Transaction(shift_id=shift["id"], user_id=2, invoice_number="", subtotal=D("1"),
                      discount_amount=D("0"), taxable_amount=D("1"), tax_rate=D("11"), tax_amount=D("0"),
                      total=D("1"), payment_method_id=1, paid_amount=D("1"), change_amount=D("0"),
                      items=[TransactionItem(product_id=2, quantity=1, price=D("20000"), subtotal=D("20000")),
                             TransactionItem(product_id=5, quantity=9999, price=D("30000"), subtotal=D("1"))])
    check("stok tidak cukup -> InsufficientStockError", raises(InsufficientStockError, repo.save_transaction, bad))
    check("item pertama TIDAK mengurangi stok", repo.get_product(2).stock == stock_before)
    check("tidak ada transaksi nyangkut", len(repo.list_transactions()) == count_before)

    print("\n[8] Baca transaksi")
    check("get_transaction", repo.get_transaction(saved.id).invoice_number == saved.invoice_number)
    check("transaksi tak ada -> None", repo.get_transaction(9999) is None)
    check("per shift = 2", len(repo.list_transactions(shift["id"])) == 2)
    check("per tanggal = 2", len(repo.get_transactions_by_date(date.today())) == 2)
    check("count_transactions_today = 2", repo.count_transactions_today() == 2)
    check("header ada nama kasir & metode bayar",
          transaction_repo.get_transaction_by_id(saved.id)["cashier"] == "Kasir Satu"
          and transaction_repo.get_transaction_by_id(saved.id)["payment_method"] == "Cash")

    print("\n[9] Tutup shift")
    closed = repo.close_shift(shift["id"], D("250000"), "aman")
    check("status closed + rekap dihitung dari transaksi",
          closed.status == "closed" and closed.total_sales == D("87912") and closed.total_transactions == 2,
          f"{closed.status} {closed.total_sales} {closed.total_transactions}")
    check("tutup dua kali ditolak", raises(ShiftError, repo.close_shift, shift["id"], D("1")))
    late = Transaction(shift_id=shift["id"], user_id=2, invoice_number="", subtotal=D("18000"),
                       discount_amount=D("0"), taxable_amount=D("18000"), tax_rate=D("11"),
                       tax_amount=D("1980"), total=D("19980"), payment_method_id=1,
                       paid_amount=D("20000"), change_amount=D("20"),
                       items=[TransactionItem(product_id=1, quantity=1, price=D("18000"), subtotal=D("18000"))])
    stock_before = repo.get_product(1).stock
    check("transaksi di shift tertutup ditolak", raises(ShiftError, repo.save_transaction, late))
    check("... dan stok tidak berubah", repo.get_product(1).stock == stock_before)

    print("\n[10] Adaptor kontrak")
    check("get_user_credentials -> (User, hash)", repo.get_user_credentials("admin")[0].role == "Admin")
    check("get_products (entity Product)", all(hasattr(p, "price") for p in repo.get_products()))
    added = repo.add_product(Product(id=0, category_id=1, name="Uji", price=D("1000"), stock=3))
    check("add_product", added.id > 0 and added.name == "Uji")
    added.price = D("1500")
    repo.update_product(added)
    check("update_product", repo.get_product(added.id).price == D("1500"))
    check("get_categories = 3", len(repo.get_categories()) == 3)
    check("get_payment_methods = 4", len(repo.get_payment_methods()) == 4)
    check("get_active_discounts = 3", len(repo.get_active_discounts()) == 3)
    check("find_customer_by_phone", repo.find_customer_by_phone("082112345678").name == "Komang Putra")
    check("get_tax_rate = 11", repo.get_tax_rate() == D("11"))

    print(f"\n== Hasil: {len(PASSED)} lulus, {len(FAILED)} gagal ==")
    for name in FAILED:
        print(f"   GAGAL: {name}")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
