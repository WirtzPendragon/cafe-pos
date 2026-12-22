from rich import box
from rich.table import Table

from logic.product_service import add_product, get_all_categories, get_all_products
from ui.components import buat_panel, error, pause, screen, success
from ui.screens.kasir import format_rupiah
from ui.theme import console

# def pembantu buat nyari nama kategori berdasarkan category_id produk
def cari_nama_kategori(id_kat, daftar_kategori):
    for kat in daftar_kategori:
        # kalau id kategori cocok, kembalikan namanya
        if kat["id"] == id_kat:
            return kat["name"]
    return "-"


# def buat nampilin form input tambah produk sederhana
def tambah_produk_form(daftar_kategori):
    screen("Kelola Produk", "Tambah Produk Baru")

    teks_kat = ""
    for kat in daftar_kategori:
        teks_kat = teks_kat + f"[key][{kat['id']}][/] {kat['name']}   "
    console.print(buat_panel(teks_kat.strip(), judul="PILIHAN ID KATEGORI"))

    nama = console.input("  [key]Nama produk baru (0 batal)[/] > ").strip()
    # kalau ketik 0 atau kosong, batalkan tambah produk
    if nama == "0" or nama == "":
        return

    kat_input = console.input("  [key]ID Kategori[/] > ").strip()
    harga_input = console.input("  [key]Harga jual (Rp)[/] > ").strip()
    stok_input = console.input("  [key]Stok awal[/] > ").strip()
    ket = console.input("  [key]Deskripsi singkat (opsional)[/] > ").strip()

    # pastikan id kategori, harga, dan stok diisi angka semua
    if not kat_input.isdigit() or not harga_input.isdigit() or not stok_input.isdigit():
        error("ID kategori, harga, dan stok harus berupa angka.")
        pause()
        return

    hasil = add_product(nama, int(kat_input), int(harga_input), int(stok_input), ket)
    # kalau hasil None berarti validasi gagal (id kategori salah atau harga <= 0)
    if hasil is None:
        error("Gagal menambah produk. Pastikan ID kategori benar dan harga > 0.")
    else:
        success(f"Produk '{nama}' berhasil ditambahkan.")
    pause()


# def utama buat nampilin tabel daftar semua produk dan menu tambah produk
def product_screen():
    while True:
        daftar_produk = get_all_products()
        daftar_kategori = get_all_categories()
        screen("Kelola Produk", f"Total: {len(daftar_produk)} produk")

        tabel = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
        tabel.add_column("ID", style="key", no_wrap=True)
        tabel.add_column("Nama Produk", ratio=1)
        tabel.add_column("Kategori")
        tabel.add_column("Harga", justify="right")
        tabel.add_column("Stok", justify="right")

        for prod in daftar_produk:
            nama_kat = cari_nama_kategori(prod["category_id"], daftar_kategori)
            tabel.add_row(
                f"#{prod['id']}",
                prod["name"],
                nama_kat,
                format_rupiah(prod["price"]),
                str(prod["stock"]),
            )

        console.print(
            buat_panel(
                tabel,
                judul="DAFTAR PRODUK",
                catatan_bawah="[1] Tambah Produk · [0] Menu Utama",
            )
        )
        aksi = console.input("  [key]Pilih aksi (1 / 0)[/] > ").strip()

        # kalau ketik 0 kembali ke menu utama, kalau 1 buka form tambah produk
        if aksi == "0":
            return
        elif aksi == "1":
            tambah_produk_form(daftar_kategori)
        else:
            error("Pilihan tidak valid.")
            pause()