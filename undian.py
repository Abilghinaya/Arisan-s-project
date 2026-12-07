"""Strategi pemilihan pemenang undian (Strategy Pattern).

``undian`` adalah abstract class. Dua implementasinya:
- ``undian_acak``      : memilih pemenang secara acak.
- ``undian_urutan_tetap`` : memilih anggota dengan ID terkecil.

Kelas ``arisan`` hanya bergantung pada kontrak ``undian`` sehingga
strategi dapat diganti tanpa mengubah logika arisan (polimorfisme).
"""

from abc import ABC, abstractmethod
import random
import exception


class undian(ABC):
    @abstractmethod
    def pilih_pemenang(self, kandidat):
        """Menerima list objek anggota dan mengembalikan satu objek anggota."""
        pass


class undian_acak(undian):
    def __init__(self, seed=None):
        self.pengacak = random.Random(seed)

    def pilih_pemenang(self, kandidat):
        if not kandidat:
            raise exception.DataTidakValidError("Kandidat tidak boleh kosong")
        return self.pengacak.choice(kandidat)


class undian_urutan_tetap(undian):
    """Strategi alternatif: pemenang adalah anggota dengan ID terkecil."""

    def pilih_pemenang(self, kandidat):
        if not kandidat:
            raise exception.DataTidakValidError("Kandidat tidak boleh kosong")
        return sorted(kandidat, key=lambda anggota: anggota.id)[0]
