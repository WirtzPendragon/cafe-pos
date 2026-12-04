"""KONTRAK AKSES DATA: daftar fungsi yang HARUS ada di setiap repository.

Siapa mengisi:
  - data/mock_repo.py       -> data dummy di memori   (Doyik)
  - databases/mysql_repo.py -> query MySQL asli       (Jimmy)

Logic dan UI hanya boleh memanggil fungsi ini lewat get_repo() (services/__init__.py),
tidak boleh query database langsung. Dengan begitu pindah dari dummy ke MySQL
cukup mengubah USE_MOCK di .env.

Mau menambah / mengubah fungsi? Lewat Pull Request dan kabari seluruh tim.
"""
from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional

from models.entities import (
    Category, Customer, Discount, PaymentMethod, Product, Shift,
    Transaction, User,
)


class Repository(ABC):

    # ------------------------------------------------------------- auth
    @abstractmethod
    def get_user_credentials(self, username: str) -> Optional[tuple[User, str]]:
        """Return (User, password_hash) untuk username itu, atau None kalau tidak ada.
        User.role harus berisi NAMA role (JOIN tabel roles)."""

    @abstractmethod
    def list_users(self) -> list[User]:
        """Semua user (untuk menu Kelola User, Admin)."""

    # ---------------------------------------------------------- katalog
    @abstractmethod
    def get_categories(self) -> list[Category]:
        """Semua kategori."""

    @abstractmethod
    def get_products(self, category_id: Optional[int] = None,
                     only_available: bool = True) -> list[Product]:
        """Daftar produk. category_id=None -> semua kategori.
        only_available=True -> hanya yang is_available dan stock > 0."""

    @abstractmethod
    def get_product(self, product_id: int) -> Optional[Product]:
        """Satu produk, atau None."""

    @abstractmethod
    def add_product(self, product: Product) -> Product:
        """Tambah produk baru, return produk dengan id terisi."""

    @abstractmethod
    def update_product(self, product: Product) -> None:
        """Ubah produk berdasarkan product.id."""

    @abstractmethod
    def get_payment_methods(self) -> list[PaymentMethod]:
        """Metode bayar yang aktif."""

    @abstractmethod
    def get_active_discounts(self) -> list[Discount]:
        """Diskon yang is_active dan masih dalam rentang start_date..end_date."""

    # --------------------------------------------------------- customer
    @abstractmethod
    def find_customer_by_phone(self, phone: str) -> Optional[Customer]:
        """Cari member lewat nomor HP, atau None."""

    @abstractmethod
    def add_customer(self, name: str, phone: str = "",
                     email: Optional[str] = None) -> Customer:
        """Daftarkan pelanggan baru."""

    # ------------------------------------------------------------ shift
    @abstractmethod
    def get_open_shift(self, user_id: int) -> Optional[Shift]:
        """Shift berstatus 'open' milik user itu, atau None."""

    @abstractmethod
    def open_shift(self, user_id: int, opening_cash: Decimal) -> Shift:
        """Buat shift baru (status 'open', start_time = sekarang)."""

    @abstractmethod
    def close_shift(self, shift_id: int, closing_cash: Decimal,
                    notes: str = "") -> Shift:
        """Tutup shift: isi end_time, closing_cash, notes, status 'closed'."""

    # -------------------------------------------------------- transaksi
    @abstractmethod
    def save_transaction(self, trx: Transaction) -> Transaction:
        """Simpan transaksi + trx.items sebagai SATU unit (semua berhasil atau
        semua batal): isi transactions & transaction_items, kurangi stok produk,
        tambah shifts.total_sales dan total_transactions. Return trx dengan id."""

    @abstractmethod
    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        """Satu transaksi lengkap dengan items-nya, atau None."""

    @abstractmethod
    def list_transactions(self, shift_id: Optional[int] = None) -> list[Transaction]:
        """Riwayat transaksi, opsional difilter per shift."""

    @abstractmethod
    def count_transactions_today(self) -> int:
        """Jumlah transaksi hari ini (untuk nomor invoice INV-YYYYMMDD-0001)."""
