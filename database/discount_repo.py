"""Query tabel `discounts`."""
from typing import Optional

from database.connection import get_cursor
from database.utils import DateLike, to_date


def get_active_discounts(on_date: DateLike = None, cur=None) -> list[dict]:
    """Diskon yang is_active dan tanggalnya berlaku (start/end boleh kosong = tanpa batas)."""
    today = to_date(on_date).isoformat()
    with get_cursor(cur) as c:
        c.execute(
            "SELECT id, name, type, value, min_purchase, is_active, start_date, end_date "
            "FROM discounts WHERE is_active = 1 "
            "AND (start_date IS NULL OR start_date <= %s) "
            "AND (end_date IS NULL OR end_date >= %s) ORDER BY id", (today, today))
        return c.fetchall()


def get_discount_by_id(discount_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, type, value, min_purchase, is_active, start_date, end_date "
                  "FROM discounts WHERE id = %s", (discount_id,))
        return c.fetchone()


def get_all_discounts(cur=None) -> list[dict]:
    """Semua diskon, termasuk yang nonaktif (untuk menu Kelola Diskon)."""
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, type, value, min_purchase, is_active, start_date, end_date "
                  "FROM discounts ORDER BY id")
        return c.fetchall()


def create_discount(name, discount_type, value, min_purchase=0,
                    start_date=None, end_date=None, cur=None) -> int:
    """Tambah diskon baru (langsung aktif). Return id."""
    with get_cursor(cur) as c:
        c.execute(
            "INSERT INTO discounts (name, type, value, min_purchase, start_date, end_date) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (name, discount_type, value, min_purchase, start_date, end_date))
        return c.lastrowid


def update_discount(discount_id, name, discount_type, value, min_purchase,
                    start_date, end_date, cur=None) -> None:
    with get_cursor(cur) as c:
        c.execute(
            "UPDATE discounts SET name = %s, type = %s, value = %s, min_purchase = %s, "
            "start_date = %s, end_date = %s WHERE id = %s",
            (name, discount_type, value, min_purchase, start_date, end_date, discount_id))


def set_active(discount_id: int, is_active: bool, cur=None) -> None:
    with get_cursor(cur) as c:
        c.execute("UPDATE discounts SET is_active = %s WHERE id = %s",
                  (1 if is_active else 0, discount_id))


def is_used(discount_id: int, cur=None) -> bool:
    """True kalau diskon sudah pernah dipakai di transaksi."""
    with get_cursor(cur) as c:
        c.execute("SELECT COUNT(*) AS n FROM transactions WHERE discount_id = %s", (discount_id,))
        return c.fetchone()["n"] > 0


def delete_discount(discount_id: int, cur=None) -> None:
    with get_cursor(cur) as c:
        c.execute("DELETE FROM discounts WHERE id = %s", (discount_id,))
