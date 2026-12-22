from rich import box
from rich.table import Table

from logic.roles import get_all_roles
from logic.users import (
    activate_user,
    create_user,
    deactivate_user,
    get_all_users,
    get_user_by_id,
    update_user,
)
from ui.components import buat_panel, error, pause, screen, success
from ui.theme import console


# def pembantu buat nyari nama role berdasarkan role_id user
def cari_nama_role(id_role, daftar_role):
    for role in daftar_role:
        if role["id"] == id_role:
            return role["name"]
    return "-"


# def pembantu buat nampilin pilihan role (id + nama) dalam satu panel
def tampilkan_pilihan_role(daftar_role):
    teks_role = ""
    for role in daftar_role:
        teks_role = teks_role + f"[key][{role['id']}][/] {role['name']}   "
    console.print(buat_panel(teks_role.strip(), judul="PILIHAN ID ROLE"))


# def pembantu buat baca input password tanpa kelihatan di layar
def input_password(label):
    return console.input(f"  [key]{label}[/] > ", password=True).strip()


# def buat nampilin form tambah user baru
def tambah_user_form(daftar_role):
    screen("Kelola User", "Tambah User Baru")
    tampilkan_pilihan_role(daftar_role)

    username = console.input("  [key]Username baru (0 batal)[/] > ").strip()
    # kalau ketik 0 atau kosong, batalkan tambah user
    if username == "0" or username == "":
        return

    nama_lengkap = console.input("  [key]Nama lengkap[/] > ").strip()
    role_input = console.input("  [key]ID Role[/] > ").strip()
    password = input_password("Password")

    if not role_input.isdigit():
        error("ID role harus berupa angka.")
        pause()
        return

    hasil = create_user(int(role_input), username, password, nama_lengkap)
    # kalau hasil None berarti validasi gagal (role salah, field kosong, atau username sudah dipakai)
    if hasil is None:
        error("Gagal menambah user. Pastikan semua terisi, ID role benar, dan username belum dipakai.")
    else:
        success(f"User '{hasil['username']}' berhasil ditambahkan.")
    pause()


# def buat nampilin form ubah data user (kosongkan input = tidak diubah)
def ubah_user_form(daftar_role):
    screen("Kelola User", "Ubah Data User")
    id_input = console.input("  [key]ID user yang diubah (0 batal)[/] > ").strip()
    if id_input == "0" or id_input == "":
        return
    if not id_input.isdigit():
        error("ID user harus berupa angka.")
        pause()
        return

    user = get_user_by_id(int(id_input))
    if user is None:
        error("User tidak ditemukan.")
        pause()
        return

    console.print(f"  [muted]Mengubah: {user['username']} ({user['full_name']}). Kosongkan input kalau tidak ingin diubah.[/]")
    tampilkan_pilihan_role(daftar_role)

    username_baru = console.input("  [key]Username baru[/] > ").strip()
    nama_baru = console.input("  [key]Nama lengkap baru[/] > ").strip()
    role_baru = console.input("  [key]ID Role baru[/] > ").strip()
    password_baru = input_password("Password baru")

    if role_baru != "" and not role_baru.isdigit():
        error("ID role harus berupa angka.")
        pause()
        return

    # input kosong dikirim sebagai None supaya logic tidak mengubah field itu
    hasil = update_user(
        user["id"],
        role_id=int(role_baru) if role_baru != "" else None,
        username=username_baru or None,
        password=password_baru or None,
        full_name=nama_baru or None,
    )
    if hasil is None:
        error("Gagal mengubah user. Cek ID role dan pastikan username belum dipakai user lain.")
    else:
        success(f"Data user '{hasil['username']}' berhasil diubah.")
    pause()


# def buat nonaktifkan user (akun yang lagi login tidak boleh menonaktifkan dirinya sendiri)
def nonaktifkan_user_form(user_login):
    screen("Kelola User", "Nonaktifkan User")
    id_input = console.input("  [key]ID user yang dinonaktifkan (0 batal)[/] > ").strip()
    if id_input == "0" or id_input == "":
        return
    if not id_input.isdigit():
        error("ID user harus berupa angka.")
        pause()
        return

    id_user = int(id_input)
    if id_user == user_login["id"]:
        error("Kamu tidak bisa menonaktifkan akun yang sedang dipakai login.")
        pause()
        return

    user = get_user_by_id(id_user)
    if user is None:
        error("User tidak ditemukan.")
        pause()
        return
    if not user["is_active"]:
        error("User ini sudah nonaktif.")
        pause()
        return

    konfirmasi = console.input(f"  [key]Yakin nonaktifkan '{user['username']}'? (y/n)[/] > ").strip().lower()
    if konfirmasi != "y":
        console.print("  [muted]Dibatalkan.[/]")
        pause()
        return

    if deactivate_user(id_user):
        success(f"User '{user['username']}' dinonaktifkan dan tidak bisa login lagi.")
    else:
        error("Gagal menonaktifkan user.")
    pause()


# def buat ngaktifin lagi user yang tadinya dinonaktifkan
def aktifkan_user_form():
    screen("Kelola User", "Aktifkan User")
    id_input = console.input("  [key]ID user yang diaktifkan (0 batal)[/] > ").strip()
    if id_input == "0" or id_input == "":
        return
    if not id_input.isdigit():
        error("ID user harus berupa angka.")
        pause()
        return

    user = get_user_by_id(int(id_input))
    if user is None:
        error("User tidak ditemukan.")
    elif user["is_active"]:
        error("User ini sudah aktif.")
    elif activate_user(user["id"]):
        success(f"User '{user['username']}' diaktifkan kembali dan bisa login.")
    else:
        error("Gagal mengaktifkan user.")
    pause()


# def utama buat nampilin tabel semua user dan menu aksi (tambah / ubah / nonaktifkan / aktifkan)
def user_screen(user_login):
    while True:
        daftar_user = get_all_users()
        daftar_role = get_all_roles()
        screen("Kelola User", f"Total: {len(daftar_user)} user")

        tabel = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
        tabel.add_column("ID", style="key", no_wrap=True)
        tabel.add_column("Username")
        tabel.add_column("Nama Lengkap", ratio=1)
        tabel.add_column("Role")
        tabel.add_column("Status")

        for user in daftar_user:
            if user["is_active"]:
                status = "[ok]Aktif[/]"
            else:
                status = "[muted]Nonaktif[/]"
            tabel.add_row(
                f"#{user['id']}",
                user["username"],
                user["full_name"],
                cari_nama_role(user["role_id"], daftar_role),
                status,
            )

        console.print(
            buat_panel(
                tabel,
                judul="DAFTAR USER",
                catatan_bawah="[1] Tambah · [2] Ubah · [3] Nonaktifkan · [4] Aktifkan · [0] Menu Utama",
            )
        )
        aksi = console.input("  [key]Pilih aksi (1 / 2 / 3 / 4 / 0)[/] > ").strip()

        if aksi == "0":
            return
        elif aksi == "1":
            tambah_user_form(daftar_role)
        elif aksi == "2":
            ubah_user_form(daftar_role)
        elif aksi == "3":
            nonaktifkan_user_form(user_login)
        elif aksi == "4":
            aktifkan_user_form()
        else:
            error("Pilihan tidak valid.")
            pause()
