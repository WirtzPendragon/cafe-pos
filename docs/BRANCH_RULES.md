# Aturan Branch & Kolaborasi

Aturan ini berlaku untuk seluruh anggota tim. Tujuannya agar kerja paralel tidak saling menimpa dan `main` selalu dalam keadaan bisa dijalankan.

## 1. Branch

| Branch                  | Pemilik  | Isi pekerjaan                                   |
|-------------------------|----------|-------------------------------------------------|
| `main`                  | -        | Versi stabil, hanya diubah lewat Pull Request    |
| `feature/planning-docs` | Suastika | Struktur, kontrak, dokumentasi, flowchart        |
| `feature/database`      | Jimmy    | `schema.sql`, seed, koneksi, `mysql_repo.py`     |
| `feature/logic`         | Doyik    | `services/` dan data dummy                       |
| `feature/ui-tampilan`   | Witya    | `ui/` (layout, login, menu, layar lain)          |

Untuk pekerjaan baru setelah itu, buat branch dari `main` dengan pola:
- `feature/<nama-singkat>` untuk fitur baru, misalnya `feature/struk-transaksi`
- `fix/<nama-singkat>` untuk perbaikan bug, misalnya `fix/hitung-pajak`

## 2. Pembagian folder

Setiap orang hanya mengubah folder miliknya. Ini yang membuat konflik jarang terjadi.

| Folder / file                                                        | Pemilik  |
|----------------------------------------------------------------------|----------|
| `ui/`                                                                | Witya    |
| `databases/`                                                         | Jimmy    |
| `services/` (kecuali `repository.py`), `data/`                       | Doyik    |
| `docs/`, `config/`, `main.py`, `README.md`, `requirements.txt`       | Suastika |
| `models/entities.py`, `services/repository.py` (**kontrak bersama**) | Suastika |
| `printing/`                                                          | disepakati saat dikerjakan |

Perlu mengubah file milik orang lain? Kabari pemiliknya dulu atau minta dia yang mengubah.

## 3. File kontrak

`models/entities.py` dan `services/repository.py` dipakai oleh semua orang. Karena itu:
- Jangan diubah sendirian.
- Perubahan lewat Pull Request dan **diumumkan di grup** sebelum di-merge.
- Menambah field atau fungsi baru lebih aman daripada mengubah atau menghapus yang sudah ada.

## 4. Aturan umum

1. **Dilarang push langsung ke `main`.** Semua perubahan lewat Pull Request.
2. Setiap PR di-**review minimal 1 orang** (bukan pembuatnya) sebelum di-merge.
3. Satu PR berisi satu fitur atau satu tugas, supaya mudah direview.
4. Sebelum mulai kerja, ambil perubahan terbaru: `git pull origin main`.
5. Hubungkan PR dengan issue, misalnya tulis `Closes #6` di deskripsi PR.
6. **Jangan pernah commit `.env`** (berisi password database). Gunakan `.env.example` sebagai contoh.
7. Jangan commit folder `venv/`, `__pycache__/`, atau file hasil (sudah ada di `.gitignore`).
8. Kode di `main` harus bisa dijalankan. Jika ragu, jalankan `python main.py` sebelum meminta merge.

## 5. Format pesan commit

Gunakan awalan agar riwayat mudah dibaca:

| Awalan      | Dipakai untuk                         | Contoh                                |
|-------------|---------------------------------------|---------------------------------------|
| `feat:`     | fitur baru                            | `feat: tambah layar login`            |
| `fix:`      | perbaikan bug                         | `fix: pajak salah hitung saat diskon` |
| `docs:`     | dokumentasi                           | `docs: lengkapi alur aplikasi`        |
| `refactor:` | merapikan kode tanpa mengubah perilaku| `refactor: pisahkan fungsi hitung`    |
| `chore:`    | pengaturan, dependensi                | `chore: tambah bcrypt ke requirements`|

Commit kecil dan sering lebih baik daripada satu commit besar.

## 6. Alur kerja harian

```bash
# 1. pindah ke branch kamu
git checkout feature/<branch-kamu>

# 2. ambil perubahan terbaru dari main
git pull origin main

# 3. kerja, lalu simpan
git add .
git commit -m "feat: deskripsi singkat"

# 4. kirim ke GitHub
git push origin feature/<branch-kamu>

# 5. buka Pull Request ke main di GitHub, minta teman me-review
```

## 7. Pull Request

**Membuat PR**
1. Buka repo di GitHub, klik **Compare & pull request**.
2. Pastikan tujuan (base) adalah `main`.
3. Isi judul singkat dan deskripsi: apa yang dikerjakan dan cara mengetesnya.
4. Tulis `Closes #<nomor-issue>`, lalu klik **Create pull request**.

**Mereview PR**
1. Baca perubahan di tab **Files changed**.
2. Jalankan kodenya kalau perlu.
3. Beri komentar atau klik **Approve**.

**Merge**: setelah disetujui, pembuat PR atau Suastika menekan **Merge**. Hapus branch fitur kalau sudah tidak dipakai.

## 8. Mengatasi konflik

Konflik muncul kalau dua orang mengubah baris yang sama. Cara menyelesaikan:

1. Jalankan `git pull origin main` di branch kamu.
2. Buka file yang bertanda konflik. Bagian yang bentrok ditandai `<<<<<<<`, `=======`, `>>>>>>>`.
3. Pilih versi yang benar (atau gabungkan keduanya), lalu **hapus tanda-tanda itu**.
4. `git add <file>` lalu `git commit`.
5. Jika bingung, tanya pemilik file di grup **sebelum** memaksa push.

Jangan memakai `git push --force` ke branch bersama.

## 9. Jadwal gabung

- Tiap akhir sesi kerja, buka PR dari branch masing-masing.
- Urutan merge disarankan: dokumentasi/kontrak → services → databases → ui, karena UI dan database bergantung pada kontrak.
- Setelah merge, **semua orang** menjalankan `git pull origin main` di branch masing-masing.
