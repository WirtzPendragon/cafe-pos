from database.seed_dummy import transaction_details, transactions, products


def create_transaction_detail(transaction_id, product_id, quantity):
    transaction = next((t for t in transactions if t["id"] == transaction_id), None)
    product = next((p for p in products if p["id"] == product_id), None)
    if transaction is None or transaction["status"] != "pending" or product is None:
        return None
    if not product["is_available"]:
        return None
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        return None
    if product["stock"] < quantity:
        return None
    existing = next((d for d in transaction_details
                     if d["transaction_id"] == transaction_id and d["product_id"] == product_id), None)
    if existing:
        new_quantity = existing["quantity"] + quantity
        if product["stock"] < quantity:
            return None
        existing["quantity"] = new_quantity
        existing["subtotal"] = existing["unit_price"] * new_quantity
        product["stock"] -= quantity
        transaction["total_price"] = sum(
            d["subtotal"] for d in transaction_details if d["transaction_id"] == transaction_id
        )
        return existing
    detail = {
        "id": max((d["id"] for d in transaction_details), default=0) + 1,
        "transaction_id": transaction_id, "product_id": product_id,
        "quantity": quantity, "unit_price": product["price"],
        "subtotal": product["price"] * quantity
    }
    transaction_details.append(detail)
    product["stock"] -= quantity
    transaction["total_price"] = sum(
        d["subtotal"] for d in transaction_details if d["transaction_id"] == transaction_id
    )
    return detail


def get_all_transaction_details():
    return transaction_details


def get_transaction_detail_by_id(detail_id):
    return next((d for d in transaction_details if d["id"] == detail_id), None)


def get_transaction_details_by_transaction(transaction_id):
    return [d for d in transaction_details if d["transaction_id"] == transaction_id]


def update_transaction_detail(detail_id, quantity=None):
    detail = get_transaction_detail_by_id(detail_id)
    if detail is None or quantity is None:
        return detail
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        return None
    transaction = next((t for t in transactions if t["id"] == detail["transaction_id"]), None)
    product = next((p for p in products if p["id"] == detail["product_id"]), None)
    if transaction is None or transaction["status"] != "pending" or product is None:
        return None
    difference = quantity - detail["quantity"]
    if difference > product["stock"]:
        return None
    product["stock"] -= difference
    detail["quantity"] = quantity
    detail["subtotal"] = detail["unit_price"] * quantity
    transaction["total_price"] = sum(
        d["subtotal"] for d in transaction_details if d["transaction_id"] == transaction["id"]
    )
    return detail


def delete_transaction_detail(detail_id):
    detail = get_transaction_detail_by_id(detail_id)
    if detail is None:
        return False
    transaction = next((t for t in transactions if t["id"] == detail["transaction_id"]), None)
    if transaction is not None and transaction["status"] != "pending":
        return False
    product = next((p for p in products if p["id"] == detail["product_id"]), None)
    if product is not None:
        product["stock"] += detail["quantity"]
    transaction_details.remove(detail)
    if transaction is not None:
        transaction["total_price"] = sum(
            d["subtotal"] for d in transaction_details if d["transaction_id"] == transaction["id"]
        )
    return True


def calculate_subtotal(detail_id):
    detail = get_transaction_detail_by_id(detail_id)
    return None if detail is None else detail["unit_price"] * detail["quantity"]
