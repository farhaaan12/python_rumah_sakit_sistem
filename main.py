"""Program Pendaftaran Pasien (Rumah Sakit) - CRUD sederhana berbasis list of dict."""

# /===== Data Model =====/
pasien_list = [
    {"id_pasien": 1, "nama": "Andi", "umur": 25, "keluhan": "Batuk", "no_hp": "081234567890", "alamat": "Tangerang"},
    {"id_pasien": 2, "nama": "Budi", "umur": 40, "keluhan": "Flu", "no_hp": "082345678920", "alamat": "Jakarta"},
    {"id_pasien": 3, "nama": "Arif", "umur": 30, "keluhan": "Batuk", "no_hp": "081278945631", "alamat": "Tangerang"},
    {"id_pasien": 4, "nama": "Rifki", "umur": 52, "keluhan": "Demam", "no_hp": "085712345672", "alamat": "Tangerang Selatan"},
    {"id_pasien": 5, "nama": "Nanda", "umur": 45, "keluhan": "Mual", "no_hp": "081923456783", "alamat": "Tangerang"},
]

# Recycle bin: pasien yang dihapus disimpan di sini dan bisa dipulihkan
recycle_bin = []

# Counter ID: hanya naik, sehingga ID pasien yang sudah dihapus tidak dipakai ulang
id_terakhir = max(p["id_pasien"] for p in pasien_list)

# Pilihan keluhan umum (menghindari ketikan bebas yang tidak seragam)
KELUHAN_UMUM = ["Batuk", "Flu", "Demam", "Mual", "Sakit Kepala", "Sakit Perut"]

KOLOM_DATA = ["nama", "umur", "keluhan", "no_hp", "alamat"]


# /===== Helper Umum =====/
def generate_id():
    """Buat ID pasien baru (counter naik terus, tidak pernah memakai ulang ID lama)."""
    global id_terakhir
    id_terakhir += 1
    return id_terakhir


def konfirmasi(pesan):
    """Tanya y/n sampai jawabannya valid. Return True untuk 'y', False untuk 'n'."""
    while True:
        jawab = input(f"{pesan} (y/n): ").strip().lower()
        if jawab in ("y", "n"):
            return jawab == "y"
        print("Pilihan tidak valid! Masukkan 'y' atau 'n'.")


def tampil_menu(judul, opsi):
    """Cetak menu bernomor dan return nomor pilihan (int) yang valid."""
    print("\n" + "=" * 35)
    print(judul)
    for nomor, teks in enumerate(opsi, start=1):
        print(f"{nomor}. {teks}")
    print("=" * 35)
    while True:
        pilihan = input("Pilih menu: ").strip()
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(opsi):
            return int(pilihan)
        print(f"Pilihan tidak valid! Silakan pilih 1-{len(opsi)}.")


def tampilkan_pasien(p):
    """Tampilkan detail satu pasien (dipakai Tambah, Ubah, Hapus, Cari)."""
    print("-" * 50)
    print(f"ID            : {p.get('id_pasien', '(dibuat otomatis)')}")
    print(f"Nama Pasien   : {p['nama']}")
    print(f"Umur          : {p['umur']}")
    print(f"Keluhan       : {p['keluhan']}")
    print(f"No HP         : {p['no_hp']}")
    print(f"Alamat        : {p['alamat']}")
    print("-" * 50)


def cetak_tabel(data):
    """Cetak sekumpulan pasien dalam bentuk tabel."""
    print("-" * 95)
    print(
        f"{'ID':<5}{'Nama Pasien':<20}{'Umur':<8}"
        f"{'Keluhan':<20}{'No HP':<20}{'Alamat':<20}"
    )
    print("-" * 95)
    for p in data:
        print(
            f"{p['id_pasien']:<5}{p['nama']:<20}{p['umur']:<8}"
            f"{p['keluhan']:<20}{p['no_hp']:<20}{p['alamat']:<20}"
        )
    print("-" * 95)


