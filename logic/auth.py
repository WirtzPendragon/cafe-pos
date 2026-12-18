
from database.seed_dummy import users, roles


def login(username, password):
    """
    Memvalidasi username dan password.
    Mengembalikan data user jika login berhasil.
    """

    for user in users:
        if user["username"] == username and user["password"] == password:

            # Memeriksa status akun
            if not user["is_active"]:
                return None

            # Mencari role berdasarkan role_id
            role = next(
                (r for r in roles if r["id"] == user["role_id"]),
                None
            )

            if role is None:
                return None

            # Mengembalikan data user tanpa password
            return {
                "id": user["id"],
                "username": user["username"],
                "full_name": user["full_name"],
                "role_id": user["role_id"],
                "role": role["name"],
                "is_active": user["is_active"]
            }

    return None


def check_role(user_id, required_role):
    """
    Memeriksa apakah user memiliki role yang dibutuhkan.
    """

    for user in users:
        if user["id"] == user_id and user["is_active"]:

            role = next(
                (r for r in roles if r["id"] == user["role_id"]),
                None
            )

            if role and role["name"].lower() == required_role.lower():
                return True

    return False
