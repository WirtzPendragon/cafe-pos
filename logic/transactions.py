from datetime import datetime
from database.seed_dummy import transactions, users, shifts, customers, discounts, payment_methods, transaction_details


def create_transaction(user_id, shift_id, customer_id=None, discount_id=None):
    user = next((u for u in users if u["id"] == user_id and u["is_active"]), None)
    shift = next((s for s in shifts if s["id"] == shift_id and s["status"] == "open"), None)
    if user is None or shift is None or shift["user_id"] != user_id:
        return None
    if customer_id is not None and not any(c["id"] == customer_id for c in customers):
        return None
    if discount_id is not None and not any(d["id"] == discount_id and d.get("is_active", True) for d in discounts):
        return None
    transaction = {
        "id": max((t["id"] for t in transactions), default=0) + 1,
        "user_id": user_id, "shift_id": shift_id, "customer_id": customer_id,
        "discount_id": discount_id, "total_price": 0,
        "payment_method_id": None, "status": "pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    transactions.append(transaction)
    return transaction


def get_all_transactions():
    return transactions


def get_transaction_by_id(transaction_id):
    return next((t for t in transactions if t["id"] == transaction_id), None)


def get_transactions_by_user(user_id):
    return [t for t in transactions if t["user_id"] == user_id]


def get_transactions_by_shift(shift_id):
    return [t for t in transactions if t["shift_id"] == shift_id]


def update_transaction(transaction_id, customer_id=None, discount_id=None, status=None):
    transaction = get_transaction_by_id(transaction_id)
    if transaction is None:
        return None
    if customer_id is not None:
        if not any(c["id"] == customer_id for c in customers):
            return None
        transaction["customer_id"] = customer_id
    if discount_id is not None:
        if discount_id != 0 and not any(d["id"] == discount_id and d.get("is_active", True) for d in discounts):
            return None
        transaction["discount_id"] = None if discount_id == 0 else discount_id
    if status is not None:
        if status not in ("pending", "completed", "cancelled"):
            return None
        transaction["status"] = status
    return transaction


def delete_transaction(transaction_id):
    transaction = get_transaction_by_id(transaction_id)
    if transaction is None or transaction["status"] == "completed":
        return False
    transaction_details[:] = [d for d in transaction_details if d["transaction_id"] != transaction_id]
    transactions.remove(transaction)
    return True


def calculate_transaction_total(transaction_id):
    transaction = get_transaction_by_id(transaction_id)
    if transaction is None:
        return None
    details = [d for d in transaction_details if d["transaction_id"] == transaction_id]
    total = sum(d["subtotal"] for d in details)
    transaction["total_price"] = total
    return total
