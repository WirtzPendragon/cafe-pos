"""Menu Utama: isi menu mengikuti role (docs/ALUR_APLIKASI.md bagian 3)."""
from rich.table import Table

from ui.components import error, screen
from ui.theme import console

# (kode, label, role yang boleh)
MENU = [
    ("kasir",   "Transaksi Kasir",    {"Admin", "Kasir"}),
    ("shift",   "Buka / Tutup Shift", {"Admin", "Kasir", "Manager"}),
    ("produk",  "Kelola Produk",      {"Admin", "Manager"}),
    ("laporan", "Laporan Penjualan",  {"Admin", "Manager"}),
    ("user",    "Kelola User",        {"Admin"}),
]


def menu_for(role: str) -> list[tuple[str, str]]:
    return [(code, label) for code, label, roles in MENU if role in roles]


def main_menu(user) -> str:
    """Tampilkan menu sesuai user.role, return kode pilihan ('kasir', ..., 'logout')."""
    items = menu_for(user.role) + [("logout", "Logout")]
    while True:
        screen("Menu Utama", f"{user.full_name} ({user.role})")
        table = Table(show_header=False, box=None, padding=(0, 2))
        for i, (_, label) in enumerate(items, 1):
            table.add_row(f"[key]{i}[/]", label)
        console.print(table)
        choice = console.input("\n[key]Pilih menu[/]: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(items):
            return items[int(choice) - 1][0]
        error("Pilihan tidak valid.")
        console.input("[muted]Enter untuk coba lagi...[/]")


if __name__ == "__main__":
    # Demo UI tanpa services: python -m ui.screens.dashboard  (login: admin/admin)
    from types import SimpleNamespace

    from ui.screens.login import login_screen

    assert [c for c, _ in menu_for("Kasir")] == ["kasir", "shift"]
    assert len(menu_for("Admin")) == 5
    fake = lambda u, p: SimpleNamespace(full_name="Demo Admin", role="Admin") if (u, p) == ("admin", "admin") else None
    if (u := login_screen(fake)):
        console.print(f"Dipilih: [ok]{main_menu(u)}[/]")
