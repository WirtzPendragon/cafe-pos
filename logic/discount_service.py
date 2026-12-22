"""Layanan diskon via MySQL: validasi, hitung potongan, dan hitung tagihan."""
from datetime import date

from database import discount_repo

PERSEN_PPN = 11


def hitung_potongan(diskon, subtotal):
    """Nominal potongan dalam rupiah. Tidak pernah lebih besar dari subtotal."""
    if diskon is None:
        return 0
    if diskon["type"] == "percentage":
        potongan = int(subtotal * diskon["value"] / 100)
    else:
        potongan = int(diskon["value"])
    return min(potongan, int(subtotal))


def hitung_tagihan(subtotal, diskon=None):
    """Satu-satunya rumus tagihan: PPN dihitung SETELAH diskon."""
    potongan = hitung_potongan(diskon, subtotal)
    kena_pajak = subtotal - potongan
    pajak = int(kena_pajak * PERSEN_PPN / 100)
    return {
        "subtotal": subtotal,
        "discount_amount": potongan,
        "taxable_amount": kena_pajak,
        "tax_amount": pajak,
        "total": kena_pajak + pajak,
    }


def get_available_discounts(subtotal):
    """Diskon aktif, masih dalam masa berlaku, dan minimal belanjanya terpenuhi."""
    return [d for d in discount_repo.get_active_discounts()
            if subtotal >= d["min_purchase"]]


def get_usable_discount(discount_id, subtotal):
    """Diskon dengan id itu kalau boleh dipakai sekarang, selain itu None."""
    return next((d for d in get_available_discounts(subtotal) if d["id"] == discount_id), None)


def get_all_discounts():
    return discount_repo.get_all_discounts()


def get_discount_by_id(discount_id):
    return discount_repo.get_discount_by_id(discount_id)


def _validasi(name, discount_type, value, min_purchase, start_date, end_date):
    """Lempar ValueError berisi pesan yang bisa langsung ditampilkan."""
    if not name or not name.strip():
        raise ValueError("Nama diskon tidak boleh kosong.")
    if len(name.strip()) > 100:
        raise ValueError("Nama diskon maksimal 100 karakter.")
    if discount_type not in ("percentage", "fixed"):
        raise ValueError("Tipe diskon tidak valid.")
    if value <= 0:
        raise ValueError("Nilai diskon harus lebih dari 0.")
    if discount_type == "percentage" and value > 100:
        raise ValueError("Diskon persen maksimal 100.")
    if min_purchase < 0:
        raise ValueError("Minimal belanja tidak boleh minus.")
    try:
        start = date.fromisoformat(str(start_date)) if start_date else None
        end = date.fromisoformat(str(end_date)) if end_date else None
    except ValueError:
        raise ValueError("Format tanggal harus YYYY-MM-DD.") from None
    if start and end and end < start:
        raise ValueError("Tanggal selesai tidak boleh sebelum tanggal mulai.")
    return (name.strip(), discount_type, value, min_purchase,
            start.isoformat() if start else None, end.isoformat() if end else None)


def add_discount(name, discount_type, value, min_purchase=0, start_date=None, end_date=None):
    data = _validasi(name, discount_type, value, min_purchase, start_date, end_date)
    return discount_repo.create_discount(*data)


def edit_discount(discount_id, name, discount_type, value, min_purchase, start_date, end_date):
    data = _validasi(name, discount_type, value, min_purchase, start_date, end_date)
    discount_repo.update_discount(discount_id, *data)


def set_discount_active(discount_id, is_active):
    discount_repo.set_active(discount_id, is_active)


def delete_discount(discount_id):
    """Diskon yang sudah dipakai transaksi tidak boleh dihapus (riwayat harus utuh)."""
    if discount_repo.is_used(discount_id):
        raise ValueError("Diskon sudah dipakai di transaksi. Nonaktifkan saja.")
    discount_repo.delete_discount(discount_id)
