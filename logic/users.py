"""Logic kelola user (lewat database/user_repo.py dan role_repo.py).

Nama fungsi dan aturan validasinya sama seperti versi data dummy.
Hasil user berupa dict: id, role_id, role (nama role), username, full_name, is_active, created_at.
Password / hash TIDAK PERNAH dikembalikan.
"""
from database import role_repo, user_repo
from database.errors import DuplicateError


def _tampil(user):
    """Rapikan satu baris user dari database (is_active jadi bool)."""
    if user is None:
        return None
    user = dict(user)
    user["is_active"] = bool(user["is_active"])
    return user


def _role_ada(role_id):
    return (
        isinstance(role_id, int)
        and not isinstance(role_id, bool)
        and role_repo.get_role_by_id(role_id) is not None
    )


def _username_dipakai(username, kecuali_id=None):
    return any(
        u["id"] != kecuali_id and u["username"].lower() == username.strip().lower()
        for u in user_repo.get_all_users()
    )


def create_user(role_id, username, password, full_name):
    if not _role_ada(role_id):
        return None
    if not all(isinstance(value, str) and value.strip()
               for value in (username, password, full_name)):
        return None
    if _username_dipakai(username):
        return None
    try:
        new_id = user_repo.create_user(role_id, username.strip(), password, full_name.strip())
    except DuplicateError:
        return None
    return get_user_by_id(new_id)


def get_all_users():
    return [_tampil(u) for u in user_repo.get_all_users()]


def get_user_by_id(user_id):
    return _tampil(user_repo.get_user_by_id(user_id))


def update_user(user_id, role_id=None, username=None, password=None, full_name=None):
    if get_user_by_id(user_id) is None:
        return None
    if role_id is not None and not _role_ada(role_id):
        return None
    if username is not None:
        if not isinstance(username, str) or not username.strip():
            return None
        if _username_dipakai(username, kecuali_id=user_id):
            return None
        username = username.strip()
    if password is not None:
        if not isinstance(password, str) or not password:
            return None
    if full_name is not None:
        if not isinstance(full_name, str) or not full_name.strip():
            return None
        full_name = full_name.strip()
    try:
        user_repo.update_user(user_id, role_id=role_id, username=username,
                              password=password, full_name=full_name)
    except DuplicateError:
        return None
    return get_user_by_id(user_id)


def deactivate_user(user_id):
    if get_user_by_id(user_id) is None:
        return False
    user_repo.set_user_active(user_id, False)
    return True


def activate_user(user_id):
    """Aktifkan lagi user yang dinonaktifkan."""
    if get_user_by_id(user_id) is None:
        return False
    user_repo.set_user_active(user_id, True)
    return True


def authenticate_user(username, password):
    # Password tidak dikembalikan ke pemanggil.
    return _tampil(user_repo.verify_login(username, password))
