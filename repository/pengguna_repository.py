"""Repository tabel ``pengguna`` untuk autentikasi web."""

from psycopg2.extras import RealDictCursor


class PenggunaRepository:
    """Akses data akun pengguna aplikasi."""

    def cari_username(self, conn, username: str):
        """Mencari pengguna berdasarkan username (case-insensitive)."""
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id_pengguna, username, password, dibuat_pada
                FROM public.pengguna
                WHERE lower(username) = lower(%s)
                LIMIT 1
                """,
                (username,),
            )
            return cur.fetchone()

    def cari_id(self, conn, id_pengguna: int):
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id_pengguna, username, dibuat_pada
                FROM public.pengguna
                WHERE id_pengguna = %s
                """,
                (id_pengguna,),
            )
            return cur.fetchone()

    def tambah(self, conn, username: str, password_hash: str) -> int:
        """Menyimpan akun baru dan mengembalikan ID-nya."""
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.pengguna (username, password)
                VALUES (%s, %s)
                RETURNING id_pengguna
                """,
                (username, password_hash),
            )
            return cur.fetchone()[0]

    def jumlah(self, conn) -> int:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM public.pengguna")
            return cur.fetchone()[0]
