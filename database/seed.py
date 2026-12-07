"""Data awal (seed) untuk aplikasi arisan.

Seed hanya mengisi tabel yang masih kosong sehingga aman dipanggil
berulang kali dan tidak menimpa data pengguna.
"""

from werkzeug.security import generate_password_hash

DEFAULT_USERNAME = "ani"
DEFAULT_PASSWORD = "12345"

DEMO_ANGGOTA = [
    ("Budi", 20),
    ("Sari", 21),
    ("Dewi", 22),
    ("Rudi", 23),
    ("Maya", 24),
]


def pastikan_pengurus(conn) -> int:
    """Mengembalikan ID pengurus, membuat pengurus default jika kosong."""
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM public.pengurus ORDER BY id LIMIT 1")
        baris = cur.fetchone()
        if baris:
            return baris[0]

        cur.execute(
            """
            INSERT INTO public.pengurus (nama, umur, jabatan)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            ("Ani", 28, "Ketua"),
        )
        return cur.fetchone()[0]


def pastikan_arisan(conn, pengurus_id: int) -> None:
    """Membuat baris arisan tunggal (id_arisan = 1) jika belum ada."""
    with conn.cursor() as cur:
        cur.execute("SELECT id_arisan FROM public.arisan WHERE id_arisan = 1")
        if cur.fetchone():
            return

        cur.execute(
            """
            INSERT INTO public.arisan
                (id_arisan, nama_arisan, iuran, putaran_sekarang, pengurus_id)
            VALUES (1, %s, %s, 1, %s)
            """,
            ("Arisan Keluarga", 100000, pengurus_id),
        )


def pastikan_pengguna(conn) -> None:
    """Memastikan akun demo ``ani`` / ``12345`` tersedia."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id_pengguna
            FROM public.pengguna
            WHERE lower(username) = lower(%s)
            LIMIT 1
            """,
            (DEFAULT_USERNAME,),
        )
        if cur.fetchone():
            return

        cur.execute(
            """
            INSERT INTO public.pengguna (username, password)
            VALUES (%s, %s)
            """,
            (DEFAULT_USERNAME, generate_password_hash(DEFAULT_PASSWORD)),
        )


def seed_anggota_demo(conn) -> None:
    """Mengisi beberapa anggota contoh saat tabel anggota masih kosong."""
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM public.anggota")
        jumlah = cur.fetchone()[0]
        if jumlah > 0:
            return

        for nama, umur in DEMO_ANGGOTA:
            cur.execute(
                """
                INSERT INTO public.anggota (nama_anggota, umur_anggota)
                VALUES (%s, %s)
                """,
                (nama, umur),
            )


def seed(conn, dengan_demo: bool = True) -> None:
    """Menjalankan seluruh seed secara berurutan."""
    pengurus_id = pastikan_pengurus(conn)
    pastikan_arisan(conn, pengurus_id)
    pastikan_pengguna(conn)
    if dengan_demo:
        seed_anggota_demo(conn)


def kosongkan_data(conn) -> None:
    """Mengosongkan seluruh data arisan tanpa menghapus akun pengguna."""
    with conn.cursor() as cur:
        cur.execute(
            """
            TRUNCATE TABLE
                public.pencairan,
                public.setoran,
                public.arisan,
                public.anggota,
                public.pengurus
            RESTART IDENTITY CASCADE
            """
        )
