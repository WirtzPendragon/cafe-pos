"""Exception khusus database, supaya logic/UI bisa menangkap error dengan jelas.

Contoh di logic:
    try:
        repo.save_transaction(trx)
    except InsufficientStockError as e:
        tampilkan_pesan(str(e))
"""


class DatabaseError(Exception):
    """Error umum database (gagal konek, query salah, dll)."""


class NotFoundError(DatabaseError):
    """Data yang dicari tidak ada."""


class DuplicateError(DatabaseError):
    """Data ganda (mis. username atau nomor invoice sudah dipakai)."""


class InsufficientStockError(DatabaseError):
    """Stok produk tidak cukup."""


class ShiftError(DatabaseError):
    """Aturan shift dilanggar (mis. buka shift dobel, transaksi di shift tertutup)."""
