from datetime import datetime

from rich import box
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from logic.discount_service import (get_available_discounts, get_usable_discount,
                                    hitung_potongan, hitung_tagihan)
from logic.product_service import calculate_subtotal
from logic.transactions import checkout
from ui.components import LEBAR_UI, buat_panel, error, pause, screen, success
from ui.theme import console


# def pembantu buat ngambil data produk/kategori baik dari dict ataupun object
def ambil_nilai(item, key, default=None):
    # kalau datanya berupa dictionary, ambil pakai .get()
    if isinstance(item, dict):
        return item.get(key, default)
    # kalau bukan dict (misalnya object class), ambil pakai getattr
    return getattr(item, key, default)


# def buat ngubah angka biasa jadi format uang rupiah kayak Rp 15.000
def format_rupiah(nominal):
    angka = int(nominal)
    # format ribuan bawaan python pakai koma (15,000), lalu komanya diganti jadi titik (15.000)
    teks = f"{angka:,}".replace(",", ".")
    return f"Rp {teks}"


# def buat nyiapin keranjang kosong di awal transaksi
def buat_keranjang_baru():
    return []


# def buat ngecek produk tertentu udah ada berapa biji di dalam keranjang
def cek_jumlah_di_keranjang(cart, id_produk):
    for item in cart:
        # kalau id produk di keranjang sama dengan yang dicari, balikin jumlahnya
        if item["product_id"] == id_produk:
            return item["quantity"]
    return 0


# def buat masukin produk ke keranjang, kalau udah ada tinggal tambah jumlahnya
def tambah_ke_keranjang(cart, produk, jumlah_beli):
    id_prod = int(ambil_nilai(produk, "id"))
    nama_prod = str(ambil_nilai(produk, "name"))
    harga_prod = int(ambil_nilai(produk, "price", 0))

    # cek dulu apakah produk yang sama udah pernah dipilih sebelumnya
    for item in cart:
        # kalau udah ada di keranjang, tinggal tambah qty dan hitung ulang subtotalnya pakai logic
        if item["product_id"] == id_prod:
            item["quantity"] = item["quantity"] + jumlah_beli
            item["subtotal"] = calculate_subtotal(item["price"], item["quantity"])
            return

    # kalau belum ada di keranjang, masukin sebagai baris baru
    item_baru = {
        "product_id": id_prod,
        "name": nama_prod,
        "price": harga_prod,
        "quantity": jumlah_beli,
        "subtotal": calculate_subtotal(harga_prod, jumlah_beli),
    }
    cart.append(item_baru)


# def buat ngitung total berapa pcs barang yang ada di keranjang
def hitung_total_item(cart):
    total_pcs = 0
    for item in cart:
        total_pcs = total_pcs + item["quantity"]
    return total_pcs


# def buat ngitung subtotal semua belanjaan sebelum diskon dan pajak
def hitung_subtotal_keranjang(cart):
    total_harga = 0
    for item in cart:
        total_harga = total_harga + item["subtotal"]
    return total_harga


# def buat nampilin kotak ringkasan keranjang di layar terminal
def render_cart(cart):
    # kalau isi keranjang masih 0, tampilkan kotak keterangan kosong aja
    if len(cart) == 0:
        kotak_kosong = Panel(
            "[muted]Belum ada item dipilih.[/]",
            title="[muted]KERANJANG (0 ITEM)[/]",
            title_align="left",
            box=box.ROUNDED,
            border_style="border",
            padding=(0, 2),
            width=LEBAR_UI,
        )
        console.print(kotak_kosong)
        return

    tabel_cart = Table(show_header=False, box=None, padding=(0, 1), expand=True)
    tabel_cart.add_column("Nama", ratio=1)
    tabel_cart.add_column("Qty", justify="right", style="muted", no_wrap=True)
    tabel_cart.add_column("Subtotal", justify="right", style="ok", no_wrap=True)

    for item in cart:
        rincian_qty = f"{item['quantity']} x {format_rupiah(item['price'])}"
        tabel_cart.add_row(
            item["name"],
            rincian_qty,
            format_rupiah(item["subtotal"]),
        )

    subtotal_semua = hitung_subtotal_keranjang(cart)
    jumlah_pcs = hitung_total_item(cart)

    tabel_cart.add_row("", "", "")
    tabel_cart.add_row("[bold]SUBTOTAL[/]", "", f"[ok]{format_rupiah(subtotal_semua)}[/]")

    kotak_isi = Panel(
        tabel_cart,
        title=f"[brand]KERANJANG ({jumlah_pcs} ITEM)[/]",
        title_align="left",
        box=box.ROUNDED,
        border_style="brand",
        padding=(0, 2),
        width=LEBAR_UI,
    )
    console.print(kotak_isi)


