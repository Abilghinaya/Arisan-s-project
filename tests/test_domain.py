"""Unit test untuk aturan bisnis OOP (tanpa database).

Jalankan dari folder ``kelompok PBO``::

    python -m unittest discover -s tests -t . -v
"""

import sys
import unittest
from pathlib import Path

# Pastikan folder proyek ada di sys.path saat test dijalankan.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import exception
from anggota import anggota
from arisan import arisan
from orang import orang
from pengurus import pengurus
from setoran import setoran
from undian import undian_acak, undian_urutan_tetap


class TestOrang(unittest.TestCase):
    def test_orang_valid(self):
        o = orang("  Ani  ", 28)
        self.assertEqual(o.nama, "Ani")
        self.assertEqual(o.umur, 28)
        self.assertIn("Ani", o.info())

    def test_nama_tidak_valid(self):
        with self.assertRaises(exception.DataTidakValidError):
            orang("", 20)
        with self.assertRaises(exception.DataTidakValidError):
            orang(123, 20)

    def test_umur_tidak_valid(self):
        with self.assertRaises(exception.DataTidakValidError):
            orang("Ani", "20")
        with self.assertRaises(exception.DataTidakValidError):
            orang("Ani", True)
        with self.assertRaises(exception.DataTidakValidError):
            orang("Ani", 0)


class TestAnggota(unittest.TestCase):
    def setUp(self):
        anggota.penghitung_id = 0

    def test_id_otomatis_berurutan(self):
        a = anggota("Budi", 20)
        b = anggota("Sari", 21)
        self.assertEqual(a.id, 1)
        self.assertEqual(b.id, 2)

    def test_id_dari_database(self):
        a = anggota("Budi", 20, id_anggota=17)
        self.assertEqual(a.id, 17)
        self.assertEqual(anggota.penghitung_id, 17)

    def test_riwayat_setoran(self):
        a = anggota("Budi", 20)
        s1 = setoran(a, 100000, 1)
        s2 = setoran(a, 100000, 2)
        a.catat_setoran(s1)
        a.catat_setoran(s2)

        self.assertTrue(a.sudah_setor(1))
        self.assertTrue(a.sudah_setor(2))
        self.assertFalse(a.sudah_setor(3))
        self.assertEqual(a.total_setoran(), 200000)
        self.assertEqual(len(a.riwayat_setoran), 2)

    def test_tandai_menang(self):
        a = anggota("Budi", 20)
        self.assertFalse(a.sudah_menang)
        a.tandai_menang()
        self.assertTrue(a.sudah_menang)


class TestArisan(unittest.TestCase):
    def setUp(self):
        anggota.penghitung_id = 0
        self.ketua = pengurus("Ani", 28, "Ketua")
        self.ar = arisan("Arisan Keluarga", 100000, self.ketua, undian_acak())

    def test_validasi_konstruktor(self):
        with self.assertRaises(exception.DataTidakValidError):
            arisan("", 100000, self.ketua, undian_acak())
        with self.assertRaises(exception.DataTidakValidError):
            arisan("Arisan", 0, self.ketua, undian_acak())
        with self.assertRaises(exception.DataTidakValidError):
            arisan("Arisan", 100000, "bukan pengurus", undian_acak())
        with self.assertRaises(exception.DataTidakValidError):
            arisan("Arisan", 100000, self.ketua, "bukan strategi")

    def test_tambah_anggota_dan_duplikat(self):
        a = self.ar.tambah_anggota("Budi", 20)
        b = self.ar.tambah_anggota("Sari", 21)
        self.assertEqual(a.id, 1)
        self.assertEqual(b.id, 2)
        self.assertEqual(len(self.ar.daftar_anggota()), 2)

        with self.assertRaises(exception.AnggotaDuplikatError):
            self.ar.tambah_anggota("  budi ", 25)

    def test_setoran_dan_lunas(self):
        a = self.ar.tambah_anggota("Budi", 20)
        b = self.ar.tambah_anggota("Sari", 21)

        self.assertFalse(self.ar.cek_lunas())
        self.assertEqual(len(self.ar.belum_setor()), 2)

        s = self.ar.terima_setoran(a.id)
        self.assertEqual(s.putaran, 1)
        self.assertFalse(self.ar.cek_lunas())

        with self.assertRaises(exception.SetoranDuplikatError):
            self.ar.terima_setoran(a.id)

        self.ar.terima_setoran(b.id)
        self.assertTrue(self.ar.cek_lunas())

    def test_tambah_anggota_setelah_arisan_berjalan(self):
        a = self.ar.tambah_anggota("Budi", 20)
        self.ar.tambah_anggota("Sari", 21)
        self.ar.terima_setoran(a.id)

        with self.assertRaises(exception.ArisanSudahBerjalanError):
            self.ar.tambah_anggota("Dewi", 22)

    def test_undian_belum_lunas(self):
        a = self.ar.tambah_anggota("Budi", 20)
        self.ar.tambah_anggota("Sari", 21)
        self.ar.terima_setoran(a.id)

        with self.assertRaises(exception.BelumLunasError):
            self.ar.undi_pemenang()

    def test_alur_undian_sampai_selesai(self):
        a = self.ar.tambah_anggota("Budi", 20)
        b = self.ar.tambah_anggota("Sari", 21)

        self.ar.terima_setoran(a.id)
        self.ar.terima_setoran(b.id)

        pemenang1 = self.ar.undi_pemenang()
        self.assertIn(pemenang1.anggota.nama, {"Budi", "Sari"})
        self.assertTrue(pemenang1.anggota.sudah_menang)
        self.assertEqual(self.ar.putaran_sekarang, 2)
        self.assertEqual(len(self.ar.kandidat_undian()), 1)
        self.assertFalse(self.ar.selesai())

        self.ar.terima_setoran(a.id)
        self.ar.terima_setoran(b.id)
        pemenang2 = self.ar.undi_pemenang()

        self.assertEqual(len(self.ar.daftar_pencairan), 2)
        self.assertTrue(self.ar.selesai())
        # Putaran tidak maju lagi setelah semua anggota menang.
        self.assertEqual(self.ar.putaran_sekarang, 2)
        self.assertNotEqual(pemenang1.anggota.id, pemenang2.anggota.id)

        with self.assertRaises(exception.ArisanSelesaiError):
            self.ar.undi_pemenang()

    def test_strategi_urutan_tetap(self):
        ar = arisan("Arisan Urut", 50000, pengurus("Ani", 28), undian_urutan_tetap())
        a = ar.tambah_anggota("Budi", 20)
        b = ar.tambah_anggota("Sari", 21)
        c = ar.tambah_anggota("Dewi", 22)
        for x in (a, b, c):
            ar.terima_setoran(x.id)

        pemenang = ar.undi_pemenang()
        self.assertEqual(pemenang.anggota.id, a.id)

    def test_tidak_bisa_undi_tanpa_anggota(self):
        with self.assertRaises(exception.DataTidakValidError):
            self.ar.undi_pemenang()


if __name__ == "__main__":
    unittest.main()
