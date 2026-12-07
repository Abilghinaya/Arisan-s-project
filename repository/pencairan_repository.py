"""Repository tabel ``pencairan``."""

from psycopg2.extras import RealDictCursor


class PencairanRepository:
    """Akses data pencairan dana untuk pemenang undian."""

    def semua(self, conn):
        """Mengembalikan seluruh pencairan, diurutkan dari yang paling lama."""
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id_pencairan, id_anggota, jumlah, putaran, tanggal
                FROM public.pencairan
                ORDER BY id_pencairan
                """
            )
            return cur.fetchall()

    def tambah(self, conn, pencairan) -> int:
        """Menyimpan objek pencairan dan mengembalikan ID database."""
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.pencairan (id_anggota, jumlah, putaran, tanggal)
                VALUES (%s, %s, %s, %s)
                RETURNING id_pencairan
                """,
                (
                    pencairan.anggota.id,
                    pencairan.jumlah,
                    pencairan.putaran,
                    pencairan.tanggal,
                ),
            )
            return cur.fetchone()[0]

    def total(self, conn) -> int:
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(SUM(jumlah), 0) FROM public.pencairan")
            return int(cur.fetchone()[0])
