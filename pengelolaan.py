"""Kontrak kerja (interface) untuk pengurus arisan.

``pengelolaan`` adalah abstract class yang mendefinisikan kemampuan
minimum seorang pengelola: menambah anggota dan menampilkan daftar
anggota. ``pengurus`` mengimplementasikan kontrak ini.
"""

from abc import ABC, abstractmethod


class pengelolaan(ABC):
    @abstractmethod
    def kelola(self, anggota):
        """Menambahkan satu anggota ke daftar yang dikelola."""

        pass

    @abstractmethod
    def daftar_anggota(self):
        """Mengembalikan daftar anggota yang dikelola."""

        pass
