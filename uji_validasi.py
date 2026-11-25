
from pathlib import Path
import sys
import cv2

# ==========================================
# 1. MENENTUKAN LOKASI PROJECT
# ==========================================

SCRIPT_DIR = Path(__file__).resolve().parent

# Mencari folder project yang memiliki dataset_validasi
PROJECT_DIR = SCRIPT_DIR

for folder in [SCRIPT_DIR, *SCRIPT_DIR.parents]:
    if (folder / "dataset_validasi").exists():
        PROJECT_DIR = folder
        break

DATASET_DIR = PROJECT_DIR / "dataset_validasi"

# Memastikan modul src dapat ditemukan
sys.path.insert(0, str(PROJECT_DIR))

from src.segmentation.segmentasi_v8 import segmentasi_v8


# ==========================================
# 2. PENGATURAN FOLDER
# ==========================================

folder_uji = {
    "Coffee": DATASET_DIR / "Coffe",
    "Non-Coffee": DATASET_DIR / "Non-Coffe"
}

ekstensi_gambar = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp"
}


# ==========================================
# 3. MEMERIKSA GAMBAR
# ==========================================

def uji_gambar(folder, jenis):

    print(f"\n========== MENGUJI {jenis} ==========")

    if not folder.exists():
        print("Folder tidak ditemukan:", folder)
        return

    daftar_gambar = [
        file for file in folder.rglob("*")
        if file.is_file()
        and file.suffix.lower() in ekstensi_gambar
    ]

    if not daftar_gambar:
        print("Tidak ada gambar di folder ini.")
        return

    berhasil = 0
    gagal = 0

    for file in daftar_gambar:

        print(f"\nGambar: {file.name}")

        # Membaca gambar
        gambar = cv2.imread(str(file))

        if gambar is None:
            print("Gagal membaca gambar.")
            gagal += 1
            continue

        try:
            # Melakukan segmentasi V8
            hasil_segmentasi = segmentasi_v8(gambar)

            # Mengambil hasil mask
            mask = hasil_segmentasi["mask_final"]

            # Menghitung jumlah piksel objek
            jumlah_objek = cv2.countNonZero(mask)

            total_piksel = mask.shape[0] * mask.shape[1]

            persentase_objek = (
                jumlah_objek / total_piksel
            ) * 100

            print("Segmentasi berhasil.")
            print(f"Piksel objek: {jumlah_objek}")
            print(f"Persentase objek: {persentase_objek:.2f}%")

            berhasil += 1

        except Exception as error:
            print("Segmentasi gagal:", error)
            gagal += 1

    print("\nHasil pengujian", jenis)
    print("Total gambar :", len(daftar_gambar))
    print("Berhasil     :", berhasil)
    print("Gagal        :", gagal)


# ==========================================
# 4. MENJALANKAN PENGUJIAN
# ==========================================

print("LOKASI PROJECT :", PROJECT_DIR)
print("LOKASI DATASET :", DATASET_DIR)
print("DATASET DITEMUKAN :", DATASET_DIR.exists())

uji_gambar(folder_uji["Coffee"], "Coffee")
uji_gambar(folder_uji["Non-Coffee"], "Non-Coffee")

print("\n========== PENGUJIAN SELESAI ==========")
