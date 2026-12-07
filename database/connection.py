"""Utilitas koneksi PostgreSQL.

Semua akses database melewati context manager ``koneksi()`` agar
commit/rollback dan penutupan koneksi konsisten. Repository tidak
membuat koneksi sendiri; connection diteruskan dari service/controller.
"""

from contextlib import contextmanager

import psycopg2

import config


class KoneksiDatabaseError(RuntimeError):
    """Dilempar ketika database tidak dapat dihubungi."""


def parameter_koneksi() -> dict:
    """Menyusun parameter ``psycopg2.connect`` dari konfigurasi."""
    if config.DATABASE_URL:
        return {
            "dsn": config.DATABASE_URL,
            "connect_timeout": config.DB_CONNECT_TIMEOUT,
        }

    parameter = {
        "host": config.PGHOST,
        "port": config.PGPORT,
        "dbname": config.PGDATABASE,
        "user": config.PGUSER,
        "connect_timeout": config.DB_CONNECT_TIMEOUT,
    }
    if config.PGPASSWORD:
        parameter["password"] = config.PGPASSWORD
    return parameter


@contextmanager
def koneksi():
    """Context manager koneksi database.

    Contoh::

        with koneksi() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")

    Commit dilakukan otomatis jika blok selesai tanpa error. Jika terjadi
    exception, transaksi di-rollback lalu exception diteruskan kembali.
    """
    try:
        conn = psycopg2.connect(**parameter_koneksi())
    except psycopg2.OperationalError as exc:
        raise KoneksiDatabaseError(
            "Tidak dapat terhubung ke PostgreSQL. Pastikan server berjalan "
            "dan konfigurasi PGHOST/PGPORT/PGDATABASE/PGUSER/PGPASSWORD benar. "
            f"Detail: {exc}"
        ) from exc

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def cek_koneksi() -> bool:
    """Mengembalikan ``True`` jika database dapat diakses."""
    with koneksi() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            return cur.fetchone()[0] == 1
