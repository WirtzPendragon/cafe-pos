"""Konfigurasi aplikasi dibaca dari file .env (python-dotenv)."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Cari .env di root proyek (satu tingkat di atas folder config/)
_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_ROOT / ".env")


def _bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


# True = pakai data dummy di memory (logic/dummy_data.py), tidak perlu MySQL
USE_MOCK: bool = _bool(os.getenv("USE_MOCK"), True)

DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
DB_USER: str = os.getenv("DB_USER", "root")
DB_PASS: str = os.getenv("DB_PASS") or os.getenv("DB_PASSWORD", "")
DB_NAME: str = os.getenv("DB_NAME", "cafe_pos")

# Pajak default (PPN 11%)
TAX_RATE: float = float(os.getenv("TAX_RATE", "11"))
STORE_NAME: str = os.getenv("STORE_NAME", "Cafe POS")
