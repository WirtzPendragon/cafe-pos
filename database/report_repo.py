from decimal import Decimal

from database.connection import fetch_one


def get_total_sales_by_shift(shift_id: int) -> Decimal:
    """Total penjualan satu shift. Dihitung langsung dari tabel transactions,
    jadi akurat juga untuk shift yang masih buka. Return 0 kalau belum ada transaksi."""
    row = fetch_one(
        "SELECT COALESCE(SUM(total), 0) AS total_sales "
        "FROM transactions WHERE shift_id = %s",
        (shift_id,),
    )
    return Decimal(row["total_sales"])


def get_total_sales_today() -> Decimal:
    """Total penjualan hari ini (semua shift). Return 0 kalau belum ada transaksi."""
    row = fetch_one(
        "SELECT COALESCE(SUM(total), 0) AS total_sales FROM transactions "
        "WHERE created_at >= CURDATE() AND created_at < CURDATE() + INTERVAL 1 DAY"
    )
    return Decimal(row["total_sales"])