# /===== Validasi Input =====/
def valid_nama(teks):
    """Nama hanya huruf (boleh spasi, titik, apostrof, strip). Return (valid, hasil/pesan)."""
    bersih = teks.replace(" ", "").replace(".", "").replace("'", "").replace("-", "")
    if bersih.isalpha():
        return True, " ".join(teks.split()).title()
    return False, "Nama hanya boleh berisi huruf."


def valid_umur(teks):
    """Umur harus angka 1-120."""
    if teks.isdigit() and 1 <= int(teks) <= 120:
        return True, int(teks)
    return False, "Umur harus berupa angka antara 1 sampai 120."


def valid_no_hp(teks):
    """No HP harus 10-13 digit angka."""
    if teks.isdigit() and 10 <= len(teks) <= 13:
        return True, teks
    return False, "No HP harus berupa 10-13 digit angka."


def valid_alamat(teks):
    """Alamat tidak boleh hanya angka; format diseragamkan (Title Case)."""
    if teks.replace(" ", "").isdigit():
        return False, "Alamat tidak boleh hanya berisi angka."
    return True, " ".join(teks.split()).title()


def valid_keluhan_lain(teks):
    """Keluhan manual hanya huruf."""
    bersih = teks.replace(" ", "").replace("-", "")
    if bersih.isalpha():
        return True, " ".join(teks.split()).title()
    return False, "Keluhan hanya boleh berisi huruf."


def ambil_input(pesan, validator, lama=None):
    """Minta input sampai lolos validator.

    Jika `lama` diisi (mode ubah data), menekan Enter mempertahankan nilai lama.
    """
    while True:
        nilai = input(pesan).strip()
        if not nilai:
            if lama is not None:
                return lama
            print("Input tidak boleh kosong! Silakan isi data.")
            continue
        valid, hasil = validator(nilai)
        if valid:
            return hasil
        print(f"Data tidak valid! {hasil}")


def pilih_keluhan(lama=None):
    """Pilih keluhan dari daftar umum, atau ketik sendiri lewat opsi 'Lainnya'."""
    print("Pilih Keluhan:")
    for nomor, k in enumerate(KELUHAN_UMUM, start=1):
        print(f"  {nomor}. {k}")
    lainnya = len(KELUHAN_UMUM) + 1
    print(f"  {lainnya}. Lainnya (ketik sendiri)")
    petunjuk = f" [Enter = {lama}]" if lama is not None else ""
    while True:
        pilihan = input(f"Nomor keluhan{petunjuk}: ").strip()
        if not pilihan and lama is not None:
            return lama
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(KELUHAN_UMUM):
            return KELUHAN_UMUM[int(pilihan) - 1]
        if pilihan == str(lainnya):
            return ambil_input("Ketik keluhan: ", valid_keluhan_lain)
        print(f"Pilihan tidak valid! Masukkan angka 1-{lainnya}.")


def cek_duplikat(nama, no_hp, abaikan_id=None):
    """Return True jika sudah ada pasien lain dengan nama DAN no HP yang sama."""
    for p in pasien_list:
        if p["id_pasien"] == abaikan_id:
            continue
        if p["nama"].lower() == nama.lower() and p["no_hp"] == no_hp:
            return True
    return False


