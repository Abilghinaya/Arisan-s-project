"""Kontrak dasar untuk semua transaksi arisan.

``transaksi`` adalah **abstract class** (ABC) yang mewajibkan setiap
turunan mengimplementasikan ``jenis()`` dan ``info()``. Dengan demikian
``setoran`` dan ``pencairan`` memiliki perilaku polimorfik yang sama
tetapi isi berbeda.
"""

from abc import ABC, abstractmethod
from datetime import date
import exception


class transaksi(ABC):
    """Base class transaksi: menyimpan anggota, nominal, dan tanggal."""

    def __init__(self, anggota, jumlah, tanggal=None, id_transaksi=None):
        self._anggota = anggota
        self.jumlah = jumlah
        self._id = int(id_transaksi) if id_transaksi is not None else None

        if tanggal is not None:
            self._tanggal = tanggal
        else:
            self._tanggal = date.today()

    @property
    def id(self):
        return self._id

    def tetapkan_id(self, id_transaksi):
        """Menyimpan ID database setelah insert (dipakai repository/service)."""
        self._id = int(id_transaksi)

    @property
    def anggota(self):
        return self._anggota

    @property
    def jumlah(self):
        return self._jumlah

    @property
    def tanggal(self):
        return self._tanggal

    @jumlah.setter
    def jumlah(self, jumlah):
        if not isinstance(jumlah, int):
            raise exception.DataTidakValidError("Jumlah harus berupa int")

        if isinstance(jumlah, bool):
            raise exception.DataTidakValidError("Jumlah harus berupa int")

        if jumlah <= 0:
            raise exception.DataTidakValidError("Jumlah harus lebih dari 0")

        self._jumlah = jumlah

    @abstractmethod
    def jenis(self):
        """Mengembalikan nama jenis transaksi."""

        pass

    @abstractmethod
    def info(self):
        """Mengembalikan deskripsi transaksi."""

        pass
