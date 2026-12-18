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
