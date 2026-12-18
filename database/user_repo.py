"""Query tabel `users` (digabung dengan `roles`)."""
from typing import Optional

from database.connection import get_cursor
from database.security import hash_password, verify_password

_COLUMNS = ("u.id, u.role_id, r.name AS role, u.username, u.full_name, "
            "u.is_active, u.created_at")
_FROM = " FROM users u JOIN roles r ON r.id = u.role_id"


def get_user_by_username(username: str, cur=None) -> Optional[dict]:
    """User + nama role + `password_hash`. None kalau username tidak ada."""
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLUMNS}, u.password AS password_hash{_FROM} WHERE u.username = %s",
                  (username,))
        return c.fetchone()


def get_user_by_id(user_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLUMNS}{_FROM} WHERE u.id = %s", (user_id,))
        return c.fetchone()


def verify_login(username: str, password: str, cur=None) -> Optional[dict]:
    """Return data user (+ role, TANPA password_hash) kalau username & password benar
    dan akun aktif. Selain itu None."""
    row = get_user_by_username(username, cur=cur)
    if not row or not row["is_active"]:
        return None
    if not verify_password(password, row["password_hash"]):
        return None
    row.pop("password_hash")
    return row


def get_all_users(cur=None) -> list[dict]:
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLUMNS}{_FROM} ORDER BY u.id")
        return c.fetchall()


def create_user(role_id: int, username: str, password: str, full_name: str, cur=None) -> int:
    """Tambah user (password otomatis di-hash). Return id. Username ganda -> DuplicateError."""
    with get_cursor(cur) as c:
        c.execute(
            "INSERT INTO users (role_id, username, password, full_name) VALUES (%s, %s, %s, %s)",
            (role_id, username, hash_password(password), full_name),
        )
        return c.lastrowid


def set_user_active(user_id: int, active: bool, cur=None) -> None:
    with get_cursor(cur) as c:
        c.execute("UPDATE users SET is_active = %s WHERE id = %s", (1 if active else 0, user_id))