# def buat nyaring cuma produk yang aktif dan stoknya masih ada (> 0)
def filter_produk_tersedia(daftar_produk):
    produk_ready = []
    for p in daftar_produk:
        tersedia = ambil_nilai(p, "is_available", True)
        stok = int(ambil_nilai(p, "stock", 0))
        # cuma masukin produk kalau statusnya aktif dan stoknya lebih dari 0
        if tersedia and stok > 0:
            produk_ready.append(p)
    return produk_ready


# def buat nampilin layar pilih kategori menu (Coffee, Non-Coffee, Food, dll)
def category_screen(categories, cart):
    while True:
        screen("Transaksi Kasir", "Pilih Kategori")

        # kalau data kategori dari database ternyata kosong, balik ke menu utama
        if len(categories) == 0:
            error("Belum ada data kategori tersedia.")
            pause()
            return "back", None

        tabel_kat = Table(show_header=False, box=None, padding=(0, 2), expand=True)
        tabel_kat.add_column("Kode", style="key", no_wrap=True)
        tabel_kat.add_column("Kategori", no_wrap=True)
        tabel_kat.add_column("Info", style="muted", ratio=1)

        nomor = 1
        for kat in categories:
            nama_kat = str(ambil_nilai(kat, "name", ""))
            ket_kat = str(ambil_nilai(kat, "description", ""))
            tabel_kat.add_row(f"[{nomor}]", nama_kat, ket_kat)
            nomor = nomor + 1

        console.print(
            buat_panel(
                tabel_kat,
                judul="DAFTAR KATEGORI",
                catatan_bawah="[L] Lanjut Bayar · [0] Menu Utama",
            )
        )
        render_cart(cart)

        pilihan = console.input(
            f"  [key]Pilih kategori (1-{len(categories)} / L / 0)[/] > "
        ).strip().lower()

        # kalau ketik 0, batal transaksi dan kembali ke menu utama
        if pilihan == "0":
            return "back", None

        # kalau ketik L, cek dulu jangan sampai lanjut bayar tapi keranjang kosong
        if pilihan == "l":
            if len(cart) == 0:
                error("Keranjang masih kosong. Pilih minimal 1 produk dulu.")
                pause()
                continue
            return "checkout", None

        # kalau ketik angka, cek apakah angkanya masuk daftar nomor kategori
        if pilihan.isdigit():
            idx = int(pilihan)
            if idx >= 1 and idx <= len(categories):
                return "select", categories[idx - 1]

        error("Pilihan kategori tidak valid.")
        pause()


