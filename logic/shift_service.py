
from datetime import datetime
from .dummy_data import shifts


def open_shift(user_id, opening_cash):
    """
    Membuka shift baru untuk kasir.
    """

    # Cek apakah kasir masih memiliki shift aktif
    if get_active_shift(user_id) is not None:
        return None

    # Membuat ID shift baru
    new_id = max(
        [shift["id"] for shift in shifts],
        default=0
    ) + 1

    new_shift = {
        "id": new_id,
        "user_id": user_id,
        "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "end_time": None,
        "opening_cash": opening_cash,
        "closing_cash": 0,
        "total_sales": 0,
        "total_transactions": 0,
        "status": "open",
        "notes": None
    }

    shifts.append(new_shift)

    return new_shift


def close_shift(shift_id, closing_cash, notes=None):
    """
    Menutup shift kasir.
    """

    for shift in shifts:
        if shift["id"] == shift_id and shift["status"] == "open":

            shift["closing_cash"] = closing_cash
            shift["end_time"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            shift["notes"] = notes
            shift["status"] = "closed"

            return {
                "shift_id": shift["id"],
                "user_id": shift["user_id"],
                "total_sales": shift["total_sales"],
                "total_transactions": shift["total_transactions"],
                "closing_cash": shift["closing_cash"],
                "notes": shift["notes"],
                "status": shift["status"]
            }

    return None


def get_active_shift(user_id):
    """
    Mengambil shift aktif berdasarkan user_id.
    """

    for shift in shifts:
        if shift["user_id"] == user_id and shift["status"] == "open":
            return shift

    return None
