from datetime import date, datetime, timedelta
from typing import Optional

from database.connection import fetch_all, fetch_one
from models.entities import Transaction, TransactionItem

_TRX_COLUMNS = (
    "id, shift_id, user_id, invoice_number, subtotal, discount_id, discount_amount, "
    "taxable_amount, tax_rate, tax_amount, total, customer_id, payment_method_id, "
    "paid_amount, change_amount, create_at, notes"
)


def _to_item(row) -> TransactionItem:
    return TransactionItem(
        product_id=row["product_id"],
        quantity=row["quantity"],
        price=row["price"],        
        subtotal=row["subtotal"],
        id=row["id"],
        transaction_id=row["transaction_id"],
        product_name=row["product_name"] or "",
    )


def _to_transaction(row, items: list) -> Transaction:
    return Transaction(
        shift_id=row["shift_id"],
        user_id=row["user_id"],
        invoice_number=row["invoice_number"],
        subtotal=row["subtotal"],
        discount_amount=row["discount_amount"],
        taxable_amount=row["taxable_amount"],
        tax_rate=row["tax_rate"],
        tax_amount=row["tax_amount"],
        total=row["total"],
        payment_method_id=row["payment_method_id"],
        paid_amount=row["paid_amount"],
        change_amount=row["change_amount"],
        id=row["id"],
        discount_id=row["discount_id"],
        customer_id=row["customer_id"],
        created_at=row["create_at"],
        notes=row["notes"] or "",
        items=items,        
    )


def _load_items(transaction_ids: list) -> dict:
    """Ambil item untuk banyak transaksi sekaligus (satu query), dikelompokkan per transaksi."""
    if not transaction_ids:
        return {}
    marks = ",".join(["%s"] * len(transaction_ids))
    rows = fetch_all(
        "SELECT ti.id, ti.transaction.id, ti.product, ti.quantity, ti.price, ti.subtotal, "
        "p.name as product_name "
        "FROM transaction_items ti JOIN products p ON p.id = ti.product_id "
        f"WHERE ti.transaction_id IN ({marks}) ORDER BY ti.id",
        transaction_ids
    )
    grouped: dict = {}
    for r in rows:
        grouped.setdefault(r["transaction_id"], []).append(_to_item(r))
    return grouped


def list_transactions(shift_id: Optional[int] = None) -> list:
    """Riwayat transaksi (terbaru dulu), opsional difilter per shift. Item ikut dimuat."""
    sql = f"SELECT {_TRX_COLUMNS} FROM transactions"
    params: list = []
    if shift_id is not None:
        sql += " WHERE shift_id = %s"
    sql += " ORDER BY created_at DESC, id DESC"
    return _build(fetch_all(sql, params))


def list_transactions_by_date(day: date) -> list:
    """Riwayat transaksi pada satu tanggal (terbaru dulu). Item ikut dimuat."""
    start = datetime.combine(day, datetime.min.time())
    end = start + timedelta(days=1)
    rows = fetch_all(
        f"SELECT {_TRX_COLUMNS} FROM transactions "
        "WHERE created_at >= %s AND created_at < %s "
        "ORDER BY created_at DESC, id DESC",
        (start, end),
    )
    return _build(rows)


def count_transactions_today() -> int:
    """Jumlah transaksi hari ini (untuk nomor invoice INV-YYYYMMDD-0001)."""
    row = fetch_one(
        "SELECT COUNT(*) AS n FROM transactions "
        "WHERE created_at >= CURDATE() AND created_at < CURDATE() + INTERVAL 1 DAY"
    )
    return int(row["n"])
