from datetime import date

from rich import box
from rich.markup import escape
from rich.table import Table

from logic.discount_service import (add_discount, delete_discount, edit_discount,
                                    get_all_discounts, get_discount_by_id,
                                    set_discount_active)
from ui.components import buat_panel, error, pause, screen, success
from ui.screens.kasir import format_rupiah, label_nilai_diskon
from ui.theme import console


# def buat nulis status diskon berdasarkan is_active dan tanggal berlakunya
def status_diskon(diskon):
    hari_ini = date.today()
    if not diskon["is_active"]:
        return "[muted]Nonaktif[/]"
    if diskon["start_date"] and diskon["start_date"] > hari_ini:
        return "[key]Terjadwal[/]"
    if diskon["end_date"] and diskon["end_date"] < hari_ini:
        return "[err]Berakhir[/]"
    return "[ok]Aktif[/]"


def label_minimal(diskon):
    if not diskon["min_purchase"]:
        return ""
    return f"\n[muted]min {format_rupiah(diskon['min_purchase'])}[/]"


def periode_diskon(diskon):
    if not diskon["start_date"] and not diskon["end_date"]:
        return "Selalu"
    return f"{diskon['start_date'] or '...'}\ns/d {diskon['end_date'] or '...'}"


# def buat nanya satu isian. Kalau lagi ubah data, Enter = pakai nilai lama
def tanya(label, lama=None):
    info = "" if lama is None else f" [muted](Enter = {escape(str(lama))})[/]"
    isi = console.input(f"  [key]{label}[/]{info} > ").strip()
    if isi == "" and lama is not None:
        return str(lama)
    return isi


# def form tambah / ubah diskon (lama=None berarti tambah baru)
def form_diskon(lama=None):
    screen("Kelola Diskon", "Tambah Diskon" if lama is None else f"Ubah Diskon #{lama['id']}")

    nama = tanya("Nama diskon (0 batal)", lama and lama["name"])
    if nama == "0":
        return

    tipe_lama = None
    if lama is not None:
        tipe_lama = "1" if lama["type"] == "percentage" else "2"
    pilih_tipe = tanya("Tipe: 1 = Persen, 2 = Potongan Rupiah", tipe_lama)
    if pilih_tipe not in ("1", "2"):
        error("Tipe diskon harus 1 atau 2.")
        pause()
        return
    tipe = "percentage" if pilih_tipe == "1" else "fixed"

    nilai = tanya("Nilai diskon (persen 1-100)" if tipe == "percentage" else "Nilai potongan (Rp)",
                  None if lama is None else int(lama["value"]))
    minimal = tanya("Minimal belanja (Rp, 0 = tanpa minimal)",
                    0 if lama is None else int(lama["min_purchase"]))
    if not nilai.isdigit() or not minimal.isdigit():
        error("Nilai diskon dan minimal belanja harus berupa angka bulat.")
        pause()
        return

    # tanggal boleh kosong = tanpa batas; ketik - buat ngehapus tanggal lama
    console.print("  [muted]Tanggal boleh dikosongkan. Ketik - untuk menghapus tanggal lama.[/]")
    mulai = tanya("Tanggal mulai YYYY-MM-DD", lama and lama["start_date"])
    selesai = tanya("Tanggal selesai YYYY-MM-DD", lama and lama["end_date"])
    mulai = None if mulai in ("", "-") else mulai
    selesai = None if selesai in ("", "-") else selesai

    try:
        data = (nama, tipe, int(nilai), int(minimal), mulai, selesai)
        if lama is None:
            add_discount(*data)
            success(f"Diskon '{escape(nama)}' berhasil ditambahkan.")
        else:
            edit_discount(lama["id"], *data)
            success(f"Diskon '{escape(nama)}' berhasil diubah.")
    except Exception as e:
        error(f"Gagal menyimpan diskon: {e}")
    pause()


# def buat minta ID diskon, balikin datanya atau None kalau batal / tidak ada
def minta_diskon(keterangan):
    id_input = console.input(f"  [key]ID diskon yang {keterangan} (0 batal)[/] > ").strip()
    if id_input in ("", "0"):
        return None
    diskon = get_discount_by_id(int(id_input)) if id_input.isdigit() else None
    if diskon is None:
        error("Diskon tidak ditemukan.")
        pause()
    return diskon


# def utama buat nampilin daftar diskon dan menu aksinya
def discount_screen():
    while True:
        daftar = get_all_discounts()
        screen("Kelola Diskon", f"Total: {len(daftar)} diskon")

        tabel = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
        tabel.add_column("ID", style="key", no_wrap=True)
        tabel.add_column("Nama", ratio=1)
        tabel.add_column("Nilai", justify="right", no_wrap=True)
        tabel.add_column("Periode")
        tabel.add_column("Status", no_wrap=True)

        for d in daftar:
            tabel.add_row(
                f"#{d['id']}",
                escape(d["name"]),
                label_nilai_diskon(d) + label_minimal(d),
                periode_diskon(d),
                status_diskon(d),
            )

        console.print(
            buat_panel(
                tabel,
                judul="DAFTAR DISKON",
                catatan_bawah="[1] Tambah · [2] Ubah · [3] Aktif/Nonaktif · [4] Hapus · [0] Menu",
            )
        )
        aksi = console.input("  [key]Pilih aksi (1 / 2 / 3 / 4 / 0)[/] > ").strip()

        if aksi == "0":
            return
        elif aksi == "1":
            form_diskon()
        elif aksi == "2":
            diskon = minta_diskon("diubah")
            if diskon:
                form_diskon(diskon)
        elif aksi == "3":
            diskon = minta_diskon("diaktifkan / dinonaktifkan")
            if diskon:
                baru = not diskon["is_active"]
                set_discount_active(diskon["id"], baru)
                success(f"Diskon '{escape(diskon['name'])}' {'diaktifkan' if baru else 'dinonaktifkan'}.")
                pause()
        elif aksi == "4":
            diskon = minta_diskon("dihapus")
            if diskon:
                yakin = console.input(f"  [key]Yakin hapus '{escape(diskon['name'])}'? (y/n)[/] > ").strip().lower()
                if yakin == "y":
                    try:
                        delete_discount(diskon["id"])
                        success("Diskon dihapus.")
                    except Exception as e:
                        error(str(e))
                    pause()
        else:
            error("Pilihan tidak valid.")
            pause()
