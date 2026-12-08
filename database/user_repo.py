from typing import Optional

from database.connection import fetch_all, fetch_one
from models.entities import user

_BASE = (
    "SELECT u.id, u.role, r.name AS role, u.username, u.full_name, "
    "u.id_active, u.created_at, u.password "
    "FROM users u JOIN roles  r ON r.id = u.role_id"
)


def _to_user(row) -> User:
    return User(
        id=row["id"],
        role_id=row["role_id"],
        role=row["role"],
        username=row["username"],
        full_name=row["full_name"],
        is_active=bool(row["is_active"]),
        created_at=row["created_at"],
    )


def get_user_credentials(username: str) -> Optional[tuple[User, str]]:
    """Return (User, password_hash) untuk username itu, atau None kalau tidak ada.
    pengecekan is_active dilakukan di logic."""
    row = fetch_one(_BASE + " WHERE u.username = %s", (username,))
    if row is None:
        return None
    return _to_user(row), row["password"]


def list_users() -> list[User]:
    """Semua user, diurutkan berdasarkan id."""
    return [_to_user(r) for r in fetch_all(_BASE + " ORDER BY u.id")]