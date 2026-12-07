"""Model anggota arisan.

``anggota`` mewarisi ``orang`` (inheritance) dan menambahkan:
- ID unik anggota (dibuat otomatis atau dipulihkan dari database),
- status pernah menang undian,
- riwayat setoran sebagai objek ``setoran``.
"""

from orang import orang


class anggota(orang):
    """Anggota arisan yang memiliki riwayat setoran dan status undian."""

    # Atribut class untuk pembuatan ID berurutan pada mode CLI/in-memory.
    penghitung_id = 0

    def __init__(
        self,
        nama: str,
        umur: int,
        id_anggota=None,
        sudah_menang: bool = False,
    ):
        super().__init__(nama, umur)

        if id_anggota is not None:
            # Dipakai saat memuat data dari PostgreSQL agar ID tetap sama.
            self._id = int(id_anggota)
            anggota.penghitung_id = max(anggota.penghitung_id, self._id)
        else:
            anggota.penghitung_id += 1  # atribut class
            self._id = anggota.penghitung_id  # simpan jadi instance

        self._sudah_menang = bool(sudah_menang)
        self._riwayat_setoran = []

    @property
    def id(self):
        return self._id

    @property
    def sudah_menang(self):
        return self._sudah_menang

    @property
    def riwayat_setoran(self):
        # Menampilkan dalam bentuk copy agar list internal tidak bisa diubah
        # langsung dari luar kelas.
        return self._riwayat_setoran.copy()

    def tandai_menang(self):
        """Menandai anggota sebagai pemenang undian."""
        self._sudah_menang = True

    def catat_setoran(self, setoran):
        """Menyimpan objek setoran ke riwayat anggota."""
        self._riwayat_setoran.append(setoran)

    def sudah_setor(self, putaran_kas):
        """Mengecek apakah anggota sudah setor pada putaran tertentu."""
        return any(x.putaran == putaran_kas for x in self._riwayat_setoran)

    def total_setoran(self):
        """Total nominal setoran anggota dari seluruh putaran."""
        return sum(x.jumlah for x in self._riwayat_setoran)

    def info(self):
        infoLama = super().info()
        status = "sudah menang" if self._sudah_menang else "belum menang"
        infoBaru = (
            f"Nomor anggota {self._id}, Status undian: {status}, "
            f"Total setoran {self.total_setoran()}"
        )
        return f"{infoLama}, {infoBaru}"
