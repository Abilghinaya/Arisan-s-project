"""Repository tabel ``anggota``."""

from psycopg2.extras import RealDictCursor


class AnggotaRepository:
    """Akses data anggota arisan."""

    def semua(self, conn):
        """Mengembalikan seluruh anggota diurutkan berdasarkan ID."""
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id_anggota, nama_anggota, umur_anggota,
                       sudah_menang, dibuat_pada
                FROM public.anggota
                ORDER BY id_anggota
                """
            )
            return cur.fetchall()

    def tambah(self, conn, anggota) -> int:
        """Menyimpan anggota dengan ID dari objek domain.

        Kolom ID memakai ``GENERATED ALWAYS AS IDENTITY`` pada dump asli,
        sehingga diperlukan ``OVERRIDING SYSTEM VALUE``. Setelah insert,
        sequence diselaraskan kembali dengan ID maksimum.
        """
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.anggota
                    (id_anggota, nama_anggota, umur_anggota, sudah_menang)
                OVERRIDING SYSTEM VALUE
                VALUES (%s, %s, %s, %s)
                RETURNING id_anggota
                """,
                (
                    anggota.id,
                    anggota.nama,
                    anggota.umur,
                    anggota.sudah_menang,
                ),
            )
            id_tersimpan = cur.fetchone()[0]
            cur.execute(
                """
                SELECT setval(
                    pg_get_serial_sequence('public.anggota', 'id_anggota'),
                    (SELECT MAX(id_anggota) FROM public.anggota)
                )
                """
            )
            return id_tersimpan

    def perbarui_sudah_menang(self, conn, anggota) -> None:
        """Menyimpan status sudah menang milik anggota."""
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE public.anggota
                SET sudah_menang = %s
                WHERE id_anggota = %s
                """,
                (anggota.sudah_menang, anggota.id),
            )

    def jumlah(self, conn) -> int:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM public.anggota")
            return cur.fetchone()[0]
