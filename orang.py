"""Model dasar untuk semua manusia di dalam sistem arisan.

Kelas ``orang`` menerapkan konsep **encapsulation** (atribut privat
``_nama`` dan ``_umur``) serta **validasi melalui property setter**.
Kelas ini menjadi *parent* dari ``anggota`` dan ``pengurus``.
"""

import exception


class orang:
    """Representasi umum seorang orang (nama dan umur)."""

    def __init__(self, nama: str, umur: int):
        # Setter dijalankan otomatis sehingga data langsung divalidasi.
        self.nama = nama
        self.umur = umur

    @property  # getter
    def nama(self) -> str:
        return self._nama

    @property
    def umur(self) -> int:
        return self._umur

    @nama.setter  # setter
    def nama(self, nama: str):
        if not isinstance(nama, str):
            raise exception.DataTidakValidError("Nama harus bertipe String")

        nama_bersih = nama.strip()
        if nama_bersih == "":
            raise exception.DataTidakValidError("Nama tidak boleh kosong")

        self._nama = nama_bersih

    @umur.setter
    def umur(self, umur: int):
        if not isinstance(umur, int):
            raise exception.DataTidakValidError("Umur harus berupa int")

        # bool adalah turunan int di Python, sehingga perlu dicek terpisah.
        if isinstance(umur, bool):
            raise exception.DataTidakValidError("Umur harus berupa int")

        if umur <= 0:
            raise exception.DataTidakValidError("Umur harus lebih dari 0")

        self._umur = umur

    def info(self):
        """Mengembalikan deskripsi singkat objek."""
        return f"Nama: {self._nama}, Umur: {self._umur} tahun"
