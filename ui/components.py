"""Potongan layout yang dipakai ulang semua layar."""
from rich.panel import Panel

from ui.theme import console


def screen(title: str, subtitle: str = "") -> None:
    """Bersihkan layar lalu tampilkan header aplikasi."""
    console.clear()
    console.print(Panel(f"[brand]CAFE POS[/]  [muted]·[/]  {title}",
                        subtitle=subtitle or None, border_style="brand"))


def error(msg: str) -> None:
    console.print(f"[err]✗ {msg}[/]")


def success(msg: str) -> None:
    console.print(f"[ok]✓ {msg}[/]")


def pause() -> None:
    console.input("\n[muted]Tekan Enter untuk lanjut...[/]")
