# ☕ Cafe POS (TUI)

Aplikasi kasir berbasis terminal (TUI) untuk cafe, dibuat dengan **Python**, **Rich** (tampilan), dan **MySQL** (database). Proyek UAS kelompok.

## Fitur

- Login dengan 3 role: Admin, Kasir, Manager
- Buka / tutup shift kasir beserta rekap penjualan
- Transaksi: keranjang, diskon, pajak (PPN 11%), metode bayar, kembalian
- Struk transaksi
- Kelola produk, laporan penjualan, kelola user (sesuai role)

## Tim

| Nama      | Peran                         | Branch                  |
|-----------|-------------------------------|-------------------------|
| Suastika  | Perencanaan, setup, laporan   | `feature/planning-docs` |
| Jimmy     | Database                      | `feature/database`      |
| Doyik    | Logic                          | `feature/logic`         |
| Witya    | Tampilan (UI)                  | `feature/ui-tampilan`   |

## Teknologi

Python 3.10+ · [Rich](https://github.com/Textualize/rich) · MySQL · PyMySQL · python-dotenv · bcrypt

## Cara menjalankan

1. **Clone repo**
    ```bash
    git clone https://github.com/WirtzPendragon/cafe-pos.git
    cd cafe-pos
    ```

2. **Buat dan aktifkan virtual environment**
    ```bash
    python -m venv venv
    env\Scripts\activate          # Windows
   source venv/bin/activate       # Linux / Mac
   ```
3. **Install dependensi**
   ```bash
   pip install -r requirements.txt
   ```
4. **Siapkan konfigurasi**: salin `.env.example` menjadi `.env`
   ```bash
   copy .env.example .env         # Windows
   cp .env.example .env           # Linux / Mac
   ```
5. **Jalankan**
   ```bash
   python main.py
   ```

Secara bawaan aplikasi berjalan dengan **data dummy** (`USE_MOCK=true`), jadi MySQL belum diperlukan.

### Akun untuk mencoba (data dummy)

| Username | Password   | Role    |
|----------|------------|---------|
| admin    | admin123   | Admin   |
| kasir1   | kasir123   | Kasir   |
| manager  | manager123 | Manager |

## Memakai database MySQL

1. Pastikan MySQL berjalan.
2. Buat tabel dan isi data awal:
   ```bash
   mysql -u root -p < databases/schema.sql
   mysql -u root -p < databases/seed.sql
   ```
3. Edit `.env`:
   ```
   USE_MOCK=false
   DB_HOST=localhost
   DB_USER=root
   DB_PASS=<password-mysql-kamu>
   DB_NAME=cafe_pos
   ```
4. Tes koneksi: `python -m databases.connection`
5. Jalankan `python main.py`.

Kalau ingin kembali ke data dummy, ubah `USE_MOCK=true`.

## Struktur proyek

```
cafe-pos/
├── main.py                  entry point aplikasi
├── requirements.txt         daftar library
├── .env.example             contoh konfigurasi (salin jadi .env)
├── config/                  pembacaan konfigurasi (settings.py)
├── models/                  bentuk data bersama (entities.py)
├── services/                logika bisnis
│   ├── repository.py          kontrak akses data
│   ├── auth_service.py        login dan hak akses
│   ├── shift_service.py       buka / tutup shift
│   ├── cart_service.py        keranjang dan hitung harga
│   └── transaction_service.py checkout dan riwayat
├── data/                    data dummy (mock_repo.py, mock_data.json)
├── databases/               MySQL (schema.sql, seed.sql, connection.py, mysql_repo.py)
├── ui/                      tampilan Rich (theme, components, screens/)
├── printing/                struk (receipt.py)
└── docs/                    alur aplikasi, flowchart, aturan branch
```
**Arsitektur:** `UI → services → repository → data dummy / MySQL`.
UI tidak boleh mengakses database langsung. Pindah dari data dummy ke MySQL cukup mengubah `USE_MOCK` di `.env`.

## Berkontribusi

Setiap anggota bekerja di branch masing-masing dan menggabungkan lewat **Pull Request**. Dilarang push langsung ke `main`. Aturan lengkap (penamaan branch, pembagian folder, format commit) ada di [`docs/BRANCH_RULES.md`](docs/BRANCH_RULES.md).

Ringkasnya:

```bash
git checkout feature/<branch-kamu>
git pull origin main                 # ambil perubahan terbaru
# ... kerja, lalu:
git add .
git commit -m "feat: deskripsi singkat"
git push origin feature/<branch-kamu>
# buka Pull Request di GitHub
```

Jangan pernah meng-commit file `.env`.

## Dokumentasi

- [Alur aplikasi](docs/ALUR_APLIKASI.md)
- [Aturan branch](docs/BRANCH_RULES.md)
- Skema database: `databases/schema.sql`
