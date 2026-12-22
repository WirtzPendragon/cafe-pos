"""Query tabel `transactions` dan `transaction_items`.

Yang paling penting: save_transaction_full() menyimpan semuanya dalam SATU transaksi database
(header, item, kurangi stok, tambah total shift). Kalau salah satu gagal, semuanya dibatalkan.
"""
from datetime import datetime
from typing import Optional


from database.connection import get_connection, get_cursor
from database.errors import DatabaseError
from database import product_repo, shift_repo
from database.utils import DateLike, day_range, to_date

INVOICE_PREFIX = "INV"
INVOICE_SEQ_DIGITS = 4          # 4 -> INV-20261217-0001 ; ubah ke 3 untuk INV-20261217-001

_HEADER_SQL = (
    "SELECT t.*, pm.name AS payment_method, u.full_name AS cashier, cu.name AS customer_name "
    "FROM transactions t "
    "JOIN payment_methods pm ON pm.id = t.payment_method_id "
    "JOIN users u ON u.id = t.user_id "
    "LEFT JOIN customers cu ON cu.id = t.customer_id"
)


# ------------------------------------------------------------------ invoice
def get_next_invoice_number(on_date: DateLike = None, cur=None) -> str:
    """Nomor invoice berikutnya untuk tanggal itu, mis. INV-20261217-0003."""
    prefix = f"{INVOICE_PREFIX}-{to_date(on_date):%Y%m%d}-"
    with get_cursor(cur) as c:
        c.execute("SELECT invoice_number FROM transactions WHERE invoice_number LIKE %s", (prefix + "%",))
        last = 0
        for row in c.fetchall():
            try:
                last = max(last, int(row["invoice_number"].rsplit("-", 1)[1]))
            except (ValueError, IndexError):
                continue
    return f"{prefix}{last + 1:0{INVOICE_SEQ_DIGITS}d}"


# -------------------------------------------------------------------- tulis
def create_transaction(data: dict, cur=None) -> int:
    """Simpan header transaksi. Return id. Nomor invoice ganda -> DuplicateError.
    `data` berisi kolom tabel transactions (lihat daftar di bawah)."""
    with get_cursor(cur) as c:
        c.execute(
            "INSERT INTO transactions (shift_id, user_id, invoice_number, subtotal, discount_id, "
            "discount_amount, taxable_amount, tax_rate, tax_amount, total, customer_id, "
            "payment_method_id, paid_amount, change_amount, created_at, notes) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (data["shift_id"], data["user_id"], data["invoice_number"], data["subtotal"],
             data.get("discount_id"), data.get("discount_amount", 0), data["taxable_amount"],
             data["tax_rate"], data["tax_amount"], data["total"], data.get("customer_id"),
             data["payment_method_id"], data["paid_amount"], data.get("change_amount", 0),
             data.get("created_at") or datetime.now(), data.get("notes", "")),
        )
        return c.lastrowid


def create_transaction_items(transaction_id: int, items: list[dict], cur=None) -> None:
    """Simpan baris item. Tiap item: product_id, quantity, price (harga saat itu), subtotal (opsional)."""
    rows = [(transaction_id, it["product_id"], it["quantity"], it["price"],
             it.get("subtotal", it["price"] * it["quantity"])) for it in items]
    with get_cursor(cur) as c:
        c.executemany(
            "INSERT INTO transaction_items (transaction_id, product_id, quantity, price, subtotal) "
            "VALUES (%s, %s, %s, %s, %s)", rows)


def save_transaction_full(data: dict, items: list[dict]) -> int:
    """Header + item + kurangi stok + update total shift, semuanya atomik. Return id transaksi.
    Error yang mungkin: InsufficientStockError, ShiftError, DuplicateError, DatabaseError."""
    if not items:
        raise DatabaseError("Transaksi harus punya minimal satu item.")
    with get_connection() as conn:
        with conn.cursor() as c:
            if not data.get("invoice_number"):
                data["invoice_number"] = get_next_invoice_number(data.get("created_at"), cur=c)
            transaction_id = create_transaction(data, cur=c)
            create_transaction_items(transaction_id, items, cur=c)
            for it in items:
                product_repo.update_stock(it["product_id"], -it["quantity"], cur=c)
            shift_repo.add_sales(data["shift_id"], data["total"], cur=c)
            return transaction_id


# -------------------------------------------------------------------- baca
def get_items_for(transaction_ids: list[int], cur=None) -> dict[int, list[dict]]:
    """Item dari banyak transaksi sekaligus -> {transaction_id: [item, ...]}."""
    result: dict[int, list[dict]] = {tid: [] for tid in transaction_ids}
    if not transaction_ids:
        return result
    marks = ", ".join(["%s"] * len(transaction_ids))
    with get_cursor(cur) as c:
        c.execute(
            "SELECT ti.id, ti.transaction_id, ti.product_id, p.name AS product_name, "
            "ti.quantity, ti.price, ti.subtotal "
            "FROM transaction_items ti JOIN products p ON p.id = ti.product_id "
            f"WHERE ti.transaction_id IN ({marks}) ORDER BY ti.id", list(transaction_ids))
        for row in c.fetchall():
            result[row["transaction_id"]].append(row)
    return result


def _fetch(where: str, params: list, with_items: bool, cur) -> list[dict]:
    with get_cursor(cur) as c:
        c.execute(f"{_HEADER_SQL}{where} ORDER BY t.created_at DESC, t.id DESC", params)
        rows = c.fetchall()
        if with_items and rows:
            items = get_items_for([r["id"] for r in rows], cur=c)
            for r in rows:
                r["items"] = items[r["id"]]
        return rows


def get_transaction_by_id(transaction_id: int, cur=None) -> Optional[dict]:
    """Satu transaksi lengkap dengan `items` (ada product_name). None kalau tidak ada."""
    rows = _fetch(" WHERE t.id = %s", [transaction_id], True, cur)
    return rows[0] if rows else None


def get_transactions_by_shift(shift_id: int, with_items: bool = False, cur=None) -> list[dict]:
    return _fetch(" WHERE t.shift_id = %s", [shift_id], with_items, cur)


def get_transactions_by_date(on_date: DateLike = None, with_items: bool = False, cur=None) -> list[dict]:
    start, end = day_range(on_date)
    return _fetch(" WHERE t.created_at >= %s AND t.created_at < %s", [start, end], with_items, cur)


def get_all_transactions(with_items: bool = False, cur=None) -> list[dict]:
    return _fetch("", [], with_items, cur)


def count_transactions_by_date(on_date: DateLike = None, cur=None) -> int:
    start, end = day_range(on_date)
    with get_cursor(cur) as c:
        c.execute("SELECT COUNT(*) AS n FROM transactions WHERE created_at >= %s AND created_at < %s",
                  (start, end))
        return c.fetchone()["n"]
