from datetime import datetime
from database.seed_dummy import shifts, transactions, users


def open_shift(user_id, opening_cash):
    if not any(u["id"] == user_id and u["is_active"] for u in users):
        return None
    if isinstance(opening_cash, bool) or not isinstance(opening_cash, (int, float)) or opening_cash < 0:
        return None
    if get_active_shift(user_id) is not None:
        return None
    shift = {
        "id": max((s["id"] for s in shifts), default=0) + 1,
        "user_id": user_id,
        "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "end_time": None, "opening_cash": opening_cash, "closing_cash": 0,
        "total_sales": 0, "total_transactions": 0,
        "status": "open", "notes": None
    }
    shifts.append(shift)
    return shift


def close_shift(shift_id, closing_cash):
    shift = get_shift_by_id(shift_id)
    if shift is None or shift["status"] != "open":
        return None
    completed = [t for t in transactions
                 if t["shift_id"] == shift_id and t["status"] == "completed"]
    shift["total_sales"] = sum(t["total_price"] for t in completed)
    shift["total_transactions"] = len(completed)
    shift["closing_cash"] = closing_cash
    shift["end_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    shift["status"] = "closed"
    return shift


def get_all_shifts():
    return shifts


def get_shift_by_id(shift_id):
    return next((s for s in shifts if s["id"] == shift_id), None)


def get_active_shift(user_id):
    return next((s for s in shifts if s["user_id"] == user_id and s["status"] == "open"), None)


def update_shift_notes(shift_id, notes):
    shift = get_shift_by_id(shift_id)
    if shift is None:
        return None
    shift["notes"] = notes
    return shift
