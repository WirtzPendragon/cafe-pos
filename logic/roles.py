"""Logic kelola role (lewat database/role_repo.py). Nama fungsi sama seperti versi data dummy."""
from database import role_repo
from database.errors import DuplicateError


def _nama_dipakai(name, kecuali_id=None):
    return any(
        r["id"] != kecuali_id and r["name"].lower() == name.strip().lower()
        for r in role_repo.get_all_roles()
    )


def create_role(name, description):
    if not isinstance(name, str) or not name.strip():
        return None
    if _nama_dipakai(name):
        return None
    try:
        new_id = role_repo.create_role(name.strip(), description)
    except DuplicateError:
        return None
    return get_role_by_id(new_id)


def get_all_roles():
    return role_repo.get_all_roles()


def get_role_by_id(role_id):
    return role_repo.get_role_by_id(role_id)


def update_role(role_id, name=None, description=None):
    if get_role_by_id(role_id) is None:
        return None
    if name is not None:
        if not isinstance(name, str) or not name.strip():
            return None
        if _nama_dipakai(name, kecuali_id=role_id):
            return None
        name = name.strip()
    try:
        role_repo.update_role(role_id, name=name, description=description)
    except DuplicateError:
        return None
    return get_role_by_id(role_id)


def delete_role(role_id):
    if get_role_by_id(role_id) is None or role_repo.count_users_with_role(role_id) > 0:
        return False
    role_repo.delete_role(role_id)
    return True
