"""Blueprint JSON API untuk aplikasi arisan.

Semua endpoint mengembalikan format::

    {"ok": true, "data": {...}}
    {"ok": false, "error": "pesan ramah pengguna"}

Endpoint API membutuhkan session login, kecuali ``/api/health``.
"""

from datetime import date
from functools import wraps

import psycopg2
from flask import Blueprint, current_app, jsonify, request, session

import exception
from database.connection import KoneksiDatabaseError, cek_koneksi
from service.arisan_service import ArisanService

api_bp = Blueprint("api", __name__, url_prefix="/api")
service = ArisanService()


def butuh_login_api(fungsi):
    """Mengembalikan 401 JSON jika pengguna belum login."""

    @wraps(fungsi)
    def wrapper(*args, **kwargs):
        if not session.get("user"):
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": "Sesi login telah berakhir. Silakan masuk kembali.",
                    }
                ),
                401,
            )
        return fungsi(*args, **kwargs)

    return wrapper


def tangani_error(fungsi):
    """Menerjemahkan exception domain/database menjadi respons JSON."""

    @wraps(fungsi)
    def wrapper(*args, **kwargs):
        try:
            return fungsi(*args, **kwargs)
        except exception.ArisanError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 400
        except KoneksiDatabaseError as exc:
            current_app.logger.error("Koneksi database gagal: %s", exc)
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": "Database tidak dapat dihubungi. "
                        "Pastikan PostgreSQL berjalan.",
                    }
                ),
                503,
            )
        except psycopg2.Error as exc:
            current_app.logger.exception("Kesalahan database")
            detail = str(exc) if current_app.debug else None
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": "Terjadi kesalahan pada database.",
                        "detail": detail,
                    }
                ),
                500,
            )
        except Exception as exc:  # pragma: no cover - fallback terakhir
            current_app.logger.exception("Kesalahan tak terduga")
            detail = str(exc) if current_app.debug else None
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": "Terjadi kesalahan pada server.",
                        "detail": detail,
                    }
                ),
                500,
            )

    return wrapper


def _payload() -> dict:
    """Membaca JSON body dengan aman."""
    return request.get_json(silent=True) or {}


def _baca_umur(payload: dict) -> int:
    nilai = payload.get("umur")
    if nilai is None or isinstance(nilai, bool):
        raise exception.DataTidakValidError("Umur harus berupa angka bulat")
    try:
        return int(str(nilai).strip())
    except (TypeError, ValueError) as exc:
        raise exception.DataTidakValidError("Umur harus berupa angka bulat") from exc


@api_bp.get("/health")
def health():
    """Health check tanpa login, berguna untuk monitoring."""
    try:
        status_database = cek_koneksi()
    except Exception:
        status_database = False
    status_code = 200 if status_database else 503
    return (
        jsonify(
            {
                "ok": status_database,
                "status": "ok" if status_database else "database_tidak_tersedia",
            }
        ),
        status_code,
    )


@api_bp.get("/state")
@butuh_login_api
@tangani_error
def state():
    data = service.ambil_state()
    return jsonify({"ok": True, "data": data})


@api_bp.post("/anggota")
@butuh_login_api
@tangani_error
def tambah_anggota():
    payload = _payload()
    nama = payload.get("nama", "")
    umur = _baca_umur(payload)
    data = service.tambah_anggota(nama, umur)
    return jsonify(
        {
            "ok": True,
            "message": f"Anggota {nama.strip()} berhasil ditambahkan.",
            "data": data,
        }
    )


@api_bp.post("/setoran/<int:id_anggota>")
@butuh_login_api
@tangani_error
def catat_setoran(id_anggota: int):
    payload = _payload()
    tanggal = payload.get("tanggal")
    if tanggal:
        try:
            tanggal = date.fromisoformat(str(tanggal))
        except ValueError as exc:
            raise exception.DataTidakValidError(
                "Format tanggal harus YYYY-MM-DD"
            ) from exc

    data = service.catat_setoran(id_anggota, tanggal)
    return jsonify(
        {
            "ok": True,
            "message": "Setoran berhasil dicatat.",
            "data": data,
        }
    )


@api_bp.post("/undian")
@butuh_login_api
@tangani_error
def jalankan_undian():
    payload = _payload()
    metode = payload.get("metode", "acak")
    data = service.jalankan_undian(metode)
    terakhir = data.get("pencairan_terakhir") or {}
    pemenang = terakhir.get("anggota", data.get("pemenang_terakhir"))
    nominal = terakhir.get("jumlah")
    message = f"Selamat! Pemenang undian adalah {pemenang}."
    if nominal is not None:
        message += f" Pencairan Rp{nominal:,}.".replace(",", ".")
    return jsonify(
        {
            "ok": True,
            "message": message,
            "pemenang": pemenang,
            "nominal": nominal,
            "data": data,
        }
    )


@api_bp.post("/reset")
@butuh_login_api
@tangani_error
def reset():
    data = service.reset()
    return jsonify(
        {
            "ok": True,
            "message": "Data arisan berhasil di-reset ke kondisi demo.",
            "data": data,
        }
    )
