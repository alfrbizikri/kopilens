import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==================================================
# 1. MENENTUKAN FOLDER
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

FOLDER_HASIL = ROOT / "experiments" / "hasil_uji_segmentasi_v8"
FOLDER_OUTPUT = ROOT / "experiments" / "hasil_histogram_hsv"

FOLDER_OUTPUT.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]

# Rentang channel HSV OpenCV
JUMLAH_BIN = {
    "H": 180,
    "S": 256,
    "V": 256
}

NAMA_CHANNEL = {
    "H": "Hue",
    "S": "Saturation",
    "V": "Value"
}

# ==================================================
# 2. PROSES HISTOGRAM SETIAP KATEGORI
# ==================================================

for kelas in KATEGORI:

    folder_kelas = FOLDER_HASIL / kelas

    if not folder_kelas.exists():
        print(f"Folder tidak ditemukan: {folder_kelas}")
        continue

    # Menampung seluruh piksel objek
    seluruh_piksel = []

    daftar_hasil = sorted(folder_kelas.glob("*_hasil.png"))

    for file_hasil in daftar_hasil:

        nama = file_hasil.name.replace("_hasil.png", "")
        file_mask = folder_kelas / f"{nama}_mask_final.png"

        if not file_mask.exists():
            print(f"Mask tidak ditemukan: {nama}")
            continue

        citra = cv2.imread(str(file_hasil))
        mask = cv2.imread(str(file_mask), cv2.IMREAD_GRAYSCALE)

        if citra is None or mask is None:
            print(f"Gagal membaca: {nama}")
            continue

        # Mengubah citra BGR menjadi HSV
        hsv = cv2.cvtColor(citra, cv2.COLOR_BGR2HSV)

        # Mengambil piksel objek saja
        piksel_objek = hsv[mask > 0]

        if len(piksel_objek) == 0:
            print(f"Tidak ada piksel objek: {nama}")
            continue

        seluruh_piksel.append(piksel_objek)

        print(f"{kelas}: {nama} berhasil diproses")

    if not seluruh_piksel:
        print(f"Tidak ada data untuk kategori {kelas}")
        continue

    # Menggabungkan piksel dari seluruh gambar kategori
    seluruh_piksel = np.concatenate(seluruh_piksel, axis=0)

    H = seluruh_piksel[:, 0]
    S = seluruh_piksel[:, 1]
    V = seluruh_piksel[:, 2]

    # Menghitung frekuensi setiap nilai intensitas
    histogram_H = np.bincount(H, minlength=180)
    histogram_S = np.bincount(S, minlength=256)
    histogram_V = np.bincount(V, minlength=256)

    # ==================================================
    # 3. MENYIMPAN DATA HISTOGRAM KE CSV
    # ==================================================

    df_H = pd.DataFrame({
        "Nilai_H": np.arange(180),
        "Frekuensi": histogram_H
    })

    df_S = pd.DataFrame({
        "Nilai_S": np.arange(256),
        "Frekuensi": histogram_S
    })

    df_V = pd.DataFrame({
        "Nilai_V": np.arange(256),
        "Frekuensi": histogram_V
    })

    df_H.to_csv(
        FOLDER_OUTPUT / f"histogram_H_{kelas}.csv",
        index=False
    )

    df_S.to_csv(
        FOLDER_OUTPUT / f"histogram_S_{kelas}.csv",
        index=False
    )

    df_V.to_csv(
        FOLDER_OUTPUT / f"histogram_V_{kelas}.csv",
        index=False
    )

    # ==================================================
    # 4. MEMBUAT GRAFIK HISTOGRAM HSV
    # ==================================================

    fig, axes = plt.subplots(3, 1, figsize=(12, 10))

    # Histogram H
    axes[0].plot(
        np.arange(180),
        histogram_H,
        color="orange"
    )
    axes[0].set_title(f"Hue Histogram - {kelas}")
    axes[0].set_xlabel("Nilai Hue (0-179)")
    axes[0].set_ylabel("Frekuensi")
    axes[0].set_xlim(0, 179)
    axes[0].grid(alpha=0.3)

    # Histogram S
    axes[1].plot(
        np.arange(256),
        histogram_S,
        color="green"
    )
    axes[1].set_title(f"Saturation Histogram - {kelas}")
    axes[1].set_xlabel("Nilai Saturation (0-255)")
    axes[1].set_ylabel("Frekuensi")
    axes[1].set_xlim(0, 255)
    axes[1].grid(alpha=0.3)

    # Histogram V
    axes[2].plot(
        np.arange(256),
        histogram_V,
        color="blue"
    )
    axes[2].set_title(f"Value Histogram - {kelas}")
    axes[2].set_xlabel("Nilai Value (0-255)")
    axes[2].set_ylabel("Frekuensi")
    axes[2].set_xlim(0, 255)
    axes[2].grid(alpha=0.3)

    plt.tight_layout()

    plt.savefig(
        FOLDER_OUTPUT / f"histogram_HSV_{kelas}.png",
        dpi=300
    )

    plt.close()

    print(f"HISTOGRAM {kelas} SELESAI")
    print(f"Jumlah piksel: {len(seluruh_piksel)}")
    print("-----------------------------------")

print("\nSEMUA HISTOGRAM HSV SELESAI!")
print(f"Lokasi hasil: {FOLDER_OUTPUT}")
