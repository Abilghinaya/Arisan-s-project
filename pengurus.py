"""Model pengurus arisan.

``pengurus`` menerapkan **multiple inheritance** dari ``orang`` dan
``pengelolaan``. Kelas ini bertanggung jawab mengelola daftar anggota
(composition) dan menjadi pemilik data arisan di database.
"""

from orang import orang
from pengelolaan import pengelolaan
import exception


class pengurus(orang, pengelolaan):
    """Pengurus yang mengelola kumpulan anggota arisan."""

    def __init__(self, nama, umur, jabatan="ketua", id_pengurus=None):
        super().__init__(nama, umur)
        self.jabatan = jabatan  # encapsulation melalui property setter
        self._id = int(id_pengurus) if id_pengurus is not None else None
        self._anggota_dikelola = []

    @property
    def id(self):
        return self._id

    @property
    def jabatan(self):
        return self._jabatan

    @property
    def anggota_dikelola(self):
        return self._anggota_dikelola.copy()

    @jabatan.setter  # set jabatan
    def jabatan(self, jabatan):
        if not isinstance(jabatan, str):
            raise exception.DataTidakValidError("Jabatan harus berupa teks!")

        jabatan_bersih = jabatan.strip()
        if jabatan_bersih == "":
            raise exception.DataTidakValidError("Jabatan tidak boleh kosong!")

        self._jabatan = jabatan_bersih

    def kelola(self, anggota):
        """Menambahkan anggota ke daftar yang dikelola."""
        for x in self._anggota_dikelola:
            if x.id == anggota.id:
                raise exception.AnggotaDuplikatError("Id anggota telah terdaftar!")

        self._anggota_dikelola.append(anggota)

    def daftar_anggota(self):
        return self.anggota_dikelola  # panggil get anggota_dikelola

    def cari_anggota(self, id_cari):
        """Mencari anggota berdasarkan ID, raise jika tidak ditemukan."""
        for x in self._anggota_dikelola:
            if x.id == id_cari:
                return x

        raise exception.AnggotaTidakDitemukanError("Id anggota tidak ditemukan!")

    def info(self):
        jumlah_anggota = len(self.anggota_dikelola)
        infoLama = super().info()
        infoBaru = (
            f"Jabatan {self.jabatan}, Jumlah anggota yang dikelola {jumlah_anggota}"
        )
        return f"{infoLama}, {infoBaru}"
