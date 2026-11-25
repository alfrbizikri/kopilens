import pandas as pd
import shutil
from pathlib import Path

# =====================================
# KONFIGURASI
# =====================================

# Lokasi folder dataset
FOLDER_DATASET = Path(r"D:\KopiLens\archive")

# Lokasi laporan CSV
FILE_LAPORAN = Path(r"D:\KopiLens\laporan_duplikat.csv")

# Folder penampungan gambar duplikat
FOLDER_KARANTINA = Path(r"D:\KopiLens\duplikat_backup")

# True = hanya melihat daftar yang akan dipindahkan
# False = benar-benar memindahkan gambar
MODE_PREVIEW = False


# =====================================
# MEMBACA LAPORAN
# =====================================

df = pd.read_csv(FILE_LAPORAN)

# Mengambil hanya gambar berstatus Duplikat
duplikat = df[df["Status"] == "Duplikat"]

print("================================")
print("   PEMBERSIHAN DATASET KOPILENS")
print("================================")
print("Jumlah duplikat ditemukan:", len(duplikat))


# =====================================
# MEMINDAHKAN GAMBAR
# =====================================

berhasil = 0
gagal = 0

for _, baris in duplikat.iterrows():

    sumber = Path(baris["Lokasi File"])

    # Memastikan file berada di dalam folder dataset
    try:
        relatif = sumber.relative_to(FOLDER_DATASET)
    except ValueError:
        print("DILEWATI (di luar dataset):", sumber)
        gagal += 1
        continue

    # Memastikan file benar-benar tersedia
    if not sumber.is_file():
        print("FILE TIDAK DITEMUKAN:", sumber)
        gagal += 1
        continue

    # Tujuan tetap mempertahankan struktur folder
    tujuan = FOLDER_KARANTINA / relatif

    if MODE_PREVIEW:
        print("[PREVIEW]", sumber)
        berhasil += 1
        continue

    try:
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(sumber), str(tujuan))

        print("[DIPINDAHKAN]", sumber)
        berhasil += 1

    except Exception as e:
        print("[GAGAL]", sumber, "-", e)
        gagal += 1


# =====================================
# RINGKASAN
# =====================================

print("\n================================")
print("             HASIL")
print("================================")
print("Berhasil / terdaftar:", berhasil)
print("Gagal:", gagal)

if MODE_PREVIEW:
    print("\nMODE PREVIEW: belum ada gambar yang dipindahkan.")
    print("Jika daftar sudah benar, ubah MODE_PREVIEW = False.")
else:
    print("\nPembersihan selesai.")
    print("Gambar duplikat tersimpan di:", FOLDER_KARANTINA)
