import cv2
import numpy as np
import csv
from pathlib import Path

# ==========================================
# 1. PENGATURAN FOLDER
# ==========================================

BASE_DIR = Path(r"D:\KopiLens")

INPUT_DIR = BASE_DIR / "experiments" / "hasil_uji_segmentasi_v8"

OUTPUT_DIR = BASE_DIR / "experiments" / "hasil_ekstraksi_rgb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]

hasil_csv = OUTPUT_DIR / "hasil_ekstraksi_rgb_semua_kategori.csv"

data_hasil = []

# ==========================================
# 2. PROSES SETIAP KATEGORI
# ==========================================

for kategori in KATEGORI:

    folder_kategori = INPUT_DIR / kategori

    gambar_files = sorted(folder_kategori.glob("*_hasil.png"))

    print(f"\nMemproses kategori: {kategori}")

    for gambar_path in gambar_files:

        nama_dasar = gambar_path.name.replace("_hasil.png", "")

        mask_path = folder_kategori / f"{nama_dasar}_mask_final.png"

        if not mask_path.exists():
            print(f"Mask tidak ditemukan: {nama_dasar}")
            continue

        # Membaca gambar dan mask
        gambar = cv2.imread(str(gambar_path))
        mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)

        if gambar is None or mask is None:
            print(f"Gagal membaca: {nama_dasar}")
            continue

        if gambar.shape[:2] != mask.shape[:2]:
            print(f"Ukuran gambar dan mask berbeda: {nama_dasar}")
            continue

        # Mengambil area objek dari mask
        area_objek = mask > 0

        # Konversi BGR menjadi RGB
        rgb = cv2.cvtColor(gambar, cv2.COLOR_BGR2RGB)

        # Mengambil piksel objek saja
        piksel_rgb = rgb[area_objek]

        if len(piksel_rgb) == 0:
            print(f"Objek kosong: {nama_dasar}")
            continue

        # Menghitung rata-rata setiap kanal
        rata_r = np.mean(piksel_rgb[:, 0])
        rata_g = np.mean(piksel_rgb[:, 1])
        rata_b = np.mean(piksel_rgb[:, 2])

        data_hasil.append([
            kategori,
            nama_dasar,
            len(piksel_rgb),
            round(rata_r, 2),
            round(rata_g, 2),
            round(rata_b, 2)
        ])

        print(f"Berhasil: {nama_dasar}")

# ==========================================
# 3. MENYIMPAN HASIL KE CSV
# ==========================================

with open(hasil_csv, "w", newline="", encoding="utf-8-sig") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Kategori",
        "Nama Gambar",
        "Jumlah Piksel Objek",
        "Rata-rata R",
        "Rata-rata G",
        "Rata-rata B"
    ])

    writer.writerows(data_hasil)

# ==========================================
# 4. RINGKASAN
# ==========================================

print("\n================================")
print("EKSTRAKSI RGB SELESAI")
print("================================")

print(f"Total gambar berhasil diproses: {len(data_hasil)}")

for kategori in KATEGORI:
    jumlah = sum(1 for row in data_hasil if row[0] == kategori)
    print(f"{kategori}: {jumlah} gambar")

print(f"\nHasil CSV: {hasil_csv}")
