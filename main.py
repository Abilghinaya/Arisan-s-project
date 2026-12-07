import exception
from pengurus import pengurus
from undian import undian_acak
from arisan import arisan


def baca_int(prompt):
    try:
        return int(input(prompt).strip())
    except ValueError:
        raise exception.DataTidakValidError("Input harus berupa angka bulat")


def tampilkan_menu():
    print("\n=== ARISAN ===")
    print("1. Tambah anggota")
    print("2. Terima setoran")
    print("3. Lihat daftar anggota")
    print("4. Status setoran putaran ini")
    print("5. Undi pemenang")
    print("6. Riwayat transaksi")
    print("7. Info arisan")
    print("0. Keluar")


def menu_tambah_anggota(ar):
    nama = input("Nama anggota: ")
    umur = baca_int("Umur: ")
    a = ar.tambah_anggota(nama, umur)
    print(f"Berhasil ditambahkan: {a.info()}")


def menu_terima_setoran(ar):
    id_anggota = baca_int("ID anggota: ")
    s = ar.terima_setoran(id_anggota)
    print(f"Setoran diterima: {s.info()}")


def menu_daftar_anggota(ar):
    daftar = ar.daftar_anggota()
    if not daftar:
        print("Belum ada anggota.")
        return
    for a in daftar:
        print("-", a.info())


def menu_status_setoran(ar):
    if not ar.daftar_anggota():
        print("Belum ada anggota.")
        return
    print(f"Putaran {ar.putaran_sekarang}:")
    for baris in ar.status_putaran():
        print("-", baris)
    print("Lunas." if ar.cek_lunas() else "Belum lunas.")


def menu_undi(ar):
    p = ar.undi_pemenang()
    print("Pemenang undian putaran ini:")
    print("-", p.info())


def menu_riwayat(ar):
    print("-- Riwayat setoran --")
    setoran_list = ar.riwayat_setoran()
    if not setoran_list:
        print("(kosong)")
    for baris in setoran_list:
        print("-", baris)

    print("-- Riwayat pencairan --")
    pencairan_list = ar.riwayat_pencairan()
    if not pencairan_list:
        print("(kosong)")
    for baris in pencairan_list:
        print("-", baris)


def main():
    print("Setup arisan baru")
    try:
        nama_ketua = input("Nama ketua: ")
        umur_ketua = baca_int("Umur ketua: ")
        ketua = pengurus(nama_ketua, umur_ketua)

        nama_arisan = input("Nama arisan: ")
        iuran = baca_int("Iuran per anggota per putaran: ")
        ar = arisan(nama_arisan, iuran, ketua, undian_acak())
    except exception.ArisanError as e:
        print(f"Gagal membuat arisan: {e}")
        return

    aksi = {
        "1": menu_tambah_anggota,
        "2": menu_terima_setoran,
        "3": menu_daftar_anggota,
        "4": menu_status_setoran,
        "5": menu_undi,
        "6": menu_riwayat,
        "7": lambda a: print(a.info()),
    }

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "0":
            print("Terima kasih, sampai jumpa!")
            break

        fungsi = aksi.get(pilihan)
        if fungsi is None:
            print("Pilihan tidak tersedia.")
            continue

        try:
            fungsi(ar)
        except exception.ArisanError as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()