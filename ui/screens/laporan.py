from datetime import datetime

from rich import box
from rich.table import Table

from logic.dummy_data import shifts, transactions
from ui.components import buat_panel, error, pause, screen
from ui.screens.kasir import format_rupiah
from ui.screens.shift import riwayat_transaksi_screen
from ui.theme import console

# coba pakai report_service dari logic kalau PR #50 Doyik udah di-merge
try:
    from logic.report_service import get_daily_report, get_shift_report
except ImportError:
    # cadangan sementara kalau report_service belum masuk ke develop
    def get_daily_report(tanggal):
        jml = 0
        total = 0
        for t in transactions:
            if t["created_at"].startswith(tanggal) and t["status"] == "completed":
                jml = jml + 1
                total = total + t["total_price"]
        return {"date": tanggal, "total_sales": total, "total_transactions": jml}

    def get_shift_report(id_shift):
        shift_data = None
        for s in shifts:
            if s["id"] == id_shift:
                shift_data = s
        if shift_data is None:
            return None
        jml = 0
        total = 0
        for t in transactions:
            if t["shift_id"] == id_shift and t["status"] == "completed":
                jml = jml + 1
                total = total + t["total_price"]
        return {
            "shift_id": id_shift,
            "status": shift_data["status"],
            "total_sales": total,
            "total_transactions": jml,
        }


# def utama buat nampilin layar laporan singkat harian dan rekap per shift
def laporan_screen():
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    # default tanggal awal diset ke 2026-12-02 supaya data dummy langsung kelihatan
    tanggal_aktif = "2026-12-02"

    while True:
        rekap_hari = get_daily_report(tanggal_aktif)
        screen("Laporan Penjualan", f"Tanggal: {tanggal_aktif}")

        info_harian = (
            f"Tanggal Laporan   : [bold]{rekap_hari['date']}[/]\n"
            f"Jumlah Transaksi  : {rekap_hari['total_transactions']} transaksi\n"
            f"Total Penjualan   : [ok]{format_rupiah(rekap_hari['total_sales'])}[/]"
        )
        console.print(buat_panel(info_harian, judul="RINGKASAN LAPORAN HARIAN"))

        tabel_shift = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
        tabel_shift.add_column("Shift", style="key")
        tabel_shift.add_column("Status")
        tabel_shift.add_column("Transaksi", justify="right")
        tabel_shift.add_column("Total Penjualan", justify="right", style="ok")

        for s in shifts:
            rekap_s = get_shift_report(s["id"])
            # kalau data shift ditemukan, masukkan barisnya ke tabel
            if rekap_s is not None:
                tabel_shift.add_row(
                    f"Shift #{rekap_s['shift_id']}",
                    rekap_s["status"],
                    str(rekap_s["total_transactions"]),
                    format_rupiah(rekap_s["total_sales"]),
                )

        menu_bawah = "[1] Ganti Tanggal · [2] Riwayat Transaksi · [0] Menu Utama"
        console.print(
            buat_panel(tabel_shift, judul="RINGKASAN PER SHIFT", catatan_bawah=menu_bawah)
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