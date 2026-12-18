"""Query tabel `payment_methods`."""
from typing import Optional

from database.connection import get_cursor


def get_active_payment_methods(cur=None) -> list[dict]:
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, is_active FROM payment_methods WHERE is_active = 1 ORDER BY id")
        return c.fetchall()


def get_payment_method_by_id(method_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, is_active FROM payment_methods WHERE id = %s", (method_id,))
        return c.fetchone()
