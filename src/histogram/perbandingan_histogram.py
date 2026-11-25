import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

# Menambahkan folder utama KopiLens ke jalur pencarian Python
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

import cv2
import numpy as np
import matplotlib.pyplot as plt
import csv

from src.segmentation.segmentasi_v8 import segmentasi_v8



# ==================================================
# KONFIGURASI FOLDER
# ==================================================


DATASET_DIR = BASE_DIR / "dataset" / "archive" / "train"

OUTPUT_DIR = (
    BASE_DIR / "experiments" / "hasil_perbandingan_histogram"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]


# ==================================================
# FUNGSI MENGHITUNG HISTOGRAM
# ==================================================

def hitung_histogram(image_bgr, mask):

    image_rgb = cv2.cvtColor(
        image_bgr, cv2.COLOR_BGR2RGB
    )

    image_hsv = cv2.cvtColor(
        image_bgr, cv2.COLOR_BGR2HSV
    )

    mask_objek = mask > 0

    if not np.any(mask_objek):
        raise ValueError("Objek tidak ditemukan.")

    piksel_rgb = image_rgb[mask_objek]
    piksel_hsv = image_hsv[mask_objek]

    hasil = {}

    # Histogram RGB
    for i, kanal in enumerate(["R", "G", "B"]):
        hasil[kanal] = np.histogram(
            piksel_rgb[:, i],
            bins=256,
            range=(0, 256)
        )[0]

    # Histogram HSV
    for i, kanal in enumerate(["H", "S", "V"]):
        jumlah_bin = 180 if kanal == "H" else 256

        hasil[kanal] = np.histogram(
            piksel_hsv[:, i],
            bins=jumlah_bin,
            range=(0, jumlah_bin)
        )[0]

    return hasil


# ==================================================
# PROSES SELURUH DATASET TRAIN
# ==================================================

data_kategori = {}

for kategori in KATEGORI:

    folder = DATASET_DIR / kategori

    if not folder.exists():
        raise FileNotFoundError(
            f"Folder tidak ditemukan: {folder}"
        )

    daftar_gambar = []

    for ekstensi in ["*.png", "*.jpg", "*.jpeg", "*.bmp"]:
        daftar_gambar.extend(folder.glob(ekstensi))

    if not daftar_gambar:
        raise ValueError(
            f"Tidak ada gambar pada folder {kategori}"
        )

    print(f"\nMemproses kategori: {kategori}")
    print(f"Jumlah gambar: {len(daftar_gambar)}")

    histogram_kategori = {
        "R": [],
        "G": [],
        "B": [],
        "H": [],
        "S": [],
        "V": []
    }

    berhasil = 0
    gagal = 0

    for nomor, path_gambar in enumerate(daftar_gambar, 1):

        image = cv2.imread(str(path_gambar))

        if image is None:
            gagal += 1
            continue

        try:
            # Segmentasi menggunakan metode V8
            hasil_segmentasi = segmentasi_v8(image)

            mask = hasil_segmentasi["mask_final"]

            # Hitung histogram objek
            histogram = hitung_histogram(
                image,
                mask
            )

            for kanal in histogram:
                histogram_kategori[kanal].append(
                    histogram[kanal]
                )

            berhasil += 1

        except Exception as error:
            gagal += 1
            print(
                f"Gagal: {path_gambar.name} | {error}"
            )

        if nomor % 25 == 0:
            print(
                f"Progres {kategori}: "
                f"{nomor}/{len(daftar_gambar)}"
            )

    if berhasil == 0:
        raise RuntimeError(
            f"Tidak ada gambar berhasil diproses di {kategori}"
        )

    # Rata-rata frekuensi histogram per gambar
    rata_histogram = {}

    for kanal, daftar_histogram in histogram_kategori.items():

        rata_histogram[kanal] = np.mean(
            np.array(daftar_histogram),
            axis=0
        )

    data_kategori[kategori] = rata_histogram

    print(
        f"Selesai {kategori}: "
        f"berhasil={berhasil}, gagal={gagal}"
    )


# ==================================================
# VISUALISASI HISTOGRAM RGB
# ==================================================

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

warna = {
    "Green": "#39804A",
    "Light": "#D6A85F",
    "Medium": "#9A663A",
    "Dark": "#493027"
}

kanal_rgb = ["R", "G", "B"]

for i, kanal in enumerate(kanal_rgb):

    for kategori in KATEGORI:

        axes[i].plot(
            data_kategori[kategori][kanal],
            color=warna[kategori],
            label=kategori,
            linewidth=1.5
        )

    axes[i].set_title(
        f"Perbandingan Histogram {kanal}"
    )

    axes[i].set_xlabel("Intensitas Warna (0-255)")
    axes[i].set_ylabel("Rata-rata Frekuensi Piksel")
    axes[i].set_xlim(0, 255)
    axes[i].grid(alpha=0.25)
    axes[i].legend()

fig.suptitle(
    "Perbandingan Histogram RGB Biji Kopi",
    fontsize=15,
    fontweight="bold"
)

fig.tight_layout(rect=[0, 0, 1, 0.97])

fig.savefig(
    OUTPUT_DIR / "perbandingan_histogram_rgb.png",
    dpi=200
)

plt.close(fig)


# ==================================================
# VISUALISASI HISTOGRAM HSV
# ==================================================

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

kanal_hsv = ["H", "S", "V"]

for i, kanal in enumerate(kanal_hsv):

    batas = 179 if kanal == "H" else 255

    for kategori in KATEGORI:

        axes[i].plot(
            data_kategori[kategori][kanal],
            color=warna[kategori],
            label=kategori,
            linewidth=1.5
        )

    axes[i].set_title(
        f"Perbandingan Histogram {kanal}"
    )

    axes[i].set_xlabel(
        f"Intensitas {kanal} (0-{batas})"
    )

    axes[i].set_ylabel("Rata-rata Frekuensi Piksel")
    axes[i].set_xlim(0, batas)
    axes[i].grid(alpha=0.25)
    axes[i].legend()

fig.suptitle(
    "Perbandingan Histogram HSV Biji Kopi",
    fontsize=15,
    fontweight="bold"
)

fig.tight_layout(rect=[0, 0, 1, 0.97])

fig.savefig(
    OUTPUT_DIR / "perbandingan_histogram_hsv.png",
    dpi=200
)

plt.close(fig)


# ==================================================
# SIMPAN DATA HISTOGRAM KE CSV
# ==================================================

for kanal in ["R", "G", "B", "H", "S", "V"]:

    nama_file = (
        OUTPUT_DIR / f"data_histogram_{kanal}.csv"
    )

    with open(
        nama_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(
            ["Intensitas"] + KATEGORI
        )

        for nilai in range(
            len(data_kategori["Green"][kanal])
        ):

            baris = [nilai]

            for kategori in KATEGORI:
                frekuensi = data_kategori[kategori][kanal][nilai]
                baris.append(round(float(frekuensi), 2))

            writer.writerow(baris)


print("\n===================================")
print("PERBANDINGAN HISTOGRAM SELESAI")
print("===================================")
print(f"Hasil tersimpan di: {OUTPUT_DIR}")
