from database.seed_dummy import categories, products


def create_category(name, description):
    if not isinstance(name, str) or not name.strip():
        return None
    if any(c["name"].lower() == name.strip().lower() for c in categories):
        return None
    category = {
        "id": max((c["id"] for c in categories), default=0) + 1,
        "name": name.strip(),
        "description": description
    }
    categories.append(category)
    return category


def get_all_categories():
    return categories


def get_category_by_id(category_id):
    return next((c for c in categories if c["id"] == category_id), None)


def update_category(category_id, name=None, description=None):
    category = get_category_by_id(category_id)
    if category is None:
        return None
    if name is not None:
        if not isinstance(name, str) or not name.strip():
            return None
        if any(c["id"] != category_id and c["name"].lower() == name.strip().lower()
               for c in categories):
            return None
        category["name"] = name.strip()
    if description is not None:
        category["description"] = description
    return category


def delete_category(category_id):
    category = get_category_by_id(category_id)
    if category is None or any(p["category_id"] == category_id for p in products):
        return False
    categories.remove(category)
    return True
