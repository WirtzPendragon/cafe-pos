
roles = [
    {
        "id": 1,
        "name": "Admin",
        "description": "Mengelola seluruh sistem"
    },
    {
        "id": 2,
        "name": "Kasir",
        "description": "Mengelola transaksi penjualan"
    },
    {
        "id": 3,
        "name": "Manager",
        "description": "Mengelola operasional coffee shop"
    }
]


users = [
    {
        "id": 1,
        "role_id": 1,
        "username": "admin",
        "password": "123456",
        "full_name": "Administrator",
        "is_active": True,
        "create_at": "2026-12-02 10:00:00"
    },
    {
        "id": 2,
        "role_id": 2,
        "username": "kasir01",
        "password": "kasir01job",
        "full_name": "Kasir Pertama",
        "is_active": True,
        "create_at": "2026-12-02 10:00:00"
    },
    {
        "id": 3,
        "role_id": 2,
        "username": "kasir02",
        "password": "kasir02job",
        "full_name": "Kasir Kedua",
        "is_active": True,
        "create_at": "2026-12-01 07:00:00"
    }
]


shifts = [
    {
        "id": 1,
        "user_id": 2,
        "start_time": "2026-12-02 08:00:00",
        "end_time": None,
        "opening_cash": 200000,
        "closing_cash": 0,
        "total_sales": 0,
        "total_transactions": 0,
        "status": "open",
        "notes": "Shift pagi"
    },
    {
        "id": 2,
        "user_id": 3,
        "start_time": "2026-12-01 08:00:00",
        "end_time": "2026-12-01 16:00:00",
        "opening_cash": 200000,
        "closing_cash": 750000,
        "total_sales": 550000,
        "total_transactions": 25,
        "status": "closed",
        "notes": "Shift pagi selesai"
    }
]

categories = [
    {
        "id": 1,
        "name": "Coffee",
        "description": "Menu minuman kopi"
    },
    {
        "id": 2,
        "name": "Non-Coffee",
        "description": "Menu minuman tanpa kopi"
    },
    {
        "id": 3,
        "name": "Food",
        "description": "Menu makanan"
    },
    {
        "id": 4,
        "name": "Snack",
        "description": "Menu makanan ringan"
    }
]

products = [
    {
        "id": 1,
        "category_id": 1,
        "name": "Espresso",
        "description": "Kopi espresso klasik",
        "price": 15000,
        "stock": 50,
        "is_available": True
    },
    {
        "id": 2,
        "category_id": 1,
        "name": "Cappuccino",
        "description": "Espresso dengan susu dan foam",
        "price": 22000,
        "stock": 40,
        "is_available": True
    },
    {
        "id": 3,
        "category_id": 2,
        "name": "Matcha Latte",
        "description": "Minuman matcha dengan susu",
        "price": 25000,
        "stock": 30,
        "is_available": True
    },
    {
        "id": 4,
        "category_id": 2,
        "name": "Chocolate",
        "description": "Minuman cokelat dengan susu",
        "price": 22000,
        "stock": 35,
        "is_available": True
    },
    {
        "id": 5,
        "category_id": 3,
        "name": "Chicken Rice",
        "description": "Nasi dengan ayam",
        "price": 28000,
        "stock": 20,
        "is_available": True
    },
    {
        "id": 6,
        "category_id": 4,
        "name": "French Fries",
        "description": "Kentang goreng",
        "price": 18000,
        "stock": 25,
        "is_available": True
    },
    {
        "id": 7,
        "category_id": 4,
        "name": "Onion Rings",
        "description": "Camilan bawang bombai goreng",
        "price": 20000,
        "stock": 20,
        "is_available": True
    }
]

discounts = [
    {
        "id": 1,
        "name": "Promo Opening",
        "description": "Diskon pembukaan coffee shop",
        "discount_type": "percentage",
        "discount_value": 10,
        "min_purchase": 50000,
        "start_date": "2026-12-01",
        "end_date": "2026-12-31",
        "is_active": True
    },
    {
        "id": 2,
        "name": "Promo Akhir Tahun",
        "description": "Potongan harga akhir tahun",
        "discount_type": "fixed",
        "discount_value": 5000,
        "min_purchase": 30000,
        "start_date": "2026-12-20",
        "end_date": "2026-12-31",
        "is_active": True
    },
    {
        "id": 3,
        "name": "Promo Weekend",
        "description": "Diskon khusus akhir pekan",
        "discount_type": "percentage",
        "discount_value": 15,
        "min_purchase": 75000,
        "start_date": "2026-12-01",
        "end_date": "2026-12-31",
        "is_active": True
    }
]

payment_methods = [
    {
        "id": 1,
        "name": "Cash",
        "description": "Pembayaran menggunakan uang tunai",
        "is_active": True
    },
    {
        "id": 2,
        "name": "QRIS",
        "description": "Pembayaran menggunakan QRIS",
        "is_active": True
    },
    {
        "id": 3,
        "name": "Debit Card",
        "description": "Pembayaran menggunakan kartu debit",
        "is_active": True
    },
    {
        "id": 4,
        "name": "Transfer Bank",
        "description": "Pembayaran melalui transfer bank",
        "is_active": True
    },
    {
        "id": 5,
        "name": "E-Wallet",
        "description": "Pembayaran menggunakan dompet digital",
        "is_active": True
    }
]

customers = [
    {
        "id": 1,
        "name": "Made Adi",
        "phone": "081234567801",
        "email": "madeadi@gmail.com",
        "address": "Denpasar"
    },
    {
        "id": 2,
        "name": "Budi Santoso",
        "phone": "081234567802",
        "email": "budi@gmail.com",
        "address": "Badung"
    },
    {
        "id": 3,
        "name": "Ayu Lestari",
        "phone": "081234567803",
        "email": "ayu@gmail.com",
        "address": "Gianyar"
    },
    {
        "id": 4,
        "name": "Komang Wijaya",
        "phone": "081234567804",
        "email": None,
        "address": "Tabanan"
    },
    {
        "id": 5,
        "name": "Putu Maharani",
        "phone": "081234567805",
        "email": "putu@gmail.com",
        "address": "Klungkung"
    }
]

transactions = [
    {
        "id": 1,
        "user_id": 2,
        "shift_id": 1,
        "customer_id": 1,
        "discount_id": None,
        "total_price": 37000,
        "payment_method_id": 1,
        "status": "completed",
        "created_at": "2026-12-02 09:30:00"
    },
    {
        "id": 2,
        "user_id": 2,
        "shift_id": 1,
        "customer_id": 2,
        "discount_id": 1,
        "total_price": 45000,
        "payment_method_id": 2,
        "status": "completed",
        "created_at": "2026-12-02 10:15:00"
    },
    {
        "id": 3,
        "user_id": 3,
        "shift_id": 2,
        "customer_id": None,
        "discount_id": None,
        "total_price": 28000,
        "payment_method_id": 1,
        "status": "completed",
        "created_at": "2026-12-02 11:00:00"
    }
]