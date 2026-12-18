from database.seed_dummy import users, roles


def create_user(role_id, username, password, full_name):
    if not any(role["id"] == role_id for role in roles):
        return None
    if not all(isinstance(value, str) and value.strip()
               for value in (username, password, full_name)):
        return None
    if any(user["username"].lower() == username.strip().lower() for user in users):
        return None
    new_user = {
        "id": max((item["id"] for item in users), default=0) + 1,
        "role_id": role_id,
        "username": username.strip(),
        "password": password,
        "full_name": full_name.strip(),
        "is_active": True
    }
    users.append(new_user)
    return new_user


def get_all_users():
    return users


def get_user_by_id(user_id):
    return next((user for user in users if user["id"] == user_id), None)


def update_user(user_id, role_id=None, username=None, password=None, full_name=None):
    user = get_user_by_id(user_id)
    if user is None:
        return None
    if role_id is not None:
        if not any(role["id"] == role_id for role in roles):
            return None
        user["role_id"] = role_id
    if username is not None:
        if not isinstance(username, str) or not username.strip():
            return None
        if any(u["id"] != user_id and u["username"].lower() == username.strip().lower() for u in users):
            return None
        user["username"] = username.strip()
    if password is not None:
        if not isinstance(password, str) or not password:
            return None
        user["password"] = password
    if full_name is not None:
        if not isinstance(full_name, str) or not full_name.strip():
            return None
        user["full_name"] = full_name.strip()
    return user


def deactivate_user(user_id):
    user = get_user_by_id(user_id)
    if user is None:
        return False
    user["is_active"] = False
    return True


def authenticate_user(username, password):
    user = next((u for u in users if u["username"] == username), None)
    if user is None or not user["is_active"] or user["password"] != password:
        return None
    # Password tidak dikembalikan ke pemanggil.
    return {key: value for key, value in user.items() if key != "password"}
