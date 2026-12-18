
from database.seed_dummy import customers, transactions


def create_customer(name, phone, email=None, address=None):
    if not isinstance(name, str) or not name.strip():
        return None

    if not isinstance(phone, str) or not phone.strip():
        return None

    name = name.strip()
    phone = phone.strip()

    # Cek nomor telepon duplikat
    if any(c["phone"] == phone for c in customers):
        return None

    customer = {
        "id": max((c["id"] for c in customers), default=0) + 1,
        "name": name,
        "phone": phone,
        "email": email,
        "address": address
    }

    customers.append(customer)
    return customer


def get_all_customers():
    return customers


def get_customer_by_id(customer_id):
    return next(
        (c for c in customers if c["id"] == customer_id),
        None
    )


def get_customer_by_phone(phone):
    if not isinstance(phone, str):
        return None

    phone = phone.strip()

    return next(
        (c for c in customers if c["phone"] == phone),
        None
    )


def update_customer(customer_id, name=None, phone=None, email=None, address=None):
    customer = get_customer_by_id(customer_id)

    if customer is None:
        return None

    if name is not None:
        if not isinstance(name, str) or not name.strip():
            return None
        customer["name"] = name.strip()

    if phone is not None:
        if not isinstance(phone, str) or not phone.strip():
            return None

        phone = phone.strip()

        # Cek nomor telepon duplikat
        if any(
            c["id"] != customer_id and c["phone"] == phone
            for c in customers
        ):
            return None

        customer["phone"] = phone

    if email is not None:
        customer["email"] = email

    if address is not None:
        customer["address"] = address

    return customer


def delete_customer(customer_id):
    customer = get_customer_by_id(customer_id)

    if customer is None:
        return False

    # Pelanggan tidak bisa dihapus jika sudah memiliki transaksi
    if any(t["customer_id"] == customer_id for t in transactions):
        return False

    customers.remove(customer)
    return True
