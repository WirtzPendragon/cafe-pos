
from datetime import datetime
from database.seed_dummy import shifts, transactions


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
    Menutup shift dan menghitung total transaksi.
    """

    # Cari shift aktif
    active_shift = None

    for shift in shifts:
        if shift["id"] == shift_id and shift["status"] == "open":
            active_shift = shift
            break

    # Validasi jika tidak ada shift aktif
    if active_shift is None:
        return None

    # Mengambil transaksi yang sudah selesai
    shift_transactions = [
        transaction
        for transaction in transactions
        if transaction["shift_id"] == shift_id
        and transaction["status"] == "completed"
    ]

    # Menghitung total penjualan
    total_sales = sum(
        transaction["total_price"]
        for transaction in shift_transactions
    )

    # Menghitung jumlah transaksi
    total_transactions = len(shift_transactions)

    # Update data shift
    active_shift["total_sales"] = total_sales
    active_shift["total_transactions"] = total_transactions
    active_shift["closing_cash"] = closing_cash
    active_shift["end_time"] = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    active_shift["notes"] = notes
    active_shift["status"] = "closed"

    return {
        "shift_id": active_shift["id"],
        "user_id": active_shift["user_id"],
        "total_sales": active_shift["total_sales"],
        "total_transactions": active_shift["total_transactions"],
        "opening_cash": active_shift["opening_cash"],
        "closing_cash": active_shift["closing_cash"],
        "notes": active_shift["notes"],
        "status": active_shift["status"]
    }


def get_active_shift(user_id):
    """
    Mengambil shift aktif berdasarkan user_id.
    """

    for shift in shifts:
        if shift["user_id"] == user_id and shift["status"] == "open":
            return shift

    return None
