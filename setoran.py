"""Model transaksi setoran anggota."""

from transaksi import transaksi
import exception


class setoran(transaksi):
    """Setoran iuran anggota pada putaran tertentu."""

    def __init__(self, anggota, jumlah, putaran, tanggal=None, id_setoran=None):
        super().__init__(anggota, jumlah, tanggal, id_transaksi=id_setoran)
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
        return "Setoran"

    def info(self):  # menerima .nama, karena ia menerimanya dari anggota
        return (
            f"Nama: {self.anggota.nama}, Jumlah Setor: {self.jumlah}, "
            f"Putaran: {self.putaran}, Tanggal: {self.tanggal}"
        )
