"""Warna dan console bersama untuk semua layar."""
from rich.console import Console
from rich.theme import Theme

console = Console(theme=Theme({
    "brand": "bold #c8a27a",     # coklat kopi
    "muted": "grey58",
    "ok": "bold green",
    "err": "bold red",
    "key": "bold cyan",
}))
