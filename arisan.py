"""Model agregat utama arisan.

Kelas ``arisan`` menyatukan pengurus, anggota, setoran, pencairan, dan
strategi undian. Seluruh aturan bisnis utama berada di kelas ini agar
controller (Flask) tetap tipis dan tidak menyimpan logika domain.
"""

from anggota import anggota
from pengurus import pengurus
from setoran import setoran
from pencairan import pencairan
from undian import undian
import exception


class arisan:
    """Agregat arisan: satu pengurus, banyak anggota, dan riwayat transaksi."""

    def __init__(self, nama, iuran, ketua, strategi_undian, putaran_sekarang=1):
        # validasi nama
        if not isinstance(nama, str):
            raise exception.DataTidakValidError("Nama arisan harus berupa teks")
        nama_bersih = nama.strip()
        if nama_bersih == "":
            raise exception.DataTidakValidError("Nama arisan tidak boleh kosong")

        # validasi iuran
        if not isinstance(iuran, int) or isinstance(iuran, bool):
            raise exception.DataTidakValidError("Iuran harus berupa int")
        if iuran <= 0:
            raise exception.DataTidakValidError("Iuran harus lebih dari 0")

        # validasi putaran (dipakai saat memuat data dari database)
        if not isinstance(putaran_sekarang, int) or isinstance(putaran_sekarang, bool):
            raise exception.DataTidakValidError("Putaran harus berupa int")
        if putaran_sekarang <= 0:
            raise exception.DataTidakValidError("Putaran harus lebih dari 0")

        # validasi dependensi
        if not isinstance(ketua, pengurus):
            raise exception.DataTidakValidError("Ketua harus berupa objek pengurus")
        if not isinstance(strategi_undian, undian):
            raise exception.DataTidakValidError(
                "Strategi undian harus turunan class undian"
            )

        self._nama = nama_bersih
        self._iuran = iuran
        self._pengurus = ketua
        self._strategi_undian = strategi_undian
        self._putaran_sekarang = putaran_sekarang
        self._daftar_setoran = []
        self._daftar_pencairan = []

    # ---------- property ----------
    @property
    def nama(self):
        return self._nama

    @property
    def iuran(self):
        return self._iuran

    @property
    def putaran_sekarang(self):
        return self._putaran_sekarang

    @property
    def pengurus(self):
        return self._pengurus

    @property
    def daftar_setoran(self):
        return self._daftar_setoran.copy()

    @property
    def daftar_pencairan(self):
        return self._daftar_pencairan.copy()

    @property
    def pemenang_terakhir(self):
        """Pemenang dari pencairan terakhir (atau ``None``)."""
        if not self._daftar_pencairan:
            return None
        return self._daftar_pencairan[-1].anggota

    def pulihkan_setoran(self, setoran):
        """Menambahkan setoran lama saat memuat data dari database."""
        self._daftar_setoran.append(setoran)

    def pulihkan_pencairan(self, pencairan):
        """Menambahkan pencairan lama saat memuat data dari database."""
        self._daftar_pencairan.append(pencairan)

    # ---------- anggota ----------
    def tambah_anggota(self, nama, umur):
        # cek sebelum buat objek
        if self._daftar_setoran or self._daftar_pencairan:
            raise exception.ArisanSudahBerjalanError(
                "Anggota tidak bisa ditambah, arisan sudah berjalan"
            )

        # buat objek anggota, jika lolos cek di atas
        baru = anggota(nama, umur)

        # duplikat nama (case-insensitive)
        for x in self._pengurus.daftar_anggota():
            if x.nama.lower() == baru.nama.lower():
                raise exception.AnggotaDuplikatError(
                    f"Anggota dengan nama '{baru.nama}' sudah ada!"
                )

        self._pengurus.kelola(baru)
        return baru

    def daftar_anggota(self):
        return self._pengurus.daftar_anggota()

    # ---------- setoran ----------
    def terima_setoran(self, id_anggota, tanggal=None):
        a = self._pengurus.cari_anggota(id_anggota)

        if self.selesai():
            raise exception.ArisanSelesaiError(
                "Arisan sudah selesai, tidak ada putaran baru"
            )

        if a.sudah_setor(self._putaran_sekarang):
            raise exception.SetoranDuplikatError(
                f"{a.nama} sudah setor di putaran {self._putaran_sekarang}!"
            )

        s = setoran(a, self._iuran, self._putaran_sekarang, tanggal)
        a.catat_setoran(s)
        self._daftar_setoran.append(s)
        return s

    def belum_setor(self):
        return [
            a for a in self.daftar_anggota() if not a.sudah_setor(self._putaran_sekarang)
        ]

    def cek_lunas(self):
        anggota_ada = self.daftar_anggota()
        if not anggota_ada:
            return False
        return all(a.sudah_setor(self._putaran_sekarang) for a in anggota_ada)

    # ---------- undian ----------
    def kandidat_undian(self):
        return [a for a in self.daftar_anggota() if not a.sudah_menang]

    def selesai(self):
        anggota_ada = self.daftar_anggota()
        return len(anggota_ada) > 0 and len(self.kandidat_undian()) == 0

    def undi_pemenang(self):
        anggota_ada = self.daftar_anggota()
        if not anggota_ada:
            raise exception.DataTidakValidError("Belum ada anggota yang terdaftar")

        kandidat = self.kandidat_undian()
        if not kandidat:
            raise exception.ArisanSelesaiError("Semua anggota sudah menang, arisan selesai")

        if not self.cek_lunas():
            nama_belum = ", ".join(a.nama for a in self.belum_setor())
            raise exception.BelumLunasError(
                f"Putaran {self._putaran_sekarang} belum lunas. Belum setor: {nama_belum}"
            )

        pemenang = self._strategi_undian.pilih_pemenang(kandidat)
        pemenang.tandai_menang()

        total_pot = self._iuran * len(anggota_ada)
        p = pencairan(pemenang, total_pot, self._putaran_sekarang)
        self._daftar_pencairan.append(p)

        # Putaran hanya maju jika masih ada anggota yang belum menang.
        # Jika semua sudah menang, arisan selesai pada putaran terakhir.
        if any(not a.sudah_menang for a in anggota_ada):
            self._putaran_sekarang += 1
        return p

    # ---------- laporan ----------
    def riwayat_setoran(self):
        return [s.info() for s in self._daftar_setoran]

    def riwayat_pencairan(self):
        return [p.info() for p in self._daftar_pencairan]

    def status_putaran(self):
        hasil = []
        for a in self.daftar_anggota():
            status = "SUDAH" if a.sudah_setor(self._putaran_sekarang) else "BELUM"
            hasil.append(f"[{a.id}] {a.nama}: {status} setor")
        return hasil

    def info(self):
        return (
            f"Arisan {self._nama} | Iuran: {self._iuran} | "
            f"Putaran sekarang: {self._putaran_sekarang} | "
            f"Anggota: {len(self.daftar_anggota())} | "
            f"Ketua: {self._pengurus.nama}"
        )
