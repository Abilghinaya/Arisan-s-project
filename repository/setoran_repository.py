"""Repository tabel ``setoran``."""

from psycopg2.extras import RealDictCursor


class SetoranRepository:
    """Akses data setoran anggota."""

    def semua(self, conn):
        """Mengembalikan seluruh setoran, diurutkan dari yang paling lama."""
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id_setoran, id_anggota, jumlah, putaran, tanggal
                FROM public.setoran
                ORDER BY id_setoran
                """
            )
            return cur.fetchall()

    def tambah(self, conn, setoran) -> int:
        """Menyimpan objek setoran dan mengembalikan ID database."""
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.setoran (id_anggota, jumlah, putaran, tanggal)
                VALUES (%s, %s, %s, %s)
                RETURNING id_setoran
                """,
                (
                    setoran.anggota.id,
                    setoran.jumlah,
                    setoran.putaran,
                    setoran.tanggal,
                ),
            )
            return cur.fetchone()[0]

    def total(self, conn) -> int:
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(SUM(jumlah), 0) FROM public.setoran")
            return int(cur.fetchone()[0])
