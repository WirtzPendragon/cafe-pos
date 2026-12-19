from datetime import datetime

from rich import box
from rich.table import Table

from logic.report_service import get_daily_report, get_shift_report
from logic.shift_service import close_shift, get_active_shift, open_shift
from ui.components import buat_panel, error, pause, screen, success
from ui.screens.kasir import format_rupiah
from ui.theme import console


# def buat nampilin layar daftar riwayat transaksi dari database (per shift atau per tanggal)
def riwayat_transaksi_screen(filter_shift_id=None, filter_tanggal=""):
    # kalau difilter per shift, ambil transaksi lewat get_shift_report
    if filter_shift_id is not None:
        info_sub = f"Shift #{filter_shift_id}"
        rekap = get_shift_report(filter_shift_id)
        if rekap is not None:
            hasil_trx = rekap["transactions"]
        else:
            hasil_trx = []
    else:
        # kalau tidak pilih shift tertentu, ambil transaksi harian (default hari ini)
        if filter_tanggal == "":
            tgl_pakai = datetime.now().strftime("%Y-%m-%d")
        else:
            tgl_pakai = filter_tanggal
        info_sub = f"Tanggal: {tgl_pakai}"
        rekap = get_daily_report(tgl_pakai)
        hasil_trx = rekap["transactions"]

    screen("Riwayat Transaksi", info_sub)

    # kalau belum ada transaksi di database pada shift/tanggal ini
    if len(hasil_trx) == 0:
        pesan = "[muted]Belum ada data riwayat transaksi.[/]"
        console.print(buat_panel(pesan, judul="RIWAYAT TRANSAKSI"))
        pause()
        return

    tabel = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
    tabel.add_column("Invoice", style="key", no_wrap=True)
    tabel.add_column("Waktu", ratio=1)
    tabel.add_column("Shift", justify="center")
    tabel.add_column("Metode")
    tabel.add_column("Total", justify="right", style="ok")

    for trx in hasil_trx:
        kode_inv = str(trx.get("invoice_number", f"#{trx['id']}"))
        waktu_trx = str(trx.get("created_at", "-"))
        metode_bayar = str(trx.get("payment_method", "-"))
        nominal_total = trx.get("total", 0)

        tabel.add_row(
            kode_inv,
            waktu_trx,
            str(trx["shift_id"]),
            metode_bayar,
            format_rupiah(nominal_total),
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

        # kalau kasir belum punya shift aktif (status open) di database
        if shift_aktif is None:
            hari_ini = datetime.now().strftime("%Y-%m-%d")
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
            # kalau ketik 2, tanya filter tanggal lalu ambil riwayat dari database
            elif aksi == "2":
                tgl = console.input(
                    f"  [key]Tanggal YYYY-MM-DD (Enter = {hari_ini})[/] > "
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

        # kalau ada shift aktif, ambil rekap transaksinya lewat report_service
        id_shift = shift_aktif["id"]
        rekap_shift = get_shift_report(id_shift)
        if rekap_shift is not None:
            jml_trx = rekap_shift["total_transactions"]
            total_jual = rekap_shift["total_sales"]
        else:
            jml_trx = 0
            total_jual = 0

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
            # kalau kasir ketik y, tutup shift di database lewat shift_service
            if yakin == "y":
                close_shift(id_shift, int(kas_akhir), catatan)
                success("Shift berhasil ditutup.")
                pause()
                return
        else:
            error("Pilihan tidak valid.")
            pause()