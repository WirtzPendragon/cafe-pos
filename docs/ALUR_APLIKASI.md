# Alur Aplikasi Cafe POS

Dokumen ini menjelaskan cara kerja aplikasi dari login sampai struk. Flowchart visualnya ada di `docs/flowchart`.

## 1. Gambaran umum

Aplikasi kasir berbasis terminal (TUI) untuk cafe. Pengguna login sesuai perannya (Admin, Kasir, Manager), kasir membuka shift, mencatat transaksi penjualan, lalu menutup shift dengan rekap penjualan.

**Lapisan aplikasi** (setiap lapisan hanya memanggil lapisan di bawahnya):

```
ui/          tampilan Rich (layar, tabel, panel)
  ↓
services/    logika bisnis (login, keranjang, hitung harga, shift, checkout)
  ↓
repository   kontrak akses data (services/repository.py)
  ↓
data/mock_repo.py   atau   databases/mysql_repo.py
(data dummy)               (MySQL asli)
```

UI tidak boleh query database langsung. Pilihan dummy atau MySQL ditentukan satu nilai di `.env`: `USE_MOCK=true/false`.

## 2. Alur login

1. Aplikasi menampilkan layar login.
2. Pengguna mengisi username dan password.
3. Sistem mencari user di tabel `users`, lalu memeriksa:
   - username ada,
   - `is_active` bernilai TRUE,
   - password cocok dengan hash yang tersimpan.
4. Berhasil → masuk Menu Utama. Gagal → pesan error dan ulangi.
5. Gagal **3 kali berturut-turut** → aplikasi keluar.

## 3. Menu Utama per role

Menu yang tampil mengikuti `roles` pengguna:

| Menu                | Admin | Kasir | Manager |
|---------------------|:-----:|:-----:|:-------:|
| Transaksi Kasir     |  ✔    |  ✔    |         |
| Buka / Tutup Shift  |  ✔    |  ✔    |  ✔      |
| Kelola Produk       |  ✔    |       |  ✔      |
| Laporan Penjualan   |  ✔    |       |  ✔      |
| Kelola User         |  ✔    |       |         |
| Logout              |  ✔    |  ✔    |  ✔      |

## 4. Alur shift

Shift adalah periode kerja satu kasir, dari uang kas awal sampai uang kas akhir.

**Buka shift**
1. Kasir memilih menu Shift.
2. Sistem memeriksa apakah kasir sudah punya shift berstatus `open`. Jika sudah, tidak boleh membuka lagi.
3. Kasir mengisi `opening_cash` (uang kas awal).
4. Sistem membuat data di tabel `shifts` dengan `start_time` = sekarang dan `status` = open.

**Tutup shift**
1. Kasir memilih menu Shift saat shift masih terbuka.
2. Sistem menampilkan rekap: `total_sales` dan `total_transactions`.
3. Kasir mengisi `closing_cash` (uang kas akhir) dan catatan (`notes`) bila perlu.
4. Sistem mengisi `end_time` dan mengubah `status` menjadi closed.

Aturan: **transaksi hanya bisa dilakukan saat ada shift terbuka.**

## 5. Alur transaksi

1. **Cek shift.** Tidak ada shift terbuka → arahkan ke buka shift.
2. **Pilih produk.** Tampilkan produk per kategori (hanya yang `is_available` dan `stock` > 0). Kasir memilih produk dan jumlah, lalu masuk keranjang.
   - Jumlah melebihi stok → ditolak dengan pesan.
   - Produk yang sama ditambahkan lagi → jumlahnya ditambah.
   - Kasir bisa mengubah jumlah atau menghapus item.
3. **Pelanggan (opsional).** Cari member lewat nomor HP (`customers`). Kosong = pelanggan umum.
4. **Diskon (opsional).** Pilih dari diskon aktif (`discounts`). Diskon hanya berlaku bila subtotal ≥ `min_purchase` dan masih dalam rentang tanggalnya.
5. **Hitung total** (lihat rumus di bawah).
6. **Pembayaran.** Kasir memilih metode bayar (`payment_methods`: Cash, QRIS, Transfer, Debit) dan mengisi uang dari pelanggan (`paid_amount`).
   - Untuk Cash, uang harus ≥ total. Kurang → minta input ulang.
   - Kembalian dihitung otomatis.
7. **Simpan transaksi** (satu kesatuan, lihat bagian 7).
8. **Struk.** Tampilkan struk, simpan, dan (opsional) cetak.
9. Kembali ke Menu Utama atau mulai transaksi baru.

## 6. Rumus perhitungan

Sesuai kolom di tabel `transactions`:

```
subtotal         = Σ (price × quantity) semua item
discount_amount  = subtotal × value / 100     jika diskon bertipe percentage
                 = value                       jika diskon bertipe fixed
                 (0 jika tidak ada diskon atau subtotal < min_purchase)
taxable_amount   = subtotal − discount_amount  (tidak boleh negatif)
tax_amount       = taxable_amount × tax_rate / 100        (tax_rate = 11.00)
total            = taxable_amount + tax_amount
change_amount    = paid_amount − total
```

Contoh: 2 × Cafe Latte @25.000 + 1 × French Fries @18.000, diskon Member 10%, PPN 11%.

| Langkah         | Hitungan             | Hasil   |
|-----------------|----------------------|--------:|
| subtotal        | 50.000 + 18.000      | 68.000  |
| discount_amount | 68.000 × 10%         | 6.800   |
| taxable_amount  | 68.000 − 6.800       | 61.200  |
| tax_amount      | 61.200 × 11%         | 6.732   |
| total           | 61.200 + 6.732       | 67.932  |
| change_amount   | bayar 70.000 − total | 2.068   |

## 7. Penyimpanan transaksi

Saat checkout, semua langkah ini dijalankan **sebagai satu kesatuan** (semua berhasil atau semua dibatalkan):

1. Buat nomor invoice: `INV-YYYYMMDD-0001` (urut per hari).
2. Isi tabel `transactions` dengan semua angka dari bagian 6.
3. Isi `transaction_items` untuk tiap baris keranjang. `price` disalin dari harga **saat itu**, supaya struk lama tidak berubah kalau harga produk naik.
4. Kurangi `stock` setiap produk.
5. Tambahkan `total_sales` dan `total_transactions` di shift yang sedang berjalan.

Jika salah satu langkah gagal, tidak ada perubahan yang tersimpan dan kasir mendapat pesan error.

## 8. Kelola Produk (Admin, Manager)

Lihat daftar produk, tambah produk, ubah harga/stok/ketersediaan.

## 9. Laporan Penjualan (Admin, Manager)

Rekap per shift dan per hari: jumlah transaksi, total penjualan, serta daftar transaksi beserta rinciannya.

## 10. Kelola User (Admin)

Lihat daftar user, tambah user baru, ubah role, aktifkan/nonaktifkan.

## 11. Penanganan kondisi khusus

| Situasi                                   | Perilaku                                   |
|-------------------------------------------|--------------------------------------------|
| Login salah 3 kali                        | Aplikasi keluar                            |
| Transaksi tanpa shift terbuka             | Diarahkan membuka shift                    |
| Jumlah melebihi stok                      | Ditolak, tampilkan sisa stok               |
| Keranjang kosong saat bayar               | Ditolak                                    |
| Uang kurang (Cash)                        | Minta input ulang                          |
| Diskon tidak memenuhi min_purchase        | Diskon tidak diterapkan, beri pesan        |
| Gagal menyimpan ke database               | Batalkan semua, tampilkan pesan error      |
| Buka shift saat sudah ada yang terbuka    | Ditolak                                    |
