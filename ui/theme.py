from rich.console import Console
from rich.theme import Theme

# pengaturan warna utama yang dipakai di semua halaman ui
custom_theme = Theme({
    "brand": "bold #d4a373",
    "border": "#7f6752",
    "muted": "grey62",
    "ok": "bold green",
    "err": "bold red",
    "key": "bold #e9c46a",
})

console = Console(theme=custom_theme)
