from rich import box
from rich.panel import Panel
from rich.table import Table

from ui.theme import console

LEBAR_UI = 74
NAMA_TOKO = "DOYOX COFFEE · DALUNG, BALI"


# def untuk bersihin terminal terus nampilin kotak judul di paling atas
def screen(title, subtitle=""):
    console.clear()
    # pakai Table.grid (tabel tanpa garis) buat misahin posisi teks kiri dan kanan
    header = Table.grid(expand=True)
    header.add_column(ratio=1, no_wrap=True)
    header.add_column(justify="right", no_wrap=True)

    teks_kiri = f"[brand]{NAMA_TOKO}[/]  [muted]/[/]  [bold]{title}[/]"
    # kalau subtitle diisi, tampilkan di pojok kanan atas
    if subtitle:
        teks_kanan = f"[muted]{subtitle}[/]"
    else:
        teks_kanan = ""
    header.add_row(teks_kiri, teks_kanan)

    kotak_header = Panel(
        header,
        box=box.ROUNDED,
        border_style="brand",
        padding=(0, 1),
        width=LEBAR_UI,
    )
    console.print(kotak_header)


# def pembantu buat bungkus tabel atau teks ke dalam kotak panel biar seragam
def buat_panel(isi, judul="", catatan_bawah="", warna_garis="border"):
    # cek apakah kotak panel dikasih judul atas atau catatan bawah
    if judul:
        judul_panel = f"[brand]{judul}[/]"
    else:
        judul_panel = None

    if catatan_bawah:
        footer_panel = f"[muted]{catatan_bawah}[/]"
    else:
        footer_panel = None

    return Panel(
        isi,
        title=judul_panel,
        title_align="left",
        subtitle=footer_panel,
        subtitle_align="right",
        box=box.ROUNDED,
        border_style=warna_garis,
        padding=(1, 2),
        width=LEBAR_UI,
    )


# def buat nampilin pesan gagal / salah input warna merah
def error(msg):
    console.print(f"  [err][!] {msg}[/]")


# def buat nampilin pesan berhasil warna hijau
def success(msg):
    console.print(f"  [ok][OK] {msg}[/]")


# def buat nahan layar sebentar sampai user tekan enter
def pause():
    console.input("\n  [muted]Tekan Enter untuk lanjut...[/]")