# /===== Pencarian (dipakai Cari, Ubah, Hapus) =====/
def filter_search(pesan="=== CARI PASIEN ===", tampilkan_semua=True):
    """Cari pasien berdasarkan ID atau nama (sebagian). Return dict pasien atau None."""
    if not pasien_list:
        print("\nData pasien belum ada.")
        return None

    if tampilkan_semua:
        print("\n=== DATA SELURUH PASIEN ===")
        cetak_tabel(pasien_list)

    while True:
        print(f"\n{pesan}")
        filter_data = input("Masukkan ID atau Nama pasien (ketik '0' untuk batal): ").strip()

        if not filter_data:
            print("Input tidak boleh kosong.")
            continue

        if filter_data == "0":
            print("Pencarian dibatalkan.")
            return None

        kandidat_pasien = []
        if filter_data.isdigit():
            id_cari = int(filter_data)
            for pasien in pasien_list:
                if pasien["id_pasien"] == id_cari:
                    kandidat_pasien.append(pasien)
                    break
        else:
            nama_cari = filter_data.lower()
            for pasien in pasien_list:
                if nama_cari in pasien["nama"].lower():
                    kandidat_pasien.append(pasien)

        if not kandidat_pasien:
            print(f"\nData pasien '{filter_data}' tidak ditemukan.")
            if konfirmasi("Ingin mencoba cari lagi?"):
                continue
            return None

        if len(kandidat_pasien) > 1:
            print(f"\nDitemukan {len(kandidat_pasien)} pasien dengan nama mirip '{filter_data}':")
            cetak_tabel(kandidat_pasien)
            while True:
                id_spesifik = input("\nMasukkan ID Pasien yang tepat dari daftar di atas (ketik '0' untuk batal): ").strip()
                if not id_spesifik.isdigit():
                    print("Input tidak valid! Harap masukkan angka ID.")
                    continue
                if int(id_spesifik) == 0:
                    return None
                for p in kandidat_pasien:
                    if p["id_pasien"] == int(id_spesifik):
                        return p
                print("ID yang Anda masukkan tidak ada dalam daftar di atas.")

        return kandidat_pasien[0]


# /===== READ =====/
def daftar_pasien():
    """Tampilkan seluruh data pasien."""
    print("\n=== DAFTAR PASIEN ===")
    if not pasien_list:
        print("Data pasien belum ada.")
        return
    cetak_tabel(pasien_list)
    print(f"Total: {len(pasien_list)} pasien")


def cari_pasien():
    """Cari satu pasien lalu tampilkan detailnya."""
    pasien_ditemukan = filter_search("=== CARI PASIEN ===")
    if not pasien_ditemukan:
        return
    print("\nData Pasien:")
    tampilkan_pasien(pasien_ditemukan)


def urutkan_pasien():
    """Tampilkan pasien terurut berdasarkan ID, nama, atau umur."""
    if not pasien_list:
        print("\nData pasien belum ada.")
        return
    pilihan = tampil_menu("=== URUTKAN BERDASARKAN ===", ["ID", "Nama", "Umur", "Batal"])
    if pilihan == 4:
        return
    kolom = {1: "id_pasien", 2: "nama", 3: "umur"}[pilihan]
    terbalik = konfirmasi("Urutkan dari besar ke kecil / Z-A (descending)?")

    def kunci(p):
        return p[kolom].lower() if isinstance(p[kolom], str) else p[kolom]

    hasil = sorted(pasien_list, key=kunci, reverse=terbalik)
    arah = "menurun" if terbalik else "menaik"
    print(f"\n=== PASIEN DIURUTKAN: {kolom.replace('id_pasien', 'ID').upper()} ({arah}) ===")
    cetak_tabel(hasil)


def rekap_pasien(kolom, judul):
    """Tampilkan jumlah pasien per nilai pada `kolom` (mis. keluhan atau alamat)."""
    if not pasien_list:
        print("\nData pasien belum ada.")
        return
    rekap = {}
    for p in pasien_list:
        rekap[p[kolom]] = rekap.get(p[kolom], 0) + 1
    print(f"\n=== {judul} ===")
    for nilai, jumlah in sorted(rekap.items(), key=lambda x: (-x[1], x[0])):
        print(f"{nilai:<22}: {jumlah} pasien")
    print(f"{'Total':<22}: {len(pasien_list)} pasien")


def menu_report():
    """Sub menu Report: lihat semua, cari, urutkan, dan laporan rekap."""
    while True:
        pilihan = tampil_menu(
            "=== MENU REPORT ===",
            [
                "Tampilkan Seluruh Pasien",
                "Cari Data Pasien",
                "Urutkan Pasien",
                "Jumlah Pasien per Keluhan",
                "Jumlah Pasien per Kota/Alamat",
                "Kembali ke Menu Utama",
            ],
        )
        if pilihan == 1:
            daftar_pasien()
        elif pilihan == 2:
            cari_pasien()
        elif pilihan == 3:
            urutkan_pasien()
        elif pilihan == 4:
            rekap_pasien("keluhan", "JUMLAH PASIEN PER KELUHAN")
        elif pilihan == 5:
            rekap_pasien("alamat", "JUMLAH PASIEN PER KOTA/ALAMAT")
        else:
            return


