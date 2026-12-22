
from datetime import datetime
from database.connection import get_connection
from database import transaction_repo

# id metode bayar di MySQL: Cash=1, QRIS=2, Transfer=3, Debit=4
METODE_ID = {"Cash": 1, "QRIS": 2, "Transfer": 3, "Debit": 4}

def checkout(user_id, shift_id, cart, nama_metode, uang_diterima):
    subtotal = sum(item["subtotal"] for item in cart)
    pajak = int(subtotal * 11 / 100)
    total = subtotal + pajak

    data = {
        "shift_id": shift_id,
        "user_id": user_id,
        "subtotal": subtotal,
        "taxable_amount": subtotal,
        "tax_rate": 11,
        "tax_amount": pajak,
        "total": total,
        "payment_method_id": METODE_ID[nama_metode],
        "paid_amount": uang_diterima,
        "change_amount": uang_diterima - total,
    }
    items = [
        {"product_id": i["product_id"], "quantity": i["quantity"],
         "price": i["price"], "subtotal": i["subtotal"]}
        for i in cart
    ]
    return transaction_repo.save_transaction_full(data, items)

def create_transaction(user_id, shift_id, customer_id=None, discount_id=None):
    with get_connection() as conn:
        with conn.cursor() as cur:

            # Validasi user
            cur.execute(
                "SELECT id FROM users WHERE id = %s AND is_active = 1",
                (user_id,)
            )
            user = cur.fetchone()

            # Validasi shift
            cur.execute(
                """
                SELECT id, user_id
                FROM shifts
                WHERE id = %s AND status = 'open'
                """,
                (shift_id,)
            )
            shift = cur.fetchone()

            if user is None or shift is None:
                return None

            if shift["user_id"] != user_id:
                return None

            # Validasi customer
            if customer_id is not None:
                cur.execute(
                    "SELECT id FROM customers WHERE id = %s",
                    (customer_id,)
                )
                if cur.fetchone() is None:
                    return None

            # Validasi diskon
            if discount_id is not None:
                cur.execute(
                    """
                    SELECT id FROM discounts
                    WHERE id = %s AND is_active = 1
                    """,
                    (discount_id,)
                )
                if cur.fetchone() is None:
                    return None

            # Membuat transaksi
            cur.execute(
                """
                INSERT INTO transactions
                (shift_id, user_id, customer_id, discount_id,
                 subtotal, discount_amount, taxable_amount,
                 tax_rate, tax_amount, total,
                 payment_method_id, paid_amount, change_amount,
                 created_at)
                VALUES (%s, %s, %s, %s, 0, 0, 0, 11, 0, 0,
                        NULL, 0, 0, %s)
                """,
                (
                    shift_id,
                    user_id,
                    customer_id,
                    discount_id,
                    datetime.now()
                )
            )

            transaction_id = cur.lastrowid

            return {
                "id": transaction_id,
                "user_id": user_id,
                "shift_id": shift_id,
                "customer_id": customer_id,
                "discount_id": discount_id,
                "total": 0,
                "status": "pending"
            }


def get_all_transactions():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM transactions ORDER BY id")
            return cur.fetchall()


def get_transaction_by_id(transaction_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM transactions WHERE id = %s",
                (transaction_id,)
            )
            return cur.fetchone()


def get_transactions_by_user(user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM transactions WHERE user_id = %s",
                (user_id,)
            )
            return cur.fetchall()


def get_transactions_by_shift(shift_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM transactions WHERE shift_id = %s",
                (shift_id,)
            )
            return cur.fetchall()


def update_transaction(
    transaction_id,
    customer_id=None,
    discount_id=None,
    status=None
):
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                "SELECT * FROM transactions WHERE id = %s",
                (transaction_id,)
            )
            transaction = cur.fetchone()

            if transaction is None or transaction["status"] != "pending":
                return None

            if customer_id is not None:
                cur.execute(
                    "SELECT id FROM customers WHERE id = %s",
                    (customer_id,)
                )
                if cur.fetchone() is None:
                    return None

                cur.execute(
                    """
                    UPDATE transactions
                    SET customer_id = %s
                    WHERE id = %s
                    """,
                    (customer_id, transaction_id)
                )

            if discount_id is not None:
                if discount_id == 0:
                    discount_id = None
                else:
                    cur.execute(
                        """
                        SELECT id FROM discounts
                        WHERE id = %s AND is_active = 1
                        """,
                        (discount_id,)
                    )
                    if cur.fetchone() is None:
                        return None

                cur.execute(
                    """
                    UPDATE transactions
                    SET discount_id = %s
                    WHERE id = %s
                    """,
                    (discount_id, transaction_id)
                )

            if status is not None:
                if status not in ("pending", "completed", "cancelled"):
                    return None

                # Penyelesaian transaksi harus melalui checkout
                if status == "completed":
                    return None

                cur.execute(
                    """
                    UPDATE transactions
                    SET status = %s
                    WHERE id = %s
                    """,
                    (status, transaction_id)
                )

            cur.execute(
                "SELECT * FROM transactions WHERE id = %s",
                (transaction_id,)
            )
            return cur.fetchone()


def delete_transaction(transaction_id):
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                "SELECT status FROM transactions WHERE id = %s",
                (transaction_id,)
            )
            transaction = cur.fetchone()

            if transaction is None or transaction["status"] == "completed":
                return False

            cur.execute(
                "DELETE FROM transaction_items WHERE transaction_id = %s",
                (transaction_id,)
            )

            cur.execute(
                "DELETE FROM transactions WHERE id = %s",
                (transaction_id,)
            )

            return cur.rowcount > 0


def calculate_transaction_total(transaction_id):
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT SUM(subtotal) AS total
                FROM transaction_items
                WHERE transaction_id = %s
                """,
                (transaction_id,)
            )

            result = cur.fetchone()

            if result is None or result["total"] is None:
                return None

            total = result["total"]

            cur.execute(
                """
                UPDATE transactions
                SET subtotal = %s
                WHERE id = %s AND status = 'pending'
                """,
                (total, transaction_id)
            )

            return total