# def buat nampilin daftar produk sesuai kategori yang dipilih dan input ke keranjang
def product_list_screen(category, products, cart):
    nama_kategori = str(ambil_nilai(category, "name", "Kategori"))

    while True:
        produk_aktif = filter_produk_tersedia(products)
        screen("Transaksi Kasir", f"Kategori: {nama_kategori}")

        # kalau di kategori ini semua produk habis / kosong, balik ke pilih kategori
        if len(produk_aktif) == 0:
            pesan_kosong = f"[muted]Tidak ada produk tersedia di kategori {nama_kategori}.[/]"
            console.print(buat_panel(pesan_kosong, judul=f"PRODUK · {nama_kategori.upper()}"))
            pause()
            return "categories"

        tabel_prod = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
        tabel_prod.add_column("Kode", style="key", no_wrap=True)
        tabel_prod.add_column("Nama Produk", ratio=1)
        tabel_prod.add_column("Harga", justify="right", no_wrap=True)
        tabel_prod.add_column("Stok", justify="right", no_wrap=True)

        nomor = 1
        for prod in produk_aktif:
            id_prod = int(ambil_nilai(prod, "id"))
            nama_prod = str(ambil_nilai(prod, "name"))
            harga_prod = ambil_nilai(prod, "price", 0)
            stok_awal = int(ambil_nilai(prod, "stock", 0))

            sudah_di_cart = cek_jumlah_di_keranjang(cart, id_prod)
            # kurangi stok awal dengan jumlah yang udah ada di keranjang biar nggak bisa beli melebihi stok
            sisa_stok = stok_awal - sudah_di_cart

            # kalau produk ini udah ada di keranjang, kasih tanda (+jumlah) di sebelah namanya
            if sudah_di_cart > 0:
                tanda_cart = f" [muted](+{sudah_di_cart})[/]"
            else:
                tanda_cart = ""

            # kalau sisa stoknya masih ada tampilkan angkanya, kalau habis tulis Habis
            if sisa_stok > 0:
                teks_stok = str(sisa_stok)
            else:
                teks_stok = "[err]Habis[/]"

            tabel_prod.add_row(
                f"[{nomor}]",
                nama_prod + tanda_cart,
                format_rupiah(harga_prod),
                teks_stok,
            )
            nomor = nomor + 1

        kotak_produk = Panel(
            tabel_prod,
            title=f"[brand]PRODUK · {nama_kategori.upper()}[/]",
            title_align="left",
            subtitle="[muted][L] Lanjut Bayar · [0] Ganti Kategori[/]",
            subtitle_align="right",
            box=box.ROUNDED,
            border_style="border",
            padding=(0, 1),
            width=LEBAR_UI,
        )
        console.print(kotak_produk)
        render_cart(cart)

        pilihan = console.input(
            f"  [key]Pilih produk (1-{len(produk_aktif)} / L / 0)[/] > "
        ).strip().lower()

        # kalau ketik 0, balik ke halaman pilih kategori
        if pilihan == "0":
            return "categories"

        # kalau ketik L, pastikan keranjang udah ada isinya sebelum lanjut bayar
        if pilihan == "l":
            if len(cart) == 0:
                error("Keranjang masih kosong. Pilih minimal 1 produk dulu.")
                pause()
                continue
            return "checkout"

        # kalau yang diketik bukan angka (dan bukan 0 atau L), tolak inputnya
        if not pilihan.isdigit():
            error("Pilihan produk tidak valid.")
            pause()
            continue

        idx_prod = int(pilihan)
        # kalau angkanya kurang dari 1 atau lebih besar dari jumlah produk, tolak
        if idx_prod < 1 or idx_prod > len(produk_aktif):
            error("Nomor produk tidak ditemukan.")
            pause()
            continue

        # ambil data produk yang dipilih kasir
        produk_dipilih = produk_aktif[idx_prod - 1]
        id_terpilih = int(ambil_nilai(produk_dipilih, "id"))
        nama_terpilih = str(ambil_nilai(produk_dipilih, "name"))
        stok_db = int(ambil_nilai(produk_dipilih, "stock", 0))
        sisa_bisa_dibeli = stok_db - cek_jumlah_di_keranjang(cart, id_terpilih)
        # kalau semua stok produk ini udah diambil di keranjang, nggak bisa nambah lagi
        if sisa_bisa_dibeli <= 0:
            error(f"Seluruh stok {nama_terpilih} sudah masuk di keranjang.")
            pause()
            continue

        input_qty = console.input(
            f"  [key]Jumlah {nama_terpilih} (maks {sisa_bisa_dibeli}, 0 batal)[/] > "
        ).strip()

        # kalau kasir ketik 0 pas ditanya jumlah, batalin pilih produk ini
        if input_qty == "0":
            continue

        # cek jumlah beli harus berupa angka positif lebih dari 0
        if not input_qty.isdigit() or int(input_qty) <= 0:
            error("Jumlah harus berupa angka lebih dari 0.")
            pause()
            continue

        qty_beli = int(input_qty)
        # cek jangan sampai jumlah yang dibeli melebihi sisa stok yang tersedia
        if qty_beli > sisa_bisa_dibeli:
            error(f"Stok tidak cukup. Sisa stok {nama_terpilih}: {sisa_bisa_dibeli}.")
            pause()
            continue

        tambah_ke_keranjang(cart, produk_dipilih, qty_beli)
        success(f"{qty_beli}x {nama_terpilih} masuk keranjang.")

        lagi = console.input(
            "  [muted]Tambah produk lain di kategori ini? (Y/n)[/] > "
        ).strip().lower()
        # kalau kasir ketik n (tidak), balik ke daftar kategori
        if lagi == "n":
            return "categories"


# def buat nulis keterangan nilai diskon, misal "10%" atau "Rp 5.000"
def label_nilai_diskon(diskon):
    if diskon["type"] == "percentage":
        return f"{float(diskon['value']):g}%"
    return format_rupiah(diskon["value"])


