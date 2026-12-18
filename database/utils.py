"""Fungsi bantu kecil untuk tanggal."""
from datetime import date, datetime, time, timedelta
from typing import Optional, Union

DateLike = Union[date, datetime, str, None]


def to_date(value: DateLike = None) -> date:
    """None -> hari ini; str 'YYYY-MM-DD' / datetime -> date."""
    if value is None:
        return date.today()
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def day_range(value: DateLike = None) -> tuple[datetime, datetime]:
    """Rentang satu hari: (00:00 hari itu, 00:00 hari berikutnya). Pakai `>= awal AND < akhir`."""
    d = to_date(value)
    start = datetime.combine(d, time.min)
    return start, start + timedelta(days=1)
