"""Entry point aplikasi Cafe POS (TUI).

Jalankan:
    python main.py

Mode data:
    USE_MOCK=true  (default di .env) -> data dummy di memory
    USE_MOCK=false -> MySQL (lihat README / database/seed.py)
"""
from __future__ import annotations

from logic.auth import login
from logic.product_service import get_all_categories, get_products_by_category
from logic.shift_service import get_active_shift
from ui.components import error, pause, screen, success
from ui.screens.dashboard import main_menu
from ui.screens.kasir import buat_keranjang_baru, kasir_screen, render_cart
from ui.screens.laporan import laporan_screen
from ui.screens.login import login_screen
from ui.screens.product import product_screen
from ui.screens.shift import shift_screen
from ui.theme import console


def run() -> None:
    keranjang_aktif = buat_keranjang_baru()
    user_login = login_screen(login)

    if user_login is None:
        return

    while True:
        menu_dipilih = main_menu(user_login)

        if menu_dipilih == "logout":
            console.print("  [muted]Berhasil logout. Sampai jumpa![/]")
            break

        if menu_dipilih == "kasir":
            shift_aktif = get_active_shift(user_login["id"])
            if shift_aktif is None:
                error("Belum ada shift aktif. Silakan buka shift dulu di menu Buka / Tutup Shift.")
                pause()
                continue

            hasil_cart = kasir_screen(
                get_all_categories,
                get_products_by_category,
                keranjang_aktif,
            )
            if hasil_cart is not None:
                screen("Transaksi Kasir", "Ringkasan Keranjang")
                render_cart(hasil_cart)
                success("Keranjang tersimpan dan siap lanjut ke pembayaran.")
                pause()
            continue

        if menu_dipilih == "shift":
            shift_screen(user_login)
            continue

        if menu_dipilih == "produk":
            product_screen()
            continue

        if menu_dipilih == "laporan":
            laporan_screen()
            continue

        if menu_dipilih == "user":
            console.print("\n  [muted]Menu Kelola User belum disambungkan di UI (logic sudah ada di logic/users.py).[/]")
            pause()
            continue

        console.print(f"\n  [muted]Menu '{menu_dipilih}' belum disambungkan.[/]")
        pause()


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        console.print("\n  [muted]Aplikasi dihentikan.[/]")
