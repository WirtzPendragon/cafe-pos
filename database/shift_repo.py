from decimal import Decimal
from typing import Optional

from database.connection import execute, fetch_one
from models.entities import Shift

_COLUMNS = ("id, user_id, start_time, end_time, opening_cash, closing_cash, "
            "total_sales, total_transactions, status, notes")


def _to_shift(row) -> Shift:
    return Shift(
        id=row["id"],
        user_id=row["user_id"],
        start_time=row["start_time"],
        opening_cash=row["opening_cash"],
        status=row["status"],
        end_time=row["end_time"],
        closing_cash=row["closing_cash"],
        total_sales=row["total_sales"],
        total_transactions=row["total_transactions"],
        notes=row["notes"] or "",
    )


def _get_shift(shift_id: int) -> Shift:
    row = fetch_one(f"SELECT {_COLUMNS} FROM shifts WHERE id = %s", (shift_id,))
    if row is None:
        raise ValueError(f"Shift {shift_id} tidak ditemukan")
    return _to_shift(row)


def get_open_shift(user_id: int) -> Optional[Shift]:
    """Shift berstatus 'open' milik user itu, atau None."""
    row = fetch_one(
        f"SELECT {_COLUMNS} FROM shifts WHERE user_id = %s AND status = 'open' "
        "ORDER BY start_time DESC LIMIT 1",
        (user_id,),
    )
    return _to_shift(row) if row else None


def open_shift(user_id: int, opening_cash: Decimal) -> Shift:
    """Buat shift baru (status 'open', start_time = sekarang)."""
    new_id, _ = execute(
        "INSERT INTO shifts (user_id, start_time, opening_cash, status) "
        "VALUES (%s, NOW(), %s, 'open')",
        (user_id, opening_cash),
    )
    return _get_shift(new_id)


def close_shift(shift_id: int, closing_cash: Decimal, notes: str = "") -> Shift:
    """Tutup shift: isi end_time, closing_cash, notes, status 'closed', dan hitung ulang
    total_sales + total_transactions dari tabel transactions (sumber kebenaran)."""
    _, affected = execute(
        "UPDATE shifts SET "
        "  end_time = NOW(), "
        "  closing_cash = %s, "
        "  notes = %s, "
        "  status = 'closed', "
        "  total_sales = (SELECT COALESCE(SUM(total), 0) FROM transactions WHERE shift_id = %s), "
        "  total_transactions = (SELECT COUNT(*) FROM transactions WHERE shift_id = %s) "
        "WHERE id = %s AND status = 'open'",
        (closing_cash, notes or None, shift_id, shift_id, shift_id),
    )
    if affected == 0:
        raise ValueError(f"Shift {shift_id} tidak ditemukan atau sudah ditutup")
    return _get_shift(shift_id)
