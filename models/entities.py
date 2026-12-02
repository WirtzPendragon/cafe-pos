from dataclass import dataclass, field
from datetime import date, datetime
from decimal import Decimal
rom typing import Optional

@dataclass
class Role:
    id: int
    name: str
    description: str = ""

@dataclass
class User:
    id: int
    role_id: int
    role: str                               # nama role (hasil JOIN roles), misalnya "Admin", "Kasir", "Manager"
    username: str
    full_name: str
    is_active: bool = True
    created_at: Optional[datetime] = None
    #NOTE: password hash gak disini nanti ambil dari Repository.get_user_credentials() biar gak kebawa ke UI.

@dataclass
class Category:
    id: int
    name: str                         # Coffee, Non-Coffee, Food, Snack
    description: str = ""


@dataclass
class Product:
    id: int
    category_id: int
    name: str
    price: Decimal                    # harga jual
    cost: Decimal = Decimal("0")      # harga modal
    stock: int = 0
    is_available: bool = True
    description: str = ""


@dataclass
class Discount:
    id: int
    name: str                         # "Member 10%", "Promo Hari Ini"
    type: str                         # "percentage" | "fixed"
    value: Decimal                    # 10 (=10%) atau 5000 (=Rp5.000)
    min_purchase: Decimal = Decimal("0")
    is_active: bool = True
    start_date: Optional[date] = None
    end_date: Optional[date] = None


@dataclass
class PaymentMethod:
    id: int
    name: str                         # Cash, QRIS, Transfer, Debit
    is_active: bool = True


@dataclass
class Customer:
    id: int
    name: str
    phone: str = ""
    email: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class Shift:
    id: int
    user_id: int                      # kasir yang membuka shift
    start_time: datetime
    opening_cash: Decimal
    status: str = "open"              # "open" | "closed"
    end_time: Optional[datetime] = None
    closing_cash: Optional[Decimal] = None
    total_sales: Decimal = Decimal("0")
    total_transactions: int = 0
    notes: str = ""

@dataclass
class TransactionItem:
    product_id: int
    quantity: int
    price: Decimal                    # harga SAAT transaksi (bukan harga produk sekarang)
    subtotal: Decimal                 # price * quantity
    id: int = 0
    transaction_id: int = 0
    product_name: str = ""            # bantu tampilan/struk (hasil JOIN products)


@dataclass
class Transaction:
    shift_id: int
    user_id: int
    invoice_number: str               # INV-YYYYMMDD-0001
    subtotal: Decimal                 # total sebelum diskon
    discount_amount: Decimal          # nominal diskon
    taxable_amount: Decimal           # subtotal - discount_amount
    tax_rate: Decimal                 # 11.00 (PPN 11%)
    tax_amount: Decimal
    total: Decimal                    # grand total setelah diskon + pajak
    payment_method_id: int
    paid_amount: Decimal              # uang dari pelanggan
    change_amount: Decimal            # kembalian
    id: int = 0
    discount_id: Optional[int] = None
    customer_id: Optional[int] = None  # None = pelanggan umum
    created_at: Optional[datetime] = None
    notes: str = ""
    items: list[TransactionItem] = field(default_factory=list)


@dataclass
class CartItem:
    """Satu baris di keranjang; belum masuk database."""
    product: Product
    quantity: int

    @property
    def subtotal(self) -> Decimal:
        return self.product.price * self.quantity


@dataclass
class CartSummary:
    """Hasil hitung keranjang; dipakai untuk mengisi Transaction."""
    subtotal: Decimal
    discount_amount: Decimal
    taxable_amount: Decimal
    tax_rate: Decimal
    tax_amount: Decimal
    total: Decimal