# def buat milih diskon yang berlaku untuk belanjaan ini, balikin id diskon (None = tanpa diskon)
def pilih_diskon_screen(subtotal, id_sekarang):
    daftar = get_available_discounts(subtotal)
    screen("Pembayaran", "Pilih Diskon")

    if len(daftar) == 0:
        console.print(buat_panel("[muted]Tidak ada diskon yang berlaku untuk belanjaan ini.[/]", judul="DISKON"))
        pause()
        return None

    tabel = Table(box=box.SIMPLE_HEAD, padding=(0, 1), expand=True)
    tabel.add_column("Kode", style="key", no_wrap=True)
    tabel.add_column("Nama Diskon", ratio=1)
    tabel.add_column("Nilai", justify="right", no_wrap=True)
    tabel.add_column("Potongan", justify="right", style="ok", no_wrap=True)
    for nomor, diskon in enumerate(daftar, start=1):
        tabel.add_row(
            f"[{nomor}]",
            escape(diskon["name"]),
            label_nilai_diskon(diskon),
            format_rupiah(hitung_potongan(diskon, subtotal)),
        )
    console.print(buat_panel(tabel, judul="DISKON TERSEDIA", catatan_bawah="[H] Tanpa Diskon · [0] Batal"))

    while True:
        pilihan = console.input(f"  [key]Pilih diskon (1-{len(daftar)} / H / 0)[/] > ").strip().lower()
        if pilihan == "0":
            return id_sekarang
        if pilihan == "h":
            return None
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(daftar):
            return daftar[int(pilihan) - 1]["id"]
        error("Pilihan diskon tidak valid.")


# def buat nampilin layar pembayaran, hitung pajak ppn 11%, uang customer, kembalian, dan struk
def pembayaran_screen(cart, user_id, shift_id):
    metode_list = ["Cash", "QRIS", "Transfer", "Debit"]
    subtotal = hitung_subtotal_keranjang(cart)
    id_diskon = None

    while True:
        # dihitung ulang tiap putaran supaya ikut perubahan diskon
        diskon = None
        if id_diskon is not None:
            diskon = get_usable_discount(id_diskon, subtotal)
            if diskon is None:
                id_diskon = None
        tagihan = hitung_tagihan(subtotal, diskon)
        potongan = tagihan["discount_amount"]
        pajak_ppn = tagihan["tax_amount"]
        total_tagihan = tagihan["total"]

        if diskon is None:
            baris_diskon = "Diskon            : [muted]-[/]\n"
        else:
            baris_diskon = f"Diskon            : -{format_rupiah(potongan)} ({escape(diskon['name'])})\n"

        screen("Pembayaran", "Hitung Tagihan & Kembalian")
        render_cart(cart)

        info_bayar = (
            f"Subtotal Pesanan  : {format_rupiah(subtotal)}\n"
            f"{baris_diskon}"
            f"PPN (11%)         : {format_rupiah(pajak_ppn)}\n"
            f"TOTAL TAGIHAN     : [ok]{format_rupiah(total_tagihan)}[/]\n\n"
            f"[key][1][/] Cash   [key][2][/] QRIS   [key][3][/] Transfer   [key][4][/] Debit\n"
            f"[key][D][/] Pilih Diskon   [key][0][/] Kembali ke Keranjang"
        )
        console.print(buat_panel(info_bayar, judul="RINCIAN PEMBAYARAN"))

        pilih_metode = console.input("  [key]Pilih metode bayar (1-4 / D diskon / 0 batal)[/] > ").strip()
        # kalau ketik 0, batal bayar dan balik ke layar pilih produk/kategori
        if pilih_metode == "0":
            return False

        if pilih_metode.lower() == "d":
            id_diskon = pilih_diskon_screen(subtotal, id_diskon)
            continue

        # pastikan pilihan metode berupa angka 1 sampai 4
        if not pilih_metode.isdigit() or int(pilih_metode) < 1 or int(pilih_metode) > 4:
            error("Metode pembayaran tidak valid.")
            pause()
            continue

        nama_metode = metode_list[int(pilih_metode) - 1]

        # kalau pilih non-tunai (QRIS/Transfer/Debit), boleh tekan enter buat uang pas
        if nama_metode != "Cash":
            uang_txt = console.input(
                f"  [key]Nominal {nama_metode} (Enter = uang pas {format_rupiah(total_tagihan)})[/] > "
            ).strip()
            if uang_txt == "":
                uang_diterima = total_tagihan
            elif uang_txt.isdigit():
                uang_diterima = int(uang_txt)
            else:
                error("Nominal uang harus berupa angka.")
                pause()
                continue
        else:
            # kalau pilih Cash, kasir wajib masukin uang tunai yang dikasih customer
            uang_txt = console.input(
                f"  [key]Uang diterima dari customer (min {format_rupiah(total_tagihan)})[/] > "
            ).strip()
            if not uang_txt.isdigit():
                error("Nominal uang harus berupa angka.")
                pause()
                continue
            uang_diterima = int(uang_txt)

        # cek kalau uang yang dikasih customer masih kurang dari total tagihan
        if uang_diterima < total_tagihan:
            kurangnya = total_tagihan - uang_diterima
            error(f"Uang pembayaran kurang {format_rupiah(kurangnya)}. Silakan input ulang.")
            pause()
            continue

        kembalian = uang_diterima - total_tagihan

        # simpan transaksi ke database dulu (stok berkurang, total shift naik), baru tampilkan struk
        try:
            checkout(user_id, shift_id, cart, nama_metode, uang_diterima,
                     discount_id=id_diskon, total_tampil=total_tagihan)
        except Exception as e:
            error(f"Gagal menyimpan transaksi: {e}")
            pause()
            continue

        waktu_skrg = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # tampilkan struk pembayaran setelah uang customer cukup
        screen("Struk Pembayaran", f"Metode: {nama_metode}")
        tabel_struk = Table(show_header=False, box=None, padding=(0, 1), expand=True)
        tabel_struk.add_column("Keterangan", ratio=1)
        tabel_struk.add_column("Nominal", justify="right", no_wrap=True)

        for item in cart:
            label_item = f"{item['name']} ({item['quantity']} x {format_rupiah(item['price'])})"
            tabel_struk.add_row(label_item, format_rupiah(item["subtotal"]))

        tabel_struk.add_row("", "")
        tabel_struk.add_row("Subtotal", format_rupiah(subtotal))
        if diskon is not None:
            tabel_struk.add_row(f"Diskon ({escape(diskon['name'])})", f"-{format_rupiah(potongan)}")
        tabel_struk.add_row("PPN (11%)", format_rupiah(pajak_ppn))
        tabel_struk.add_row("[bold]TOTAL BAYAR[/]", f"[ok]{format_rupiah(total_tagihan)}[/]")
        tabel_struk.add_row(f"Uang Customer ({nama_metode})", format_rupiah(uang_diterima))
        tabel_struk.add_row("[bold]KEMBALIAN[/]", f"[key]{format_rupiah(kembalian)}[/]")

        console.print(
            buat_panel(
                tabel_struk,
                judul="STRUK TRANSAKSI LUNAS",
                catatan_bawah=f"Waktu: {waktu_skrg}",
                warna_garis="brand",
            )
        )
        success(f"Pembayaran berhasil. Kembalian customer: {format_rupiah(kembalian)}")
        pause()
        # kosongkan isi keranjang supaya siap dipakai pelanggan berikutnya
        cart.clear()
        return True


