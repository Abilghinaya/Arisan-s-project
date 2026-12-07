"""Service aplikasi arisan.

Service menjadi jembatan antara controller Flask dan lapisan domain:

1. Memuat seluruh agregat arisan dari PostgreSQL (hydrate).
2. Menjalankan aturan bisnis pada objek OOP (``arisan``).
3. Menyimpan perubahan kembali melalui repository.
4. Menyusun data siap-render untuk API/UI.

Dengan pola ini, kelas-kelas domain tetap tidak mengetahui SQL, dan
controller tetap tipis.
"""

import psycopg2

import exception
from anggota import anggota
from arisan import arisan
from pengurus import pengurus
from setoran import setoran
from pencairan import pencairan
from undian import undian_acak, undian_urutan_tetap

from database.connection import koneksi
from database.seed import kosongkan_data, seed
from repository.anggota_repository import AnggotaRepository
from repository.arisan_repository import ArisanRepository
from repository.pencairan_repository import PencairanRepository
from repository.pengurus_repository import PengurusRepository
from repository.setoran_repository import SetoranRepository


class ArisanService:
    """Use-case utama aplikasi arisan berbasis PostgreSQL."""

    def __init__(self):
        self.anggota_repo = AnggotaRepository()
        self.pengurus_repo = PengurusRepository()
        self.arisan_repo = ArisanRepository()
        self.setoran_repo = SetoranRepository()
        self.pencairan_repo = PencairanRepository()

    # ------------------------------------------------------------------
    # Hydration: database -> objek domain
    # ------------------------------------------------------------------
    def _strategi(self, metode: str):
        if metode == "acak":
            return undian_acak()
        if metode == "urutan_tetap":
            return undian_urutan_tetap()
        raise exception.DataTidakValidError(
            "Metode undian harus 'acak' atau 'urutan_tetap'."
        )

    def muat(self, conn, metode: str = "acak") -> arisan:
        """Membangun kembali objek ``arisan`` lengkap dari database."""
        baris_pengurus = self.pengurus_repo.ambil(conn)
        baris_arisan = self.arisan_repo.ambil(conn)

        if not baris_pengurus or not baris_arisan:
            raise exception.ArisanBelumDisiapkanError(
                "Data arisan belum diinisialisasi. Jalankan: "
                "python -m database.init_db"
            )

        ketua = pengurus(
            baris_pengurus["nama"],
            baris_pengurus["umur"],
            baris_pengurus["jabatan"],
            id_pengurus=baris_pengurus["id"],
        )

        peta_anggota = {}
        # Selaraskan penghitung ID domain dengan isi database. Ini penting
        # setelah reset agar ID anggota baru tidak melompat.
        anggota.penghitung_id = 0
        for baris in self.anggota_repo.semua(conn):
            objek = anggota(
                baris["nama_anggota"],
                baris["umur_anggota"],
                id_anggota=baris["id_anggota"],
                sudah_menang=baris["sudah_menang"],
            )
            ketua.kelola(objek)
            peta_anggota[objek.id] = objek

        hasil = arisan(
            baris_arisan["nama_arisan"],
            int(baris_arisan["iuran"]),
            ketua,
            self._strategi(metode),
            putaran_sekarang=int(baris_arisan["putaran_sekarang"]),
        )

        for baris in self.setoran_repo.semua(conn):
            pemilik = peta_anggota.get(baris["id_anggota"])
            if pemilik is None:
                raise exception.DataTidakValidError(
                    f"Setoran {baris['id_setoran']} merujuk anggota yang tidak ada."
                )
            objek = setoran(
                pemilik,
                int(baris["jumlah"]),
                int(baris["putaran"]),
                baris["tanggal"],
                id_setoran=baris["id_setoran"],
            )
            pemilik.catat_setoran(objek)
            hasil.pulihkan_setoran(objek)

        for baris in self.pencairan_repo.semua(conn):
            pemilik = peta_anggota.get(baris["id_anggota"])
            if pemilik is None:
                raise exception.DataTidakValidError(
                    f"Pencairan {baris['id_pencairan']} merujuk anggota yang tidak ada."
                )
            objek = pencairan(
                pemilik,
                int(baris["jumlah"]),
                int(baris["putaran"]),
                baris["tanggal"],
                id_pencairan=baris["id_pencairan"],
            )
            hasil.pulihkan_pencairan(objek)

        return hasil

    # ------------------------------------------------------------------
    # Presenter: objek domain -> dictionary JSON
    # ------------------------------------------------------------------
    def ke_state(self, objek_arisan: arisan) -> dict:
        """Menyusun state lengkap untuk dirender oleh UI."""
        daftar_anggota = objek_arisan.daftar_anggota()
        putaran = objek_arisan.putaran_sekarang

        transaksi = []
        for s in objek_arisan.daftar_setoran:
            transaksi.append(
                {
                    "id": s.id,
                    "tanggal": str(s.tanggal),
                    "jenis": s.jenis(),
                    "anggota": s.anggota.nama,
                    "putaran": s.putaran,
                    "jumlah": s.jumlah,
                }
            )
        for p in objek_arisan.daftar_pencairan:
            transaksi.append(
                {
                    "id": p.id,
                    "tanggal": str(p.tanggal),
                    "jenis": p.jenis(),
                    "anggota": p.anggota.nama,
                    "putaran": p.putaran,
                    "jumlah": p.jumlah,
                }
            )
        transaksi.sort(
            key=lambda item: (item["tanggal"], item["id"] or 0), reverse=True
        )

        total_setoran = sum(s.jumlah for s in objek_arisan.daftar_setoran)
        total_pencairan = sum(p.jumlah for p in objek_arisan.daftar_pencairan)
        pemenang_terakhir = objek_arisan.pemenang_terakhir
        daftar_pencairan = objek_arisan.daftar_pencairan
        pencairan_terakhir = (
            {
                "anggota": daftar_pencairan[-1].anggota.nama,
                "jumlah": daftar_pencairan[-1].jumlah,
                "putaran": daftar_pencairan[-1].putaran,
                "tanggal": str(daftar_pencairan[-1].tanggal),
            }
            if daftar_pencairan
            else None
        )

        return {
            "nama_arisan": objek_arisan.nama,
            "pengurus": objek_arisan.pengurus.info(),
            "pengurus_nama": objek_arisan.pengurus.nama,
            "jabatan": objek_arisan.pengurus.jabatan,
            "putaran_sekarang": putaran,
            "total_putaran": len(daftar_anggota),
            "iuran": objek_arisan.iuran,
            "total_pot": objek_arisan.iuran * len(daftar_anggota),
            "belum_setor": [a.nama for a in objek_arisan.belum_setor()],
            "kandidat": [a.nama for a in objek_arisan.kandidat_undian()],
            "pemenang_terakhir": pemenang_terakhir.nama if pemenang_terakhir else None,
            "pencairan_terakhir": pencairan_terakhir,
            "selesai": objek_arisan.selesai(),
            "lunas": objek_arisan.cek_lunas(),
            "anggota": [
                {
                    "id": a.id,
                    "nama": a.nama,
                    "umur": a.umur,
                    "sudah_menang": a.sudah_menang,
                    "setor_putaran_ini": a.sudah_setor(putaran),
                    "total_setoran": a.total_setoran(),
                }
                for a in daftar_anggota
            ],
            "transaksi": transaksi,
            "rekap": {
                "total_setoran": total_setoran,
                "total_pencairan": total_pencairan,
                "saldo": total_setoran - total_pencairan,
                "jumlah_pemenang": sum(1 for a in daftar_anggota if a.sudah_menang),
                "jumlah_anggota": len(daftar_anggota),
            },
        }

    # ------------------------------------------------------------------
    # Use case
    # ------------------------------------------------------------------
    def ambil_state(self, metode: str = "acak") -> dict:
        with koneksi() as conn:
            objek_arisan = self.muat(conn, metode)
            return self.ke_state(objek_arisan)

    def tambah_anggota(self, nama, umur) -> dict:
        with koneksi() as conn:
            objek_arisan = self.muat(conn)
            baru = objek_arisan.tambah_anggota(nama, umur)
            try:
                self.anggota_repo.tambah(conn, baru)
            except psycopg2.errors.UniqueViolation as exc:
                raise exception.AnggotaDuplikatError(
                    f"Anggota dengan nama '{baru.nama}' sudah ada di database."
                ) from exc
            return self.ke_state(objek_arisan)

    def catat_setoran(self, id_anggota: int, tanggal=None) -> dict:
        with koneksi() as conn:
            objek_arisan = self.muat(conn)
            baru = objek_arisan.terima_setoran(id_anggota, tanggal)
            id_database = self.setoran_repo.tambah(conn, baru)
            baru.tetapkan_id(id_database)
            return self.ke_state(objek_arisan)

    def jalankan_undian(self, metode: str = "acak") -> dict:
        with koneksi() as conn:
            objek_arisan = self.muat(conn, metode)
            pemenang = objek_arisan.undi_pemenang()
            id_database = self.pencairan_repo.tambah(conn, pemenang)
            pemenang.tetapkan_id(id_database)
            self.anggota_repo.perbarui_sudah_menang(conn, pemenang.anggota)
            self.arisan_repo.perbarui_putaran(conn, objek_arisan.putaran_sekarang)
            return self.ke_state(objek_arisan)

    def reset(self) -> dict:
        with koneksi() as conn:
            kosongkan_data(conn)
            seed(conn, dengan_demo=True)
            objek_arisan = self.muat(conn)
            return self.ke_state(objek_arisan)
