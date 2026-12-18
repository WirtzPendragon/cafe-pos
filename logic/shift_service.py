"""Layanan shift via MySQL."""
from database import shift_repo
from database.errors import NotFoundError, ShiftError


def open_shift(user_id, opening_cash):
    try:
        return shift_repo.open_shift(user_id, opening_cash)
    except ShiftError:
        return None


def close_shift(shift_id, closing_cash, notes=None):
    try:
        return shift_repo.close_shift(shift_id, closing_cash, notes=notes or "")
    except (ShiftError, NotFoundError):
        return None


def get_active_shift(user_id):
    return shift_repo.get_active_shift(user_id)
