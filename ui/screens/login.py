"""Layar login: maksimal 3 percobaan (docs/ALUR_APLIKASI.md bagian 2)."""
from ui.components import error, screen
from ui.theme import console

MAX_ATTEMPTS = 3


def login_screen(authenticate):
    """authenticate(username, password) -> User atau None (dari services/auth_service).
    Return User kalau berhasil, None kalau gagal 3 kali."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        screen("Login", f"percobaan {attempt}/{MAX_ATTEMPTS}")
        username = console.input("[key]Username[/]: ").strip()
        password = console.input("[key]Password[/]: ", password=True)
        user = authenticate(username, password)
        if user:
            return user
        error("Username atau password salah.")
        console.input("[muted]Enter untuk coba lagi...[/]")
    error("Gagal login 3 kali. Aplikasi ditutup.")
    return None
