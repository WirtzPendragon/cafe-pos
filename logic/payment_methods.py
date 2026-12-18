
from database.seed_dummy import payment_methods, transactions


def create_payment_method(name, description=None):
    if not isinstance(name, str) or not name.strip():
        return None

    name = name.strip()

    # Cek nama metode pembayaran duplikat
    if any(p["name"].lower() == name.lower() for p in payment_methods):
        return None

    method = {
        "id": max((p["id"] for p in payment_methods), default=0) + 1,
        "name": name,
        "description": description,
        "is_active": True
    }

    payment_methods.append(method)
    return method


def get_all_payment_methods():
    return payment_methods


def get_payment_method_by_id(payment_method_id):
    return next(
        (p for p in payment_methods if p["id"] == payment_method_id),
        None
    )


def update_payment_method(payment_method_id, name=None, description=None):
    method = get_payment_method_by_id(payment_method_id)

    if method is None:
        return None

    if name is not None:
        if not isinstance(name, str) or not name.strip():
            return None

        name = name.strip()

        # Cek nama duplikat selain data yang sedang diubah
        if any(
            p["id"] != payment_method_id
            and p["name"].lower() == name.lower()
            for p in payment_methods
        ):
            return None

        method["name"] = name

    if description is not None:
        method["description"] = description

    return method


def delete_payment_method(payment_method_id):
    method = get_payment_method_by_id(payment_method_id)

    if method is None:
        return False

    # Metode pembayaran tidak bisa dihapus jika sudah digunakan
    if any(
        t["payment_method_id"] == payment_method_id
        for t in transactions
    ):
        return False

    payment_methods.remove(method)
    return True
