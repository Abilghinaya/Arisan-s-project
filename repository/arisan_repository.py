"""Repository tabel ``arisan`` (baris tunggal id_arisan = 1)."""

from psycopg2.extras import RealDictCursor


class ArisanRepository:
    """Akses data konfigurasi arisan."""

    def ambil(self, conn):
        """Mengembalikan konfigurasi arisan atau ``None``."""
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id_arisan, nama_arisan, iuran, putaran_sekarang,
                       pengurus_id, dibuat_pada
                FROM public.arisan
                WHERE id_arisan = 1
                """
            )
            return cur.fetchone()

    def tambah(self, conn, nama: str, iuran: int, pengurus_id: int) -> None:
        """Membuat konfigurasi arisan tunggal."""
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.arisan
                    (id_arisan, nama_arisan, iuran, putaran_sekarang, pengurus_id)
                VALUES (1, %s, %s, 1, %s)
                """,
                (nama, iuran, pengurus_id),
            )

    def perbarui_putaran(self, conn, putaran: int) -> None:
        """Menyimpan nomor putaran terbaru."""
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE public.arisan
                SET putaran_sekarang = %s
                WHERE id_arisan = 1
                """,
                (putaran,),
            )

    def perbarui(self, conn, nama: str, iuran: int, pengurus_id: int) -> None:
        """Memperbarui nama, iuran, dan pengurus arisan."""
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE public.arisan
                SET nama_arisan = %s, iuran = %s, pengurus_id = %s
                WHERE id_arisan = 1
                """,
                (nama, iuran, pengurus_id),
            )
