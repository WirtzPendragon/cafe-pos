
from datetime import date
from database.seed_dummy import discounts, transactions


def create_discount(name, discount_type, discount_value, start_date, end_date):
    if not isinstance(name, str) or not name.strip():
        return None

    if discount_type not in ("percentage", "fixed"):
        return None

    if (
        isinstance(discount_value, bool)
        or not isinstance(discount_value, (int, float))
        or discount_value <= 0
    ):
        return None

    if discount_type == "percentage" and discount_value > 100:
        return None

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except (TypeError, ValueError):
        return None

    if end < start:
        return None

    item = {
        "id": max((d["id"] for d in discounts), default=0) + 1,
        "name": name.strip(),
        "description": None,
        "discount_type": discount_type,
        "discount_value": discount_value,
        "min_purchase": 0,
        "start_date": start_date,
        "end_date": end_date,
        "is_active": True
    }

    discounts.append(item)
    return item


def get_all_discounts():
    return discounts


def get_discount_by_id(discount_id):
    return next(
        (d for d in discounts if d["id"] == discount_id),
        None
    )


def update_discount(
    discount_id,
    name=None,
    discount_type=None,
    discount_value=None,
    start_date=None,
    end_date=None
):
    item = get_discount_by_id(discount_id)

    if item is None:
        return None

    new_type = (
        discount_type
        if discount_type is not None
        else item["discount_type"]
    )

    new_value = (
        discount_value
        if discount_value is not None
        else item["discount_value"]
    )

    if new_type not in ("percentage", "fixed"):
        return None

    if (
        isinstance(new_value, bool)
        or not isinstance(new_value, (int, float))
        or new_value <= 0
    ):
        return None

    if new_type == "percentage" and new_value > 100:
        return None

    new_start = (
        start_date if start_date is not None else item["start_date"]
    )

    new_end = (
        end_date if end_date is not None else item["end_date"]
    )

    try:
        start = date.fromisoformat(new_start)
        end = date.fromisoformat(new_end)
    except (TypeError, ValueError):
        return None

    if end < start:
        return None

    if name is not None:
        if not isinstance(name, str) or not name.strip():
            return None
        item["name"] = name.strip()

    item.update({
        "discount_type": new_type,
        "discount_value": new_value,
        "start_date": new_start,
        "end_date": new_end
    })

    return item


def delete_discount(discount_id):
    item = get_discount_by_id(discount_id)

    if item is None:
        return False

    # Diskon tidak bisa dihapus jika sudah digunakan transaksi
    if any(t["discount_id"] == discount_id for t in transactions):
        return False

    discounts.remove(item)
    return True


def apply_discount(discount_id, total_price):
    item = get_discount_by_id(discount_id)

    if item is None or not item.get("is_active", True):
        return None

    if (
        isinstance(total_price, bool)
        or not isinstance(total_price, (int, float))
        or total_price < 0
    ):
        return None

    today = date.today()

    try:
        start = date.fromisoformat(item["start_date"])
        end = date.fromisoformat(item["end_date"])
    except (TypeError, ValueError):
        return None

    # Cek masa berlaku dan minimal pembelian
    if not start <= today <= end:
        return None

    if total_price < item.get("min_purchase", 0):
        return None

    # Hitung potongan harga
    if item["discount_type"] == "percentage":
        discount_amount = total_price * item["discount_value"] / 100
    elif item["discount_type"] == "fixed":
        discount_amount = item["discount_value"]
    else:
        return None

    final_price = max(0, total_price - discount_amount)

    return final_price
