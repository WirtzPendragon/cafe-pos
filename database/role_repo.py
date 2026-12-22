"""Query tabel `roles`."""
from typing import Optional

from database.connection import get_cursor


def get_all_roles(cur=None) -> list[dict]:
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, description FROM roles ORDER BY id")
        return c.fetchall()


def get_role_by_id(role_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute("SELECT id, name, description FROM roles WHERE id = %s", (role_id,))
        return c.fetchone()


def create_role(name: str, description=None, cur=None) -> int:
    """Tambah role. Return id. Nama ganda -> DuplicateError."""
    with get_cursor(cur) as c:
        c.execute("INSERT INTO roles (name, description) VALUES (%s, %s)", (name, description))
        return c.lastrowid


def update_role(role_id: int, name=None, description=None, cur=None) -> None:
    """Ubah field yang tidak None. Nama ganda -> DuplicateError."""
    fields, params = [], []
    if name is not None:
        fields.append("name = %s")
        params.append(name)
    if description is not None:
        fields.append("description = %s")
        params.append(description)
    if not fields:
        return
    with get_cursor(cur) as c:
        c.execute(f"UPDATE roles SET {', '.join(fields)} WHERE id = %s", (*params, role_id))


def count_users_with_role(role_id: int, cur=None) -> int:
    with get_cursor(cur) as c:
        c.execute("SELECT COUNT(*) AS n FROM users WHERE role_id = %s", (role_id,))
        return c.fetchone()["n"]


def delete_role(role_id: int, cur=None) -> None:
    with get_cursor(cur) as c:
        c.execute("DELETE FROM roles WHERE id = %s", (role_id,))
