from ui.components import buat_panel, error, screen
from ui.theme import console

MAX_ATTEMPTS = 3


# def buat nampilin halaman login dan batasin maksimal 3 kali salah input
def login_screen(authenticate):
    percobaan = 1
    while percobaan <= MAX_ATTEMPTS:
        screen("Login", f"Percobaan {percobaan}/{MAX_ATTEMPTS}")

        info_login = "[muted]Masukkan username dan password staf untuk masuk ke sistem.[/]"
        console.print(buat_panel(info_login, judul="OTENTIKASI STAF"))

        # strip() buat hapus spasi nggak sengaja, password=True biar ketikan nggak kelihatan di layar
        username = console.input("  [key]Username[/] > ").strip()
        password = console.input("  [key]Password[/] > ", password=True)

        # cek akun lewat fungsi authenticate yang dikirim dari luar
        user = authenticate(username, password)
        # kalau data user ketemu (login benar), langsung kembalikan data usernya
        if user is not None:
            return user

        error("Username atau password salah.")
        console.input("  [muted]Tekan Enter untuk coba lagi...[/]")
        percobaan = percobaan + 1

    error("Gagal login 3 kali. Aplikasi ditutup.")
    return None