# /===== CREATE =====/
def tambah_pasien():
    """Proses satu kali penambahan pasien: input, ringkasan, konfirmasi, simpan."""
    print("\n=== TAMBAH DATA PASIEN ===")
    nama = ambil_input("Masukkan Nama Pasien      : ", valid_nama)
    umur = ambil_input("Masukkan Umur Pasien (1-120): ", valid_umur)
    keluhan = pilih_keluhan()
    no_hp = ambil_input("Masukkan No HP Pasien (10-13 digit): ", valid_no_hp)
    alamat = ambil_input("Masukkan Alamat Pasien    : ", valid_alamat)

    if cek_duplikat(nama, no_hp):
        print(f"\nPasien '{nama}' dengan No HP {no_hp} sudah terdaftar. Data tidak disimpan.")
        return

    data_pasien = {"nama": nama, "umur": umur, "keluhan": keluhan, "no_hp": no_hp, "alamat": alamat}

    print("\n--- Ringkasan Data Pasien ---")
    tampilkan_pasien(data_pasien)

    if konfirmasi("Simpan data pasien ini?"):
        data_pasien = {"id_pasien": generate_id(), **data_pasien}
        pasien_list.append(data_pasien)
        print("\nPasien berhasil ditambahkan:")
        tampilkan_pasien(data_pasien)
    else:
        print("\nPenambahan data pasien dibatalkan.")


def input_pasien():
    """Sub menu Tambah: tambah pasien baru atau kembali."""
    while True:
        pilihan = tampil_menu("=== MENU TAMBAH DATA ===", ["Tambah Pasien Baru", "Kembali ke Menu Utama"])
        if pilihan == 1:
            tambah_pasien()
        else:
            return


# /===== UPDATE =====/
def ubah_pasien():
    """Proses satu kali pengubahan data pasien (Enter = pertahankan nilai lama)."""
    pasien_ditemukan = filter_search("=== UBAH DATA PASIEN ===")
    if not pasien_ditemukan:
        return

    print("\n--- Data Pasien Saat Ini ---")
    tampilkan_pasien(pasien_ditemukan)
    if not konfirmasi("Lanjutkan mengubah data pasien ini?"):
        print("\nPerubahan dibatalkan.")
        return

    print("\n--- Masukkan Data Baru (tekan Enter untuk mempertahankan nilai lama) ---")
    baru = pasien_ditemukan.copy()
    baru["nama"] = ambil_input(f"Nama    [{pasien_ditemukan['nama']}]: ", valid_nama, pasien_ditemukan["nama"])
    baru["umur"] = ambil_input(f"Umur    [{pasien_ditemukan['umur']}]: ", valid_umur, pasien_ditemukan["umur"])
    baru["keluhan"] = pilih_keluhan(pasien_ditemukan["keluhan"])
    baru["no_hp"] = ambil_input(f"No HP   [{pasien_ditemukan['no_hp']}]: ", valid_no_hp, pasien_ditemukan["no_hp"])
    baru["alamat"] = ambil_input(f"Alamat  [{pasien_ditemukan['alamat']}]: ", valid_alamat, pasien_ditemukan["alamat"])

    if baru == pasien_ditemukan:
        print("\nTidak ada perubahan data.")
        return

    if cek_duplikat(baru["nama"], baru["no_hp"], abaikan_id=pasien_ditemukan["id_pasien"]):
        print(f"\nPasien '{baru['nama']}' dengan No HP {baru['no_hp']} sudah terdaftar. Perubahan dibatalkan.")
        return

    print("\n--- Perbandingan Data Lama vs Baru ---")
    print(f"{'Kolom':<10}| {'Lama':<20}| {'Baru':<20}")
    print("-" * 55)
    for kolom in KOLOM_DATA:
        tanda = "  <- diubah" if baru[kolom] != pasien_ditemukan[kolom] else ""
        print(f"{kolom:<10}| {str(pasien_ditemukan[kolom]):<20}| {str(baru[kolom]):<20}{tanda}")

    if konfirmasi("\nApakah Anda yakin ingin mengubah data ini?"):
        pasien_ditemukan.update(baru)
        print("\nData pasien berhasil diperbarui:")
        tampilkan_pasien(pasien_ditemukan)
    else:
        print("\nPerubahan dibatalkan.")


