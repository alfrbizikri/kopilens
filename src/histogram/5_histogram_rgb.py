import cv2
import numpy as np
import matplotlib.pyplot as plt
import csv
from pathlib import Path

# ==========================================
# 1. PENGATURAN FOLDER
# ==========================================

BASE_DIR = Path(r"D:\KopiLens")

INPUT_DIR = (
    BASE_DIR
    / "experiments"
    / "hasil_uji_segmentasi_v8"
)

OUTPUT_DIR = (
    BASE_DIR
    / "experiments"
    / "hasil_histogram_rgb"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]

# ==========================================
# 2. PROSES HISTOGRAM RGB
# ==========================================

for kategori in KATEGORI:

    folder = INPUT_DIR / kategori

    gambar_files = sorted(folder.glob("*_hasil.png"))

    # Menampung piksel dari seluruh gambar
    semua_r = []
    semua_g = []
    semua_b = []

    print(f"\nMemproses kategori {kategori}")

    for gambar_path in gambar_files:

        nama_dasar = gambar_path.name.replace(
            "_hasil.png", ""
        )

        mask_path = folder / f"{nama_dasar}_mask_final.png"

        if not mask_path.exists():
            print(f"Mask tidak ditemukan: {nama_dasar}")
            continue

        # Membaca gambar dan mask
        gambar = cv2.imread(str(gambar_path))
        mask = cv2.imread(
            str(mask_path),
            cv2.IMREAD_GRAYSCALE
        )

        if gambar is None or mask is None:
            print(f"Gagal membaca: {nama_dasar}")
            continue

        if gambar.shape[:2] != mask.shape[:2]:
            print(f"Ukuran berbeda: {nama_dasar}")
            continue

        # Memilih piksel objek
        area_objek = mask > 0

        # Konversi BGR menjadi RGB
        rgb = cv2.cvtColor(
            gambar,
            cv2.COLOR_BGR2RGB
        )

        piksel = rgb[area_objek]

        if len(piksel) == 0:
            print(f"Mask kosong: {nama_dasar}")
            continue

        # Memisahkan kanal RGB
        semua_r.extend(piksel[:, 0])
        semua_g.extend(piksel[:, 1])
        semua_b.extend(piksel[:, 2])

        print(f"Berhasil: {nama_dasar}")

    if len(semua_r) == 0:
        print(f"Tidak ada piksel untuk kategori {kategori}")
        continue

    # ======================================
    # 3. MENGHITUNG HISTOGRAM
    # ======================================

    hist_r = np.bincount(
        np.asarray(semua_r, dtype=np.uint8),
        minlength=256
    )

    hist_g = np.bincount(
        np.asarray(semua_g, dtype=np.uint8),
        minlength=256
    )

    hist_b = np.bincount(
        np.asarray(semua_b, dtype=np.uint8),
        minlength=256
    )

    intensitas = np.arange(256)

    # ======================================
    # 4. MENYIMPAN DATA HISTOGRAM KE CSV
    # ======================================

    csv_path = OUTPUT_DIR / f"histogram_{kategori}.csv"

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Intensitas",
            "Frekuensi_R",
            "Frekuensi_G",
            "Frekuensi_B"
        ])

        for i in range(256):
            writer.writerow([
                i,
                int(hist_r[i]),
                int(hist_g[i]),
                int(hist_b[i])
            ])

    # ======================================
    # 5. MEMBUAT GRAFIK HISTOGRAM
    # ======================================

    plt.figure(figsize=(12, 6))

    plt.plot(
        intensitas,
        hist_r,
        color="red",
        label="Red"
    )

    plt.plot(
        intensitas,
        hist_g,
        color="green",
        label="Green"
    )

    plt.plot(
        intensitas,
        hist_b,
        color="blue",
        label="Blue"
    )

    plt.title(f"Histogram RGB - {kategori}")
    plt.xlabel("Intensitas Piksel (0-255)")
    plt.ylabel("Frekuensi Piksel")

    plt.xlim(0, 255)
    plt.legend()
    plt.grid(alpha=0.3)

    plt.tight_layout()

    # Menyimpan grafik
    gambar_output = OUTPUT_DIR / f"histogram_{kategori}.png"

    plt.savefig(
        gambar_output,
        dpi=300
    )

    plt.close()

    print(f"Histogram disimpan: {gambar_output}")

# ==========================================
# 6. SELESAI
# ==========================================

print("\n================================")
print("PEMBUATAN HISTOGRAM RGB SELESAI")
print("================================")
