"""Laporan via MySQL."""
from database import shift_repo, transaction_repo


def _get(row, *keys, default=None):
    if not row:
        return default
    for k in keys:
        if k in row and row[k] is not None:
            return row[k]
    lower_map = {str(k).lower(): v for k, v in row.items()}
    for k in keys:
        if k.lower() in lower_map and lower_map[k.lower()] is not None:
            return lower_map[k.lower()]
    return default


def get_daily_report(report_date):
    rows = transaction_repo.get_transactions_by_date(report_date, with_items=False)
    total_sales = 0.0
    for t in rows:
        total_sales += float(_get(t, "total", "TOTAL", default=0) or 0)
    return {
        "date": report_date,
        "total_sales": total_sales,
        "total_transactions": len(rows),
        "transactions": rows,
    }


def get_shift_report(shift_id):
    shift = shift_repo.get_shift_by_id(shift_id)
    if shift is None:
        return None
    rows = transaction_repo.get_transactions_by_shift(shift_id, with_items=False)
    total_sales = 0.0
    for t in rows:
        total_sales += float(_get(t, "total", "TOTAL", default=0) or 0)
    return {
        "shift_id": shift_id,
        "user_id": _get(shift, "user_id", "USER_ID"),
        "status": _get(shift, "status", "STATUS", default=""),
        "total_sales": total_sales,
        "total_transactions": len(rows),
        "transactions": rows,
    }


def list_shifts_for_date(report_date=None):
    return shift_repo.get_shifts_by_date(report_date)