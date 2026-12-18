from database.seed_dummy import roles, users


def create_role(name, description):
    if not isinstance(name, str) or not name.strip():
        return None
    if any(role["name"].lower() == name.strip().lower() for role in roles):
        return None
    new_role = {
        "id": max((item["id"] for item in roles), default=0) + 1,
        "name": name.strip(),
        "description": description
    }
    roles.append(new_role)
    return new_role


def get_all_roles():
    return roles


def get_role_by_id(role_id):
    return next((role for role in roles if role["id"] == role_id), None)


def update_role(role_id, name=None, description=None):
    role = get_role_by_id(role_id)
    if role is None:
        return None
    if name is not None:
        if not isinstance(name, str) or not name.strip():
            return None
        if any(r["id"] != role_id and r["name"].lower() == name.strip().lower() for r in roles):
            return None
        role["name"] = name.strip()
    if description is not None:
        role["description"] = description
    return role


def delete_role(role_id):
    role = get_role_by_id(role_id)
    if role is None or any(user["role_id"] == role_id for user in users):
        return False
    roles.remove(role)
    return True
