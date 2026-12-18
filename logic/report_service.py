from database.seed_dummy import transactions, shifts

def get_daily_report(report_date):
    """
    Mengambil laporan harian berdasarkan tanggal.
    """
    daily_transactions = [
        transaction
        for transaction in transactions
        if transaction["created_at"].startswith(report_date)
        and transaction["status"] == "completed"
    ]

    total_sales = sum(
        transaction["total_price"]
        for transaction in daily_transactions
    )

    total_transactions = len(daily_transactions)

    return {
        "date": report_date,
        "total_sales": total_sales,
        "total_transactions": total_transactions,
        "transactions": daily_transactions

    }

def get_shift_report(shift_id):
    """
    Mengambil laporan penjualan berdasarkan shift.
    """

    shift = next(
        (s for s in shifts if s["id"] == shift_id),
        None
    )

    if shift is None:
        return None

    shift_transactions = [
        transaction
        for transaction in transactions
        if transaction["shift_id"] == shift_id
        and transaction["status"] == "completed"
    ]

    total_sales = sum(
        transaction["total_price"]
        for transaction in shift_transactions
    )

    total_transactions = len(shift_transactions)

    return {
        "shift_id": shift_id,
        "user_id": shift["user_id"],
        "status": shift["status"],
        "total_sales": total_sales,
        "total_transactions": total_transactions,
        "transactions": shift_transactions
    }