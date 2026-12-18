"""MySQLRepository: implementasi kontrak `services/repository.py` dengan database MySQL asli.

File ini TIDAK berisi query. Tugasnya hanya:
  1. memanggil fungsi di databases/repositories/*  (yang mengembalikan dict)
  2. mengubah dict menjadi dataclass di models/entities.py  (yang dipakai logic dan UI)

Dipakai lewat get_repo() kalau USE_MOCK=false. Method di bagian "TAMBAHAN" bukan bagian kontrak
(belum ada di data/mock_repo.py), tapi berguna untuk logic.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from databases.repositories import (
    category_repo, customer_repo, discount_repo, payment_method_repo,
    product_repo, settings_repo, shift_repo, transaction_repo, user_repo,
)
from models.entities import (
    Category, Customer, Discount, PaymentMethod, Product, Shift,
    Transaction, TransactionItem, User,
)
from services.repository import Repository


# ------------------------------------------------------------ konversi nilai
def _dec(value) -> Optional[Decimal]:
    return None if value is None else Decimal(str(value))


def _dt(value) -> Optional[datetime]:
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value))


def _date(value) -> Optional[date]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


# ------------------------------------------------------- dict -> dataclass
def _user(r: dict) -> User:
    return User(id=r["id"], role_id=r["role_id"], role=r["role"], username=r["username"],
                full_name=r["full_name"], is_active=bool(r["is_active"]), created_at=_dt(r.get("created_at")))


def _category(r: dict) -> Category:
    return Category(id=r["id"], name=r["name"], description=r.get("description") or "")


def _product(r: dict) -> Product:
    return Product(id=r["id"], category_id=r["category_id"], name=r["name"], price=_dec(r["price"]),
                   cost=_dec(r["cost"]), stock=int(r["stock"]), is_available=bool(r["is_available"]),
                   description=r.get("description") or "")


def _discount(r: dict) -> Discount:
    return Discount(id=r["id"], name=r["name"], type=r["type"], value=_dec(r["value"]),
                    min_purchase=_dec(r["min_purchase"]), is_active=bool(r["is_active"]),
                    start_date=_date(r.get("start_date")), end_date=_date(r.get("end_date")))


def _payment(r: dict) -> PaymentMethod:
    return PaymentMethod(id=r["id"], name=r["name"], is_active=bool(r["is_active"]))


def _customer(r: dict) -> Customer:
    return Customer(id=r["id"], name=r["name"], phone=r.get("phone") or "", email=r.get("email"),
                    created_at=_dt(r.get("created_at")))


def _shift(r: dict) -> Shift:
    return Shift(id=r["id"], user_id=r["user_id"], start_time=_dt(r["start_time"]),
                 opening_cash=_dec(r["opening_cash"]), status=r["status"], end_time=_dt(r.get("end_time")),
                 closing_cash=_dec(r.get("closing_cash")), total_sales=_dec(r["total_sales"]),
                 total_transactions=int(r["total_transactions"]), notes=r.get("notes") or "")


def _item(r: dict) -> TransactionItem:
    return TransactionItem(id=r["id"], transaction_id=r["transaction_id"], product_id=r["product_id"],
                           product_name=r.get("product_name") or "", quantity=int(r["quantity"]),
                           price=_dec(r["price"]), subtotal=_dec(r["subtotal"]))


def _transaction(r: dict) -> Transaction:
    return Transaction(
        id=r["id"], shift_id=r["shift_id"], user_id=r["user_id"], invoice_number=r["invoice_number"],
        subtotal=_dec(r["subtotal"]), discount_id=r.get("discount_id"),
        discount_amount=_dec(r["discount_amount"]), taxable_amount=_dec(r["taxable_amount"]),
        tax_rate=_dec(r["tax_rate"]), tax_amount=_dec(r["tax_amount"]), total=_dec(r["total"]),
        customer_id=r.get("customer_id"), payment_method_id=r["payment_method_id"],
        paid_amount=_dec(r["paid_amount"]), change_amount=_dec(r["change_amount"]),
        created_at=_dt(r["created_at"]), notes=r.get("notes") or "",
        items=[_item(i) for i in r.get("items", [])])


# ============================================================ repository
class MySQLRepository(Repository):

    # ------------------------------------------------------------- auth
    def get_user_credentials(self, username):
        row = user_repo.get_user_by_username(username)
        return (_user(row), row["password_hash"]) if row else None

    def list_users(self):
        return [_user(r) for r in user_repo.get_all_users()]

    # ---------------------------------------------------------- katalog
    def get_categories(self):
        return [_category(r) for r in category_repo.get_all_categories()]

    def get_products(self, category_id=None, only_available=True):
        return [_product(r) for r in product_repo.get_products(category_id, only_available)]

    def get_product(self, product_id):
        row = product_repo.get_product_by_id(product_id)
        return _product(row) if row else None

    def add_product(self, product):
        new_id = product_repo.create_product(
            product.category_id, product.name, product.price, product.cost, product.stock,
            product.description, product.is_available)
        return self.get_product(new_id)

    def update_product(self, product):
        product_repo.update_product_fields(product.id, {
            "category_id": product.category_id, "name": product.name, "price": product.price,
            "cost": product.cost, "stock": product.stock, "is_available": product.is_available,
            "description": product.description})

    def get_payment_methods(self):
        return [_payment(r) for r in payment_method_repo.get_active_payment_methods()]

    def get_active_discounts(self):
        return [_discount(r) for r in discount_repo.get_active_discounts()]

    # --------------------------------------------------------- customer
    def find_customer_by_phone(self, phone):
        row = customer_repo.find_customer_by_phone(phone)
        return _customer(row) if row else None

    def add_customer(self, name, phone="", email=None):
        new_id = customer_repo.create_customer(name, phone, email)
        return _customer(customer_repo.get_customer_by_id(new_id))

    # ------------------------------------------------------------ shift
    def get_open_shift(self, user_id):
        row = shift_repo.get_active_shift(user_id)
        return _shift(row) if row else None

    def open_shift(self, user_id, opening_cash):
        return _shift(shift_repo.open_shift(user_id, opening_cash))

    def close_shift(self, shift_id, closing_cash, notes=""):
        return _shift(shift_repo.close_shift(shift_id, closing_cash, notes))

    # -------------------------------------------------------- transaksi
    def save_transaction(self, trx):
        data = {
            "shift_id": trx.shift_id, "user_id": trx.user_id,
            "invoice_number": trx.invoice_number or None,       # kosong -> dibuatkan otomatis
            "subtotal": trx.subtotal, "discount_id": trx.discount_id,
            "discount_amount": trx.discount_amount, "taxable_amount": trx.taxable_amount,
            "tax_rate": trx.tax_rate, "tax_amount": trx.tax_amount, "total": trx.total,
            "customer_id": trx.customer_id, "payment_method_id": trx.payment_method_id,
            "paid_amount": trx.paid_amount, "change_amount": trx.change_amount,
            "created_at": trx.created_at or datetime.now(), "notes": trx.notes,
        }
        items = [{"product_id": i.product_id, "quantity": i.quantity, "price": i.price,
                  "subtotal": i.subtotal} for i in trx.items]
        new_id = transaction_repo.save_transaction_full(data, items)
        return self.get_transaction(new_id)

    def get_transaction(self, transaction_id):
        row = transaction_repo.get_transaction_by_id(transaction_id)
        return _transaction(row) if row else None

    def list_transactions(self, shift_id=None):
        if shift_id is None:
            rows = transaction_repo.get_all_transactions(with_items=True)
        else:
            rows = transaction_repo.get_transactions_by_shift(shift_id, with_items=True)
        return [_transaction(r) for r in rows]

    def count_transactions_today(self):
        return transaction_repo.count_transactions_by_date()

    # ------------------------------------- TAMBAHAN (di luar kontrak)
    def get_tax_rate(self) -> Decimal:
        """Pajak (%) dari tabel settings, default 11."""
        return settings_repo.get_tax_rate()

    def get_setting(self, key, default=None):
        return settings_repo.get_setting(key, default)

    def get_all_settings(self) -> dict:
        return settings_repo.get_all_settings()

    def get_next_invoice_number(self) -> str:
        return transaction_repo.get_next_invoice_number()

    def get_shift_by_id(self, shift_id):
        row = shift_repo.get_shift_by_id(shift_id)
        return _shift(row) if row else None

    def get_shifts_by_date(self, on_date=None):
        return [_shift(r) for r in shift_repo.get_shifts_by_date(on_date)]

    def get_transactions_by_date(self, on_date=None):
        return [_transaction(r) for r in transaction_repo.get_transactions_by_date(on_date, with_items=True)]

    def get_customer_by_id(self, customer_id):
        row = customer_repo.get_customer_by_id(customer_id)
        return _customer(row) if row else None

    def search_customers(self, keyword):
        return [_customer(r) for r in customer_repo.search_customer(keyword)]

    def get_discount_by_id(self, discount_id):
        row = discount_repo.get_discount_by_id(discount_id)
        return _discount(row) if row else None

    def is_product_available(self, product_id, qty=1) -> bool:
        return product_repo.is_available(product_id, qty)
