"""Bikin database + semua tabel (+ isi data awal) dengan satu perintah.

    python -m database.setup_db              # buat database & tabel, isi data awal kalau masih kosong
    python -m database.setup_db --reset      # HAPUS database lalu buat ulang dari nol (minta konfirmasi)
    python -m database.setup_db --no-seed    # hanya tabel, tanpa data dummy

Nama database diambil dari DB_NAME di .env (bukan dari baris CREATE DATABASE di schema.sql).
"""
import argparse
import re
import sys
from pathlib import Path

from config import settings
from database.connection import get_connection

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def load_statements(path: Path = SCHEMA_PATH) -> list[str]:
    """Baca schema.sql -> daftar statement. Komentar dibuang; CREATE DATABASE / USE dilewati."""
    text = re.sub(r"--[^\n]*", "", path.read_text(encoding="utf-8"))
    statements = [s.strip() for s in text.split(";") if s.strip()]
    return [s for s in statements if not re.match(r"(?is)^(create\s+database|use)\b", s)]


def _recreate_database(reset: bool) -> None:
    name = settings.DB_NAME
    with get_connection(with_database=False) as conn:
        with conn.cursor() as cur:
            if reset:
                cur.execute(f"DROP DATABASE IF EXISTS `{name}`")
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )


def setup(reset: bool = False, seed: bool = True) -> None:
    _recreate_database(reset)
    with get_connection() as conn:
        with conn.cursor() as cur:
            for statement in load_statements():
                cur.execute(statement)
    print(f"Tabel di database '{settings.DB_NAME}' siap.")
    if seed:
        from database import seed as seed_module
        seed_module.seed_all(force=reset)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Setup database Cafe POS")
    parser.add_argument("--reset", action="store_true", help="hapus database lalu buat ulang")
    parser.add_argument("--no-seed", action="store_true", help="jangan isi data dummy")
    parser.add_argument("--yes", action="store_true", help="lewati konfirmasi untuk --reset")
    args = parser.parse_args(argv)

    if args.reset and not args.yes:
        answer = input(f"Database '{settings.DB_NAME}' akan DIHAPUS. Lanjut? (ketik y): ")
        if answer.strip().lower() != "y":
            print("Dibatalkan.")
            return 1
    setup(reset=args.reset, seed=not args.no_seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
