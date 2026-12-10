import os
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP

import bcrypt
import pymysql
from dotenv import load_dotenv

load_dotenv()

TAX_RATE = Decimal("11.00")

TABLE_REVERSE = [
    "transaction_items", "transactions", "customers", "payment_methods", 
    "discounts", "products", "categories", "shifts", "users", "roles",
]


def connect():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "cafe_pos_db"),
        charset="utf8mb4",
    )


def hash_pw(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def money(x) -> Decimal:
        return Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def insert(cur, sql, params) -> int:
    cur.execute(sql, params)
    return cur.lastrowid


def reset(cur):
    for t in TABLE_REVERSE:
        cur.execute(f"DELETE FROM {t}")
        cur.execute(f"ALTER TABLE {t} AUTO_INCREMENT = 1")


def seed(cur):
    today = date.today()
    yesterday = today - timedelta(days=1)

    # ---------------------------------------------------------- roles
    role = {}
    for name, desc in [
        ("Admin", "Mengelola user, produk, dan seluruh pengaturan"),
        ("Kasir", "Melayani penjualan dan membuka/menutup shift"),
        ("Manager", "Melihat laporan dan memantau operasional"),
    ]:
        role[name] = insert(cur, "INSERT INTO roles (name, description) VALUES (%s,%s)", (name, desc))

    # ---------------------------------------------------------- users
    user = {}
    for username, pw, full, r in [
        ("admin", "admin123", "Administrator", "Admin"),
        ("manager", "manager123", "Budi Manager", "Manager"),
        ("kasir1", "kasir123", "Ayu Kasir", "Kasir"),
        ("kasir2", "kasir123", "Wayan Kasir", "Kasir"),
    ]:
        user[username] = insert(
            cur,
            "INSERT INTO users (role_id, username, password, full_name) VALUES (%s,%s,%s,%s)",
            (role[r], username, hash_pw(pw), full),
        )
    # ---------------------------------------------------------- categories
    cat = {}
    for name, desc in[
        ("Coffee", "Minuman berbahan dasar kopi"),
        ("Non-Coffee", "Minuman tanpa kopi"),
        ("Food", "Makanan berat"),
        ("Snack", "Makanan ringan"),
    ]:
        cat[name] = insert (cur, "INSERT INTO categories (name, description) VALUES (%s,%s)", (name, desc))

    # ---------------------------------------------------------- products
    prod = {}
    stock_left = {}
    for c, name, price, cost, stock,  avail in [
        ("Coffee", "Espresso", 18000, 7000, 100, 1),
        ("Coffee", "Americano", 20000, 8000, 100, 1),
        ("Coffee", "Cafe Latte", 28000, 11000, 80, 1), 
        ("Coffee", "Cappuccino", 28000, 11000, 80, 1),
        ("Coffee", "Kopi Susu Gula Aren", 25000, 10000, 90, 1),
        ("Non-Coffee", "Matcha Latte", 30000, 13000, 60, 1),
        ("Non-Coffee", "Chocolate", 27000, 11000, 60, 1),
        ("Non-Coffee", "Lemon Tea", 18000, 6000, 70, 1),
        ("Food", "Nasi Goreng", 32000, 15000, 50, 1),
        ("Food", "Chicken Katsu Rice", 33000, 14000, 40, 1),
        ("Food", "Spaghetti Aglio Olio", 33000, 14000, 40, 1),
        ("Snack", "French Fries", 20000, 8000, 60, 1),
        ("Snack", "Pisang Goreng", 15000, 6000, 50, 1),
        ("Snack", "Croissant", 22000, 10000, 0, 0),
    ]:
        pid = insert(
            cur,
            "INSERT INTO products (category_id, name, price, cost, stock, is_available, description) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (cat[c], name, price, cost, stock, avail, f"{name} khas cafe"),
        )
        prod[name] = (pid, Decimal(price))
        stock_left[name] = stock
    
    # ------------------------------------------------------- discounts
    disc = {}       # nama -> (id, type, value, min_purchase)
    for name, typ, val, minp, active, start, end in [
        ("Member 10%", "percentage", 10, 0, 1, today - timedelta(days=30), today + timedelta(days=330)),
        ("Promo Hari Ini", "fixed", 5000, 30000, 1, today, today),
        ("Diskon Akhir Pekan 15%", "percentage", 15, 50000, 1, today - timedelta(days=7), today + timedelta(days=60)),
        ("Promo Lama", "fixed", 10000, 40000, 0, today - timedelta(days=90), today - timedelta(days=60)),
    ]:
        did = insert(
            cur,
            "INSERT INTO discounts (name, type, value, min_purchase, is_active, start_date, end_date) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (name, typ, val, minp, active, start, end),
        )
        disc[name] = (did, typ, Decimal(val), Decimal(minp))
    
    # ------------------------------------------------ payment_methods
    pay = {}
    for name in ["Cash", "QRIS", "Transfer", "Debit"]:
        pay[name] = insert(cur, "INSERT INTO payment_methods (name) VALUES (%s)", (name,))
    
    # ------------------------------------------------------- customers
    cust = {}
    for name, phone, email in [
        ("Rina Pratiwi", "081234567801", "rina@example.com"),
        ("Komang Adi", "081234567802", None),
        ("Dewi Lestari", "081234567803", "dewi@example.com"),
        ("Made Surya", "081234567804", None),
    ]:
        cust[phone] = insert(
            cur, "INSERT INTO customers (name, phone, email) VALUES (%s,%s,%s)", (name, phone, email)
        )
    
    # ---------------------------------------------------------- shifts
    shift_y = insert(
        cur,
        "INSERT INTO shifts (user_id, start_time, opening_cash) VALUES (%s,%s,%s)",
        (user["kasir1"], datetime.combine(today, datetime.min.time()).replace(hour=8), 200000),
    )
    shift_t = insert(
        cur,
        "INSERT INTO shifts (user_id, start_time, opening_cash) VALUES (%s,%s,%s)",
        (user["kasir2"], datetime.combine(today, datetime.min.time()).replace(hour=8), 150000),
    )
    shift_info = {
        shift_y: {"user": user["kasir1"], "day": yesterday, "opening": Decimal("200000"),
                "sales": Decimal("0"), "count": 0, "cash": Decimal ("0")},
        shift_t: {"user": user["kasir2"], "day": today, "opening": Decimal("150000"),
                "sales": Decimal("0"), "count": 0, "cash": Decimal("0")},
    }
    
    # ---------------------------------------------------- transactions
    # (shift, jam, [(produk, qty)], diskon, no HP member, metode bayar)
    sales = [
        (shift_y, 9, [("Cafe Latte", 2), ("French Fries", 1)], None, None, "Cash"),
        (shift_y, 10, [("Kopi Susu Gula Aren", 1)], None, None, "QRIS"),
        (shift_y, 12, [("Nasi Goreng",2), ("Lemon Tea", 2)], "Member 10%", "081234567801", "Cash"),
        (shift_y, 13, [("Chicken Katsu Rice",1), ("Americano", 1)], "Promo Hari Ini", None, "Debit"),
        (shift_y, 15, [("Matcha Latte",2), ("Pisang Goreng",2), ("Espresso", 1)], 
        "Diskon Akhir Pekan 15%", "081234567803", "Transfer"),
        (shift_y, 16, [("Cappuccino", 1)], None, None, "Cash"),
        (shift_t, 9, [("Espresso", 2), ("Pisang Goreng", 1)], None, None, "Cash"),
        (shift_t, 11, [("Spaghetti Aglio Olio", 1), ("Chocolate", 1)], "Member 10%", "081234567802", "QRIS"),
        (shift_t, 14, [("Cafe Latte", 1), ("French Fries", 2), ("Lemon Tea", 1)], None, None, "Cash"),
    ]
    
    daily_counter = {}
    for shift_id, hour, items, disc_name, phone, method in sales:
        info = shift_info[shift_id]
        day = info["day"]
        n = daily_counter.get(day, 0) + 1
        daily_counter[day] = n
        invoice = f"INV-{day:%Y%m%d}-{n:04d}"

        lines = []
        subtotal = Decimal ("0")
        for pname, qty in items:
            if stock_left[pname] < qty:
                raise RuntimeError(f"Stok {pname} tidak cukup untuk data dummy")
            pid, price = prod[pname]
            line_sub = money(price * qty)
            lines.append((pid, qty, price, line_sub))
            subtotal += line_sub
            stock_left[pname] -= qty
        
        discount_id, discount_amount = None, Decimal("0")
        if disc_name:
            discount_id, typ, val, minp = disc[disc_name]
            if subtotal < minp:
                raise RuntimeError(f"{invoice}: subtotal dibawah min_purchase {disc_name}")
            discount_amount = money(subtotal * val / 100) if typ == "percentage" else money(val)
    
        taxable = money(subtotal - discount_amount)
        tax = money(taxable * TAX_RATE / 100)
        total =  money(taxable + tax)

        if method == "Cash":    # bayar pakai uang pas ke atas kelipatan 5.000
            paid = money((total / 5000).to_integral_value(rounding=ROUND_CEILING) * 5000)
        else:
            paid = total
        change = money(paid - total)
        
        trx_id = insert(
            cur,
            "INSERT INTO transactions (shift_id, user_id, invoice_number, subtotal, discount_id, "
            "discount_amount, taxable_amount, tax_rate, tax_amount, total, customer_id, "
            "payment_method_id, paid_amount, change_amount, created_at, notes) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (shift_id, info["user"], invoice, subtotal, discount_id, discount_amount, taxable,
            TAX_RATE, tax, total, cust.get(phone) if phone else None, pay[method], paid, change,
            datetime.combine(day, datetime.min.time()).replace(hour=hour, minute=15), None),
        )
        for pid, qty, price, line_sub in lines:
            cur.execute(
                "INSERT INTO transaction_items (transaction_id, product_id, quantity, price, subtotal) "
                "VALUES (%s,%s,%s,%s,%s)",
                (trx_id, pid, qty, price, line_sub),
            )
            cur.execute("UPDATE products SET stock = stock - %s WHERE id = %s", (qty, pid))
    
        info["sales"] += total
        info["count"] += 1
        if method == "Cash":
            info["cash"] += total
    # --------------------------------------------- rekap shift
    y = shift_info[shift_y]
    cur.execute(
        "UPDATE shifts SET end_time=%s, closing_cash=%s, total_sales=%s, total_transactions=%s, "
        "status='closed', notes=%s WHERE id=%s",
        (datetime.combine(y["day"], datetime.min.time()).replace(hour=17),
        money(y["opening"] + y["cash"]), money(y["sales"]), y["count"], "Shift lancar", shift_y),
    )
    t = shift_info[shift_t]
    cur.execute(
    "UPDATE shifts SET total_sales=%s, total_transactions=%s WHERE id=%s",
    (money(t["sales"]), t["count"], shift_t),
    )

    return {"transaksi": len(sales), "produk": len(prod), "user": len(user)}
def main():
    do_reset = "--reset" in sys.argv
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute ("SELECT COUNT(*) FROM roles")
            if cur.fetchone()[0] > 0 and not do_reset:
                print("Database sudah berisi data, seed dilewati.")
                print("pakai --reset kalau mau menghapus semua data lalu mengisi ulang.")
                return
            if do_reset:
                print("Menghapus semua data lama ...")
                reset(cur)
            info = seed(cur)
            conn.commit()
            print(f"Seed berhasil: {info['user']} user, {info['produk']} produk, "
                  f"{info['transaksi']} transaksi.")
    except Exception as e:
        conn.rollback()
        print(f"Seed GAGAL, perubahan dibatakalkan: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
