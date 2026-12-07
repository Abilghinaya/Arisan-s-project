"""Repository tabel ``pengurus``."""

from psycopg2.extras import RealDictCursor


class PengurusRepository:
    """Akses data pengurus (CRUD dasar)."""

    def ambil(self, conn):
        """Mengembalikan satu pengurus pertama atau ``None``."""
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, nama, umur, jabatan
                FROM public.pengurus
                ORDER BY id
                LIMIT 1
                """
            )
            return cur.fetchone()

    def tambah(self, conn, pengurus) -> int:
        """Menyimpan objek ``pengurus`` dan mengembalikan ID database."""
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.pengurus (nama, umur, jabatan)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (pengurus.nama, pengurus.umur, pengurus.jabatan),
            )
            return cur.fetchone()[0]

    def perbarui(self, conn, pengurus) -> None:
        """Memperbarui data pengurus berdasarkan ID."""
        if pengurus.id is None:
            raise ValueError("Pengurus belum memiliki ID database.")
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE public.pengurus
                SET nama = %s, umur = %s, jabatan = %s
                WHERE id = %s
                """,
                (pengurus.nama, pengurus.umur, pengurus.jabatan, pengurus.id),
            )
