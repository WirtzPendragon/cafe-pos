from datetime import datetime

from rich import box
from rich.table import Table

from logic.report_service import get_daily_report, get_shift_report, list_shifts_for_date
from ui.components import buat_panel, error, pause, screen
from ui.screens.kasir import format_rupiah
from ui.screens.shift import riwayat_transaksi_screen
from ui.theme import console


# def utama buat nampilin layar laporan singkat harian dan rekap per shift dari database
def laporan_screen():
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    tanggal_aktif = hari_ini

    while True:
        rekap_hari = get_daily_report(tanggal_aktif)
        daftar_shift = list_shifts_for_date(tanggal_aktif)
        screen("Laporan Penjualan", f"Tanggal: {tanggal_aktif}")

        info_harian = (
            f"Tanggal Laporan   : [bold]{rekap_hari['date']}[/]\n"
            f"Jumlah Transaksi  : {rekap_hari['total_transactions']} transaksi\n"
            f"Total Penjualan   : [ok]{format_rupiah(rekap_hari['total_sales'])}[/]"
        )
        console.print(buat_panel(info_harian, judul="RINGKASAN LAPORAN HARIAN"))

        # kalau belum ada shift yang dibuka pada tanggal tersebut
        if len(daftar_shift) == 0:
            isi_shift = "[muted]Belum ada data shift pada tanggal ini.[/]"
        else:
            tabel_shift = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
            tabel_shift.add_column("Shift", style="key")
            tabel_shift.add_column("Kasir")
            tabel_shift.add_column("Status")
            tabel_shift.add_column("Transaksi", justify="right")
            tabel_shift.add_column("Total Penjualan", justify="right", style="ok")

            for s in daftar_shift:
                rekap_s = get_shift_report(s["id"])
                # kalau data shift ditemukan, masukkan barisnya ke tabel
                if rekap_s is not None:
                    tabel_shift.add_row(
                        f"Shift #{rekap_s['shift_id']}",
                        str(s.get("cashier", "-")),
                        str(rekap_s["status"]),
                        str(rekap_s["total_transactions"]),
                        format_rupiah(rekap_s["total_sales"]),
                    )
            isi_shift = tabel_shift

        menu_bawah = "[1] Ganti Tanggal · [2] Riwayat Transaksi · [0] Menu Utama"
        console.print(
            buat_panel(isi_shift, judul="RINGKASAN PER SHIFT", catatan_bawah=menu_bawah)
        )

        aksi = console.input("  [key]Pilih aksi (1 / 2 / 0)[/] > ").strip()

        # kalau ketik 0 balik ke menu utama
        if aksi == "0":
            return
        # kalau ketik 1 ganti filter tanggal laporan harian
        elif aksi == "1":
            tgl_baru = console.input(
                f"  [key]Masukkan tanggal YYYY-MM-DD (Enter = {hari_ini})[/] > "
            ).strip()
            if tgl_baru == "":
                tanggal_aktif = hari_ini
            else:
                tanggal_aktif = tgl_baru
        # kalau ketik 2 buka daftar riwayat transaksi di tanggal tersebut
        elif aksi == "2":
            riwayat_transaksi_screen(filter_tanggal=tanggal_aktif)
        else:
            error("Pilihan tidak valid.")
            pause()