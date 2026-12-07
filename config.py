"""Konfigurasi aplikasi dan koneksi PostgreSQL.

Nilai dapat diatur melalui variabel environment atau file ``.env`` di
folder yang sama. Contoh konfigurasi tersedia di ``.env.example``.
"""

import os
from pathlib import Path

# Memuat .env jika python-dotenv tersedia. Jika tidak, aplikasi tetap
# berjalan dengan environment variable biasa.
BASE_DIR = Path(__file__).resolve().parent
try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:  # pragma: no cover - hanya fallback
    pass


def _int_env(nama: str, default: int) -> int:
    nilai = os.getenv(nama)
    if nilai is None or nilai == "":
        return default
    try:
        return int(nilai)
    except ValueError:
        return default


# --- Flask ---
SECRET_KEY = os.getenv("SECRET_KEY", "kelompok-pbo-arisan-secret-key")
DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"

# --- PostgreSQL ---
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
PGHOST = os.getenv("PGHOST", os.getenv("DB_HOST", "localhost"))
PGPORT = _int_env("PGPORT", _int_env("DB_PORT", 5432))
PGDATABASE = os.getenv("PGDATABASE", os.getenv("DB_NAME", "arisan_pbo"))
PGUSER = os.getenv("PGUSER", os.getenv("DB_USER", os.getenv("USER", "postgres")))
PGPASSWORD = os.getenv("PGPASSWORD", os.getenv("DB_PASSWORD", ""))

# Batas waktu koneksi (detik) agar aplikasi tidak menggantung terlalu lama.
DB_CONNECT_TIMEOUT = _int_env("DB_CONNECT_TIMEOUT", 5)
