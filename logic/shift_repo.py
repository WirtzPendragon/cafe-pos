"""Query tabel `shifts`."""
from datetime import datetime
from decimal import Decimal
from typing import Optional

from database.connection import get_cursor
from database.errors import NotFoundError, ShiftError
from database.utils import DateLike, day_range


# Kolom ditulis eksplisit (bukan SELECT *) supaya kunci dict SELALU huruf kecil,
# walaupun tabel lama di MySQL pemakai masih bernama `STATUS` dst.
_COLS = ("id, user_id, start_time, end_time, opening_cash, closing_cash, "
         "total_sales, total_transactions, status, notes")
_COLS_S = ", ".join(f"s.{c.strip()}" for c in _COLS.split(","))


def get_shift_by_id(shift_id: int, cur=None) -> Optional[dict]:
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLS} FROM shifts WHERE id = %s", (shift_id,))
        return c.fetchone()


def get_active_shift(user_id: Optional[int] = None, cur=None) -> Optional[dict]:
    """Shift berstatus 'open'. Kalau user_id diisi, hanya milik user itu."""
    sql, params = f"SELECT {_COLS} FROM shifts WHERE status = 'open'", []
    if user_id is not None:
        sql += " AND user_id = %s"
        params.append(user_id)
    sql += " ORDER BY start_time DESC, id DESC LIMIT 1"
    with get_cursor(cur) as c:
        c.execute(sql, params)
        return c.fetchone()


def open_shift(user_id: int, opening_cash, cur=None) -> dict:
    """Buka shift baru. Ditolak (ShiftError) kalau user masih punya shift terbuka."""
    with get_cursor(cur) as c:
        if get_active_shift(user_id, cur=c):
            raise ShiftError("User ini masih punya shift yang terbuka. Tutup dulu sebelum membuka yang baru.")
        c.execute(
            "INSERT INTO shifts (user_id, start_time, opening_cash, status) VALUES (%s, %s, %s, 'open')",
            (user_id, datetime.now(), opening_cash),
        )
        return get_shift_by_id(c.lastrowid, cur=c)


def close_shift(shift_id: int, closing_cash, notes: str = "",
                total_sales=None, total_transactions=None, cur=None) -> dict:
    """Tutup shift. Kalau total_sales / total_transactions tidak diisi, dihitung dari tabel transactions."""
    with get_cursor(cur) as c:
        shift = get_shift_by_id(shift_id, cur=c)
        if shift is None:
            raise NotFoundError(f"Shift #{shift_id} tidak ditemukan.")
        if shift["status"] != "open":
            raise ShiftError(f"Shift #{shift_id} sudah ditutup.")

        if total_sales is None or total_transactions is None:
            c.execute("SELECT COALESCE(SUM(total), 0) AS sales, COUNT(*) AS n "
                      "FROM transactions WHERE shift_id = %s", (shift_id,))
            row = c.fetchone()
            if total_sales is None:
                total_sales = row["sales"]
            if total_transactions is None:
                total_transactions = row["n"]

        c.execute(
            "UPDATE shifts SET end_time = %s, closing_cash = %s, total_sales = %s, "
            "total_transactions = %s, status = 'closed', notes = %s WHERE id = %s",
            (datetime.now(), closing_cash, total_sales, total_transactions, notes, shift_id),
        )
        return get_shift_by_id(shift_id, cur=c)


def add_sales(shift_id: int, amount, cur=None) -> None:
    """Tambah total_sales dan total_transactions (+1) di shift yang MASIH TERBUKA.
    Dipakai saat menyimpan transaksi. Shift tertutup / tidak ada -> ShiftError."""
    with get_cursor(cur) as c:
        c.execute(
            "UPDATE shifts SET total_sales = total_sales + %s, total_transactions = total_transactions + 1 "
            "WHERE id = %s AND status = 'open'",
            (amount, shift_id),
        )
        if c.rowcount == 0:
            raise ShiftError(f"Shift #{shift_id} tidak ditemukan atau sudah ditutup, transaksi tidak bisa disimpan.")


def get_shifts_by_date(on_date: DateLike = None, cur=None) -> list[dict]:
    """Semua shift yang DIMULAI pada tanggal itu (default hari ini), untuk laporan."""
    start, end = day_range(on_date)
    with get_cursor(cur) as c:
        c.execute(f"SELECT {_COLS_S}, u.full_name AS cashier FROM shifts s JOIN users u ON u.id = s.user_id "
                  "WHERE s.start_time >= %s AND s.start_time < %s ORDER BY s.start_time", (start, end))
        return c.fetchall()

