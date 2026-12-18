from rich import box
from rich.table import Table

from logic.dummy_data import transactions
from logic.shift_service import close_shift, get_active_shift, open_shift
from ui.components import buat_panel, error, pause, screen, success
from ui.screens.kasir import format_rupiah
from ui.theme import console


# def buat nampilin layar daftar riwayat transaksi (bisa per shift atau per tanggal)
def riwayat_transaksi_screen(filter_shift_id=None, filter_tanggal=""):
    screen("Riwayat Transaksi", "Daftar Transaksi")

    hasil_trx = []
    for trx in transactions:
        # kalau difilter per shift, lewati transaksi yang shift_id nya beda
        if filter_shift_id is not None and trx["shift_id"] != filter_shift_id:
            continue
        # kalau difilter per tanggal, cocokkan bagian depan tanggal transaksi
        if filter_tanggal and not trx["created_at"].startswith(filter_tanggal):
            continue
        hasil_trx.append(trx)

    # kalau belum ada transaksi yang cocok, tampilkan kotak pesan kosong
    if len(hasil_trx) == 0:
        pesan = "[muted]Belum ada data riwayat transaksi.[/]"
        console.print(buat_panel(pesan, judul="RIWAYAT TRANSAKSI"))
        pause()
        return

    tabel = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
    tabel.add_column("ID", style="key", no_wrap=True)
    tabel.add_column("Waktu", ratio=1)
    tabel.add_column("Shift", justify="center")
    tabel.add_column("Status")
    tabel.add_column("Total", justify="right", style="ok")

    for trx in hasil_trx:
        tabel.add_row(
            f"#{trx['id']}",
            trx["created_at"],
            str(trx["shift_id"]),
            trx["status"],
            format_rupiah(trx["total_price"]),
        )

    judul_kotak = f"RIWAYAT TRANSAKSI ({len(hasil_trx)} DATA)"
    console.print(buat_panel(tabel, judul=judul_kotak))
    pause()


# def buat nampilin status shift kasir, buka shift baru, dan konfirmasi tutup shift
def shift_screen(user):
    id_user = user["id"]
    nama_user = user["full_name"]

    while True:
        shift_aktif = get_active_shift(id_user)
        screen("Buka / Tutup Shift", nama_user)

        # kalau kasir belum punya shift aktif (status open)
        if shift_aktif is None:
            info = (
                "[muted]Status saat ini:[/] [err]Tidak ada shift aktif[/]\n\n"
                "[key][1][/] Buka Shift Baru\n"
                "[key][2][/] Lihat Riwayat Transaksi\n"
                "[key][0][/] Kembali ke Menu Utama"
            )
            console.print(buat_panel(info, judul="STATUS SHIFT"))
            aksi = console.input("  [key]Pilih aksi (1 / 2 / 0)[/] > ").strip()

            # kalau ketik 0, balik ke menu utama
            if aksi == "0":
                return
            # kalau ketik 2, tanya filter tanggal lalu buka riwayat transaksi
            elif aksi == "2":
                tgl = console.input(
                    "  [key]Filter tanggal YYYY-MM-DD (kosongkan = semua)[/] > "
                ).strip()
                riwayat_transaksi_screen(filter_tanggal=tgl)
            # kalau ketik 1, input modal awal untuk buka shift baru
            elif aksi == "1":
                kas_input = console.input(
                    "  [key]Masukkan modal kas awal (Rp)[/] > "
                ).strip()
                if not kas_input.isdigit():
                    error("Modal kas awal harus berupa angka.")
                    pause()
                    continue
                open_shift(id_user, int(kas_input))
                success("Shift baru berhasil dibuka.")
                pause()
            else:
                error("Pilihan tidak valid.")
                pause()
            continue

        # kalau ada shift aktif, hitung jumlah transaksi dan penjualan di shift ini
        id_shift = shift_aktif["id"]
        jml_trx = 0
        total_jual = 0
        for trx in transactions:
            if trx["shift_id"] == id_shift and trx["status"] == "completed":
                jml_trx = jml_trx + 1
                total_jual = total_jual + trx["total_price"]

        ringkasan = (
            f"ID Shift          : [bold]#{id_shift}[/]\n"
            f"Waktu Mulai       : {shift_aktif['start_time']}\n"
            f"Modal Kas Awal    : {format_rupiah(shift_aktif['opening_cash'])}\n"
            f"Jumlah Transaksi  : {jml_trx} transaksi\n"
            f"Total Penjualan   : [ok]{format_rupiah(total_jual)}[/]\n\n"
            f"[key][1][/] Konfirmasi Tutup Shift\n"
            f"[key][2][/] Lihat Riwayat Transaksi Shift Ini\n"
            f"[key][0][/] Kembali ke Menu Utama"
        )
        console.print(buat_panel(ringkasan, judul="RINGKASAN SHIFT AKTIF"))
        aksi = console.input("  [key]Pilih aksi (1 / 2 / 0)[/] > ").strip()

        if aksi == "0":
            return
        elif aksi == "2":
            riwayat_transaksi_screen(filter_shift_id=id_shift)
        elif aksi == "1":
            kas_akhir = console.input(
                "  [key]Masukkan uang kas akhir (Rp)[/] > "
            ).strip()
            # pastikan input kas akhir murni angka
            if not kas_akhir.isdigit():
                error("Kas akhir harus berupa angka.")
                pause()
                continue
            catatan = console.input(
                "  [key]Catatan tutup shift (opsional)[/] > "
            ).strip()
            yakin = console.input(
                "  [key]Yakin tutup shift sekarang? (y/n)[/] > "
            ).strip().lower()
            # kalau kasir ketik y, tutup shift lewat shift_service
            if yakin == "y":
                close_shift(id_shift, int(kas_akhir), catatan)
                success("Shift berhasil ditutup.")
                pause()
                return
        else:
            error("Pilihan tidak valid.")
            pause()