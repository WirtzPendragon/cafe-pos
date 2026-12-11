import os
from contextlib import contextmanager

import pymysql
from dotenv import load_dotenv

load_dotenv()


class DatabaseError(Exception):
    """Error database dengan pesan yang jelas (gagal konek atau query gagal)."""


def _settings() -> dict:
    return {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", 3306)),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "cafe_pos_db"),
    }


def get_connection():
    """Buka koneksi baru. Pemanggil bertanggung jawab menutupnya
    (lebih baik pakai db_connection / db_cursor supaya otomatis tertutup)."""
    s = _settings()
    try:
        return pymysql.connect(
            **s,
            charset="utf8mb4",
            connect_timeout=5,
            cursorclass=pymysql.cursors.DictCursor,
        )
    except pymysql.MySQLError as e:
        raise DatabaseError(
            f"Gagal terhubung ke MySQL ({s['host']}:{s['port']}, database '{s['database']}', "
            f"user '{s['user']}'): {e}. Cek Laragon sudah Start dan isi .env sudah benar."
        ) from e


def _rollback_quietly(conn) -> None:
    try:
        conn.rollback()
    except Exception:
        pass


@contextmanager
def db_connection():
    """with db_connection() as conn:  commit kalau sukses, rollback kalau error, selalu close."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except pymysql.MySQLError as e:
        _rollback_quietly(conn)
        raise DatabaseError(f"Query database gagal: {e}") from e
    except Exception:
        _rollback_quietly(conn)
        raise
    finally:
        conn.close()


@contextmanager
def db_cursor ():
    """with db_cursor() as cur:  cursor + koneksi, commit/rollback/close otomatis."""
    with db_connection() as conn:
        with conn.cursor() as cur:
            yield cur


def fetch_all(sql, params=()):
    """SELECT banyak baris -> list of dict (kosong kalau tidak ada)."""
    with db_cursor() as cur:
        cur.execute(sql, params)
        return list(cur.fetchall())


def fetch_one(sql, params=()):
    """SELECT satu baris -> dict, atau None kalau tidak ada."""
    with db_cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def execute(sql, params=()):
    """INSERT / UPDATE / DELETE. Return (lastrowid, rowcount)."""
    with db_cursor() as cur:
        cur.execute(sql, params)
        return cur.lastrowid, cur.rowcount


def check_connection() -> None:
    """Pastikan MySQL bisa dihubungi. Melempar DatabaseError dengan pesan jelas kalau gagal."""
    fetch_one("SELECT 1 AS ok")


if __name__ == "__main__":
    check_connection()
    s = _settings()
    print(f"Koneksi berhasil: {s['host']}:{s['port']}, database '{s['database']}'")