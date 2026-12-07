"""Inisialisasi database dan seed data awal.

Cara pakai::

    python -m database.init_db
    python -m database.init_db --reset

Script ini akan:
1. Membuat database ``PGDATABASE`` jika belum ada (kecuali memakai
   ``DATABASE_URL``).
2. Menjalankan ``database/skema.sql``.
3. Mengisi pengurus, arisan, akun demo, dan anggota contoh jika kosong.
"""

import argparse
import sys
from pathlib import Path

import psycopg2
from psycopg2 import sql

# Memungkinkan eksekusi langsung: python database/init_db.py
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from database.connection import KoneksiDatabaseError, koneksi, parameter_koneksi
from database.seed import kosongkan_data, seed

SKEMA_PATH = Path(__file__).with_name("skema.sql")


def baca_skema() -> str:
    return SKEMA_PATH.read_text(encoding="utf-8")


def pastikan_database() -> None:
    """Membuat database target bila belum ada."""
    if config.DATABASE_URL:
        # Pembuatan database otomatis tidak didukung untuk DSN.
        with koneksi():
            return

    try:
        with koneksi():
            return
    except KoneksiDatabaseError as exc:
        if "does not exist" not in str(exc):
            raise

    parameter = parameter_koneksi()
    parameter["dbname"] = "postgres"
    try:
        conn = psycopg2.connect(**parameter)
    except psycopg2.OperationalError as exc:
        raise KoneksiDatabaseError(
            "Database target belum ada dan database 'postgres' tidak dapat "
            f"dihubungi untuk membuatnya. Detail: {exc}"
        ) from exc

    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(config.PGDATABASE)
                )
            )
    except psycopg2.errors.DuplicateDatabase:
        pass
    finally:
        conn.close()


def inisialisasi_database(dengan_demo: bool = True) -> None:
    """Membuat skema dan mengisi data awal."""
    pastikan_database()
    with koneksi() as conn:
        with conn.cursor() as cur:
            cur.execute(baca_skema())
        seed(conn, dengan_demo=dengan_demo)


def reset_database(dengan_demo: bool = True) -> None:
    """Mengosongkan data arisan lalu mengisi ulang data demo.

    Tabel ``pengguna`` sengaja tidak dihapus agar akun login tetap ada.
    """
    with koneksi() as conn:
        kosongkan_data(conn)
        seed(conn, dengan_demo=dengan_demo)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inisialisasi database aplikasi Kocokin (Kelompok PBO)."
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Kosongkan data arisan lalu seed ulang (akun login tetap).",
    )
    parser.add_argument(
        "--tanpa-demo",
        action="store_true",
        help="Jangan isi anggota contoh.",
    )
    args = parser.parse_args()

    if args.reset:
        reset_database(dengan_demo=not args.tanpa_demo)
        print("Database berhasil di-reset dan di-seed ulang.")
    else:
        inisialisasi_database(dengan_demo=not args.tanpa_demo)
        print("Database berhasil diinisialisasi.")

    print(f"Database : {config.PGDATABASE}")
    print(f"Host     : {config.PGHOST}:{config.PGPORT}")
    print("Akun demo: ani / 12345")


if __name__ == "__main__":
    main()
