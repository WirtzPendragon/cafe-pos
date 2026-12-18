"""Koneksi MySQL memakai PyMySQL. Konfigurasi dibaca dari config/settings.py (.env).

Cara pakai di repository:

    from database.connection import get_cursor

    with get_cursor() as cur:                 # buka koneksi sendiri
        cur.execute("SELECT * FROM products WHERE id = %s", (1,))
        row = cur.fetchone()                  # dict, atau None

Aturan `get_connection()`:
  - keluar blok tanpa error  -> COMMIT
  - terjadi error            -> ROLLBACK lalu raise DatabaseError / DuplicateError
  - selalu                   -> koneksi ditutup

Tes cepat:  python -m database.connection
"""
from contextlib import contextmanager

from config import settings
from database.errors import DatabaseError, DuplicateError

MYSQL_DUPLICATE_ENTRY = 1062


def _connect(with_database: bool = True):
    try:
        import pymysql
        from pymysql.constants import CLIENT
    except ImportError as exc:
        raise DatabaseError("PyMySQL belum terpasang. Jalankan: pip install -r requirements.txt") from exc

    params = dict(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASS,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,   # hasil query berupa dict
        autocommit=False,
        client_flag=CLIENT.FOUND_ROWS,            # rowcount UPDATE = baris yang cocok
    )
    if with_database:
        params["database"] = settings.DB_NAME
    try:
        return pymysql.connect(**params)
    except pymysql.MySQLError as exc:
        raise DatabaseError(
            f"Tidak bisa terhubung ke MySQL di {settings.DB_HOST}:{settings.DB_PORT} "
            f"(user '{settings.DB_USER}', database '{settings.DB_NAME}'): {exc}"
        ) from exc


def _translate(exc: Exception) -> Exception:
    """Ubah error PyMySQL menjadi exception milik kita; error lain dibiarkan."""
    try:
        import pymysql
    except ImportError:
        return exc
    if isinstance(exc, pymysql.MySQLError):
        code = exc.args[0] if exc.args and isinstance(exc.args[0], int) else None
        if code == MYSQL_DUPLICATE_ENTRY:
            return DuplicateError(f"Data duplikat: {exc}")
        return DatabaseError(f"Query gagal: {exc}")
    return exc


@contextmanager
def get_connection(with_database: bool = True):
    """Context manager koneksi: commit kalau sukses, rollback kalau error, selalu close."""
    conn = _connect(with_database)
    try:
        yield conn
        conn.commit()
    except Exception as exc:
        conn.rollback()
        translated = _translate(exc)
        if translated is exc:
            raise
        raise translated from exc
    finally:
        conn.close()


@contextmanager
def get_cursor(cur=None):
    """Beri cursor. Kalau `cur` sudah ada (sedang dalam transaksi), pakai cursor itu;
    kalau tidak, buka koneksi baru dan commit otomatis di akhir."""
    if cur is not None:
        yield cur
        return
    with get_connection() as conn:
        with conn.cursor() as new_cur:
            yield new_cur


def test_connection() -> bool:
    """True kalau bisa konek. Mencetak pesan yang jelas kalau gagal."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 AS ok")
                cur.fetchone()
        return True
    except DatabaseError as exc:
        print(f"Koneksi GAGAL: {exc}")
        return False


# --- Fungsi lama (dipertahankan supaya kode yang sudah ada, mis. report_repo.py, tetap jalan) ---
db_connection = get_connection


def db_cursor():
    """with db_cursor() as cur:  cursor + koneksi, commit/rollback/close otomatis."""
    return get_cursor()


def fetch_all(sql, params=()):
    """SELECT banyak baris -> list of dict (kosong kalau tidak ada)."""
    with get_cursor() as cur:
        cur.execute(sql, params)
        return list(cur.fetchall())


def fetch_one(sql, params=()):
    """SELECT satu baris -> dict, atau None kalau tidak ada."""
    with get_cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def execute(sql, params=()):
    """INSERT / UPDATE / DELETE. Return (lastrowid, rowcount)."""
    with get_cursor() as cur:
        cur.execute(sql, params)
        return cur.lastrowid, cur.rowcount


def check_connection() -> None:
    """Pastikan MySQL bisa dihubungi. Melempar DatabaseError kalau gagal."""
    fetch_one("SELECT 1 AS ok")


if __name__ == "__main__":
    ok = test_connection()
    print(f"Koneksi OK ke database '{settings.DB_NAME}'" if ok else "Periksa isi file .env kamu.")
