from typing import Optional

from database.connection import get_cursor


def get_all_categories(cur=None) -> list[dict]:
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, description FROM categories ORDER BY id")
        return c.fetchall()


def get_category_by_id(category_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, description FROM categories WHERE id = %s", (category_id,))
        return c.fetchone()