def update_pasien():
    """Sub menu Ubah: ubah pasien atau kembali."""
    while True:
        pilihan = tampil_menu("=== MENU UBAH DATA ===", ["Ubah Data Pasien", "Kembali ke Menu Utama"])
        if pilihan == 1:
            ubah_pasien()
        else:
            return


# /===== DELETE =====/
def hapus_pasien():
    """Proses satu kali penghapusan pasien (dipindahkan ke recycle bin)."""
    pasien_ditemukan = filter_search("=== HAPUS DATA PASIEN ===")
    if not pasien_ditemukan:
        return

    print("\n--- Data Pasien yang Akan Dihapus ---")
    tampilkan_pasien(pasien_ditemukan)

    if konfirmasi("Apakah Anda yakin ingin menghapus pasien ini?"):
        pasien_list.remove(pasien_ditemukan)
        recycle_bin.append(pasien_ditemukan)
        print("\nPasien berikut berhasil dihapus (tersimpan di Recycle Bin):")
        tampilkan_pasien(pasien_ditemukan)
    else:
        print("\nPenghapusan dibatalkan.")


def lihat_recycle_bin():
    """Tampilkan pasien yang ada di recycle bin."""
    print("\n=== RECYCLE BIN ===")
    if not recycle_bin:
        print("Recycle bin kosong.")
        return False
    cetak_tabel(recycle_bin)
    return True


def pulihkan_pasien():
    """Kembalikan satu pasien dari recycle bin ke daftar pasien."""
    if not lihat_recycle_bin():
        return
    while True:
        id_input = input("\nMasukkan ID pasien yang akan dipulihkan (ketik '0' untuk batal): ").strip()
        if not id_input.isdigit():
            print("Input tidak valid! Harap masukkan angka ID.")
            continue
        if int(id_input) == 0:
            print("Pemulihan dibatalkan.")
            return
        for p in recycle_bin:
            if p["id_pasien"] == int(id_input):
                if konfirmasi(f"Pulihkan pasien '{p['nama']}'?"):
                    recycle_bin.remove(p)
                    pasien_list.append(p)
                    pasien_list.sort(key=lambda x: x["id_pasien"])
                    print("\nPasien berhasil dipulihkan:")
                    tampilkan_pasien(p)
                else:
                    print("Pemulihan dibatalkan.")
                return
        print("ID tidak ditemukan di recycle bin.")


def delete():
    """Sub menu Hapus: hapus pasien, lihat/pulihkan recycle bin, atau kembali."""
    while True:
        pilihan = tampil_menu(
            "=== MENU HAPUS DATA ===",
            ["Hapus Data Pasien", "Lihat Recycle Bin", "Pulihkan Pasien dari Recycle Bin", "Kembali ke Menu Utama"],
        )
        if pilihan == 1:
            hapus_pasien()
        elif pilihan == 2:
            lihat_recycle_bin()
        elif pilihan == 3:
            pulihkan_pasien()
        else:
            return


# /===== Main Program =====/
def main():
    """Menu utama program; berulang sampai user memilih Keluar."""
    print("===================================")
    print("PROGRAM PENDAFTARAN PASIEN")
    print("===================================")
    while True:
        pilihan = tampil_menu(
            "MENU UTAMA",
            ["Report (Lihat / Cari / Urutkan Pasien)", "Tambah Data Pasien", "Ubah Data Pasien", "Hapus Data Pasien", "Keluar"],
        )
        if pilihan == 1:
            menu_report()
        elif pilihan == 2:
            input_pasien()
        elif pilihan == 3:
            update_pasien()
        elif pilihan == 4:
            delete()
        else:
            print("\nTerima kasih telah menggunakan program.")
            print("Program selesai.")
            break


if __name__ == "__main__":
    main()
