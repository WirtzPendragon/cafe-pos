from rich.table import Table

from ui.components import buat_panel, error, pause, screen, success
from ui.theme import console

# daftar semua menu beserta role mana aja yang boleh akses
DAFTAR_MENU = [
    ("kasir", "Transaksi Kasir", ["Kasir"]),
    ("shift", "Buka / Tutup Shift", ["Kasir"]),
    ("produk", "Kelola Produk", ["Admin", "Manager"]),
    ("diskon", "Kelola Diskon", ["Admin"]),
    ("laporan", "Laporan Penjualan", ["Admin", "Manager"]),
    ("user", "Kelola User", ["Admin"]),
]


# def buat nyaring menu apa aja yang muncul sesuai role yang login
def menu_for(role):
    hasil_menu = []
    for kode, nama_menu, daftar_role in DAFTAR_MENU:
        # kalau role user yang login ada di daftar izin menu ini, masukin menunya
        if role in daftar_role:
            hasil_menu.append((kode, nama_menu))
    return hasil_menu


# def pembantu buat ambil nama lengkap dan role baik dari dict maupun object
def ambil_info_user(user):
    # cek kalau data user dikirim dalam bentuk dictionary
    if isinstance(user, dict):
        nama = user.get("full_name", "User")
        role = user.get("role", "Kasir")
    else:
        # kalau bentuknya object class User biasa
        nama = user.full_name
        role = user.role
    return nama, role


# def buat gambar tabel menu utama di terminal terus balikin kode menu yang dipilih
def main_menu(user):
    nama_user, role_user = ambil_info_user(user)
    items = menu_for(role_user)
    items.append(("logout", "Logout"))

    while True:
        screen("Menu Utama", f"{nama_user} [{role_user}]")

        tabel_menu = Table(show_header=False, box=None, padding=(0, 2))
        tabel_menu.add_column("No", style="key", no_wrap=True)
        tabel_menu.add_column("Nama Menu")

        nomor = 1
        for kode, label in items:
            # kalau menunya logout, kasih jarak baris kosong biar agak misah di bawah
            if kode == "logout":
                tabel_menu.add_row("", "")
                tabel_menu.add_row(f"[{nomor}]", f"[muted]{label}[/]")
            else:
                tabel_menu.add_row(f"[{nomor}]", label)
            nomor = nomor + 1

        console.print(buat_panel(tabel_menu, judul="MENU UTAMA"))
        pilihan = console.input(f"  [key]Pilih menu (1-{len(items)})[/] > ").strip()

        # cek dulu apakah ketikan user murni angka semua
        if pilihan.isdigit():
            angka = int(pilihan)
            # cek apakah angkanya sesuai rentang nomor menu yang tampil
            if angka >= 1 and angka <= len(items):
                # dikurangi 1 karena nomor menu mulai dari 1 tapi index list mulai dari 0, [0] buat ambil kodenya aja
                kode_terpilih = items[angka - 1][0]
                return kode_terpilih

        error("Pilihan tidak valid.")
        console.input("  [muted]Tekan Enter untuk coba lagi...[/]")


# bagian bawah ini buat ngejalanin alur lengkap: python -m ui.screens.dashboard
# akun dummy dari logic/dummy_data.py: kasir01 / kasir01job, kasir02 / kasir02job, admin / 123456
if __name__ == "__main__":
    from logic.auth import login
    from logic.product_service import get_all_categories, get_products_by_category
    from logic.shift_service import get_active_shift
    from ui.screens.kasir import buat_keranjang_baru, kasir_screen, render_cart
    from ui.screens.login import login_screen
    from ui.screens.shift import shift_screen
    from ui.screens.product import product_screen
    from ui.screens.laporan import laporan_screen

    keranjang_aktif = buat_keranjang_baru()
    user_login = login_screen(login)

    # kalau login berhasil (nggak None), baru masuk ke perulangan menu utama
    if user_login is not None:
        while True:
            menu_dipilih = main_menu(user_login)
            # kalau pilih logout, hentikan perulangan biar keluar program
            if menu_dipilih == "logout":
                console.print("  [muted]Berhasil logout.[/]")
                break
            # kalau pilih kasir, cek dulu shift aktifnya terus buka layar kategori & produk
            elif menu_dipilih == "kasir":
                shift_aktif = get_active_shift(user_login["id"])
                # kalau kasir belum punya shift open, arahkan buka shift dulu sesuai flowchart
                if shift_aktif is None:
                    error("Belum ada shift aktif. Silakan buka shift dulu di menu Buka / Tutup Shift.")
                    pause()
                    continue

                hasil_cart = kasir_screen(
                    get_all_categories,
                    get_products_by_category,
                    keranjang_aktif,
                )
                # kalau kasir lanjut bayar (nggak batal balik ke menu), tampilkan ringkasan
                if hasil_cart is not None:
                    screen("Transaksi Kasir", "Ringkasan Awal Keranjang")
                    render_cart(hasil_cart)
                    success("Keranjang tersimpan dan siap lanjut ke pembayaran.")
                    pause()
            # kalau pilih shift, buka layar buka/tutup shift dan riwayat transaksi
            elif menu_dipilih == "shift":
                shift_screen(user_login)
            # kalau pilih produk, buka layar manajemen produk
            elif menu_dipilih == "produk":
                product_screen()
            # kalau pilih laporan, buka layar laporan penjualan singkat
            elif menu_dipilih == "laporan":
                laporan_screen()
            else:
                # kalau pilih menu lain yang belum dikerjakan di tahap ini
                console.print(f"\n  [muted]Menu '{menu_dipilih}' belum disambungkan.[/]")
                pause()
