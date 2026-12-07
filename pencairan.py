"""Model transaksi pencairan dana arisan untuk pemenang undian."""

from transaksi import transaksi
import exception


class pencairan(transaksi):
    """Pencairan total pot arisan kepada pemenang undian."""

    def __init__(self, anggota, jumlah, putaran, tanggal=None, id_pencairan=None):
        super().__init__(anggota, jumlah, tanggal, id_transaksi=id_pencairan)
        self.putaran = putaran

    @property
    def putaran(self):
        return self._putaran

    @putaran.setter
    def putaran(self, putaran):
        if not isinstance(putaran, int):
            raise exception.DataTidakValidError("Putaran harus berupa int")

        if isinstance(putaran, bool):
            raise exception.DataTidakValidError("Putaran harus berupa int")

        if putaran <= 0:
            raise exception.DataTidakValidError("Putaran harus lebih dari 0")

        self._putaran = putaran

    def jenis(self):
        return "Pencairan"

    def info(self):  # dari file anggota, menerima .nama nya
        return (
            f"Nama: {self.anggota.nama}, Total pot: {self.jumlah}, "
            f"Putaran: {self.putaran}, Tanggal: {self.tanggal}"
        )