# def utama buat ngejalanin alur kasir dari pilih kategori, keranjang, sampai bayar
# fungsi pengambil kategori & produk diterima lewat parameter supaya UI tidak akses database langsung
def kasir_screen(get_categories, get_products_by_category, cart=None, user_id=None, shift_id=None):
    # kalau belum dikasih keranjang dari luar, bikinin keranjang baru yang kosong
    if cart is None:
        keranjang = buat_keranjang_baru()
    else:
        keranjang = cart

    while True:
        daftar_kategori = get_categories()
        aksi, kategori_terpilih = category_screen(daftar_kategori, keranjang)

        # kalau dari layar kategori milih balik ke menu utama
        if aksi == "back":
            return None
        # kalau dari layar kategori milih lanjut bayar, balikin isi keranjangnya
        if aksi == "checkout":
            selesai_bayar = pembayaran_screen(keranjang, user_id, shift_id)
            if selesai_bayar:
                return None
            continue

        id_kat = int(ambil_nilai(kategori_terpilih, "id"))
        produk_kategori = get_products_by_category(id_kat)
        langkah_lanjut = product_list_screen(kategori_terpilih, produk_kategori, keranjang)

        # kalau kasir pencet L langsung dari dalam layar produk, lanjut ke pembayaran
        if langkah_lanjut == "checkout":
            selesai_bayar = pembayaran_screen(keranjang, user_id, shift_id)
            if selesai_bayar:
                return None


# buat ngetes halaman kasir langsung lewat terminal: python -m ui.screens.kasir
if __name__ == "__main__":
    from logic.product_service import get_all_categories, get_products_by_category

    hasil_keranjang = kasir_screen(get_all_categories, get_products_by_category)
    # kalau hasilnya nggak None berarti kasir lanjut bayar, bukan batal
    if hasil_keranjang is not None:
        screen("Transaksi Kasir", "Ringkasan Awal Keranjang")
        render_cart(hasil_keranjang)
        success("Keranjang siap diteruskan ke tahap pembayaran.")
    else:
        console.print("  [muted]Transaksi dibatalkan / kembali ke Menu Utama.[/]")
