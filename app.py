"""Entry point aplikasi web Kocokin (Kelompok PBO).

Aplikasi Flask ini hanya menangani presentasi/HTTP. Aturan bisnis tetap
berada di kelas-kelas OOP (``arisan``, ``anggota``, ``pengurus``, dst.),
sedangkan akses database berada di lapisan repository.
"""

import hmac
from functools import wraps

import psycopg2
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import config
from api.app import api_bp
from database.connection import KoneksiDatabaseError, cek_koneksi, koneksi
from repository.pengguna_repository import PenggunaRepository


def login_required(fungsi):
    """Decorator halaman yang membutuhkan login."""

    @wraps(fungsi)
    def wrapper(*args, **kwargs):
        if not session.get("user"):
            return redirect(url_for("login"))
        return fungsi(*args, **kwargs)

    return wrapper


def _cek_password(password_tersimpan: str, password_input: str) -> bool:
    """Mendukung password hash Werkzeug dan data lama berupa plaintext."""
    try:
        if check_password_hash(password_tersimpan, password_input):
            return True
    except (TypeError, ValueError):
        pass
    # Fallback untuk database lama yang mungkin masih menyimpan plaintext.
    return hmac.compare_digest(str(password_tersimpan), str(password_input))


def buat_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = config.SECRET_KEY
    app.config["JSON_SORT_KEYS"] = False
    app.json.ensure_ascii = False
    app.register_blueprint(api_bp)

    pengguna_repo = PenggunaRepository()

    @app.route("/")
    @login_required
    def index():
        return render_template("index.html", username=session["user"])

    @app.get("/health")
    def health():
        """Health check sederhana untuk platform deploy."""
        try:
            status_database = cek_koneksi()
        except Exception:
            status_database = False
        kode = 200 if status_database else 503
        return (
            jsonify(
                {
                    "ok": status_database,
                    "status": "ok" if status_database else "database_tidak_tersedia",
                }
            ),
            kode,
        )

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if session.get("user"):
            return redirect(url_for("index"))

        error = None
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            if not username or not password:
                error = "Nama pengguna dan kata sandi wajib diisi."
            else:
                try:
                    with koneksi() as conn:
                        pengguna = pengguna_repo.cari_username(conn, username)
                except KoneksiDatabaseError:
                    error = (
                        "Database tidak dapat dihubungi. Pastikan PostgreSQL "
                        "berjalan lalu coba lagi."
                    )
                else:
                    if pengguna and _cek_password(pengguna["password"], password):
                        session.clear()
                        session["user"] = pengguna["username"]
                        session["id_pengguna"] = pengguna["id_pengguna"]
                        return redirect(url_for("index"))
                    error = "Nama pengguna atau kata sandi salah."

        return render_template("login.html", error=error)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if session.get("user"):
            return redirect(url_for("index"))

        error = None
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            konfirmasi = request.form.get("konfirmasi", "")

            if len(username) < 3:
                error = "Nama pengguna minimal 3 karakter."
            elif len(password) < 5:
                error = "Kata sandi minimal 5 karakter."
            elif password != konfirmasi:
                error = "Konfirmasi kata sandi tidak cocok."
            else:
                try:
                    with koneksi() as conn:
                        pengguna_repo.tambah(
                            conn, username, generate_password_hash(password)
                        )
                except psycopg2.errors.UniqueViolation:
                    error = "Nama pengguna sudah digunakan."
                except KoneksiDatabaseError:
                    error = (
                        "Database tidak dapat dihubungi. Pastikan PostgreSQL "
                        "berjalan lalu coba lagi."
                    )
                else:
                    session.clear()
                    session["user"] = username
                    return redirect(url_for("index"))

        return render_template("register.html", error=error)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.cli.command("init-db")
    def init_db_command():
        """Perintah Flask CLI: flask --app app init-db."""
        from database.init_db import inisialisasi_database

        inisialisasi_database()
        print("Database berhasil diinisialisasi.")

    return app


app = buat_app()


if __name__ == "__main__":
    from database.init_db import inisialisasi_database

    try:
        inisialisasi_database()
    except Exception as exc:
        print("Gagal menyiapkan database:")
        print(f"  {exc}")
        print(
            "\nPeriksa konfigurasi .env, pastikan PostgreSQL berjalan, "
            "lalu jalankan ulang: python app.py"
        )
        raise SystemExit(1)

    print("Aplikasi berjalan di http://127.0.0.1:5001")
    app.run(host="127.0.0.1", port=5001, debug=config.DEBUG)
