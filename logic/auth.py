"""Autentikasi via MySQL (database.user_repo)."""
from database import user_repo


def login(username, password):
    """
    Validasi username & password di database.
    Return dict user (+ role) tanpa password, atau None.
    """
    row = user_repo.verify_login(username, password)
    if row is None:
        return None
    return {
        "id": row["id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "role_id": row["role_id"],
        "role": row["role"],
        "is_active": bool(row["is_active"]),
    }


def check_role(user_id, required_role):
    user = user_repo.get_user_by_id(user_id)
    if user is None or not user["is_active"]:
        return False
    return str(user["role"]).lower() == str(required_role).lower()
