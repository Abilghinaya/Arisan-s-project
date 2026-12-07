"""Hierarki exception khusus domain arisan.

Semua exception turunan ``ArisanError`` dapat ditangkap oleh controller
dan diubah menjadi respons HTTP 400 yang ramah pengguna. Ini adalah
contoh **exception handling berlapis** pada pemrograman berorientasi objek.
"""


class ArisanError(Exception):
    """Base error utama ketika terjadi kesalahan pada domain arisan."""

    pass


class DataTidakValidError(ArisanError):
    """Data yang diinput tidak sesuai aturan validasi."""

    pass


class AnggotaTidakDitemukanError(ArisanError):
    """Anggota dengan ID tertentu tidak ditemukan."""

    pass


class AnggotaDuplikatError(ArisanError):
    """Terjadi kesamaan ID atau nama anggota."""

    pass


class SetoranDuplikatError(ArisanError):
    """Anggota mencoba setor dua kali pada putaran yang sama."""

    pass


class BelumLunasError(ArisanError):
    """Undian dijalankan sebelum semua anggota lunas."""

    pass


class ArisanSelesaiError(ArisanError):
    """Terjadi jika semua anggota sudah pernah menang (siklus selesai)."""

    pass


class ArisanSudahBerjalanError(ArisanError):
    """Anggota baru ditambahkan setelah arisan mulai berjalan."""

    pass


class ArisanBelumDisiapkanError(ArisanError):
    """Data konfigurasi arisan/pengurus belum ada di database."""

    pass
