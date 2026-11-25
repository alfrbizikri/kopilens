import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd


# ==================================================
# LOKASI PROYEK DAN DATA REFERENSI
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

REFERENCE_DIR = (
    BASE_DIR / "experiments" / "hasil_normalisasi_histogram"
)

KATEGORI = ["Green", "Light", "Medium", "Dark"]
KANAL_HSV = ["H", "S", "V"]


# ==================================================
# MEMBUAT HISTOGRAM HSV GAMBAR INPUT
# ==================================================

def hitung_histogram_input(image_bgr, mask_final):
    """
    Menghitung histogram HSV dari piksel objek pada mask final,
    lalu menormalisasikannya menjadi persentase.
    """

    if image_bgr is None:
        raise ValueError("Gambar input tidak tersedia.")

    if mask_final is None:
        raise ValueError("Mask segmentasi tidak tersedia.")

    if image_bgr.shape[:2] != mask_final.shape[:2]:
        raise ValueError("Ukuran gambar dan mask tidak sama.")

    mask = mask_final > 0

    if not np.any(mask):
        raise ValueError("Tidak ada piksel objek pada mask final.")

    image_hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)

    pixels = {
        "H": image_hsv[:, :, 0][mask],
        "S": image_hsv[:, :, 1][mask],
        "V": image_hsv[:, :, 2][mask],
    }

    histograms = {}

    for channel, values in pixels.items():
        bins = 180 if channel == "H" else 256

        histogram = np.histogram(
            values,
            bins=bins,
            range=(0, bins)
        )[0].astype(np.float64)

        total = histogram.sum()

        if total == 0:
            raise ValueError(
                f"Histogram kanal {channel} kosong."
            )

        histograms[channel] = (histogram / total) * 100.0

    return histograms


# ==================================================
# MEMBACA HISTOGRAM REFERENSI HSV
# ==================================================

def baca_histogram_referensi(channel):
    file_csv = (
        REFERENCE_DIR / f"normalisasi_histogram_{channel}.csv"
    )

    if not file_csv.exists():
        raise FileNotFoundError(
            f"Data referensi tidak ditemukan: {file_csv}"
        )

    data = pd.read_csv(file_csv)

    kolom_wajib = ["Intensitas"] + KATEGORI
    kolom_hilang = [
        kolom for kolom in kolom_wajib
        if kolom not in data.columns
    ]

    if kolom_hilang:
        raise ValueError(
            f"Kolom {kolom_hilang} tidak ditemukan "
            f"pada {file_csv.name}"
        )

    return data


# ==================================================
# HISTOGRAM INTERSECTION
# ==================================================

def hitung_intersection(histogram_input, histogram_referensi):
    """
    Menghitung Histogram Intersection pada dua distribusi
    histogram berbentuk persentase.
    """

    if len(histogram_input) != len(histogram_referensi):
        raise ValueError("Jumlah bin histogram tidak sama.")

    skor = np.minimum(
        histogram_input,
        histogram_referensi
    ).sum()

    return float(np.clip(skor, 0, 100))


# ==================================================
# MEMBANDINGKAN INPUT DENGAN EMPAT KATEGORI MENGGUNAKAN HSV
# ==================================================

def bandingkan_kemiripan(image_bgr, mask_final):
    histogram_input = hitung_histogram_input(
        image_bgr,
        mask_final
    )

    skor_per_kanal = {
        kategori: {}
        for kategori in KATEGORI
    }

    for channel in KANAL_HSV:
        data_referensi = baca_histogram_referensi(channel)

        for kategori in KATEGORI:
            referensi = data_referensi[kategori].to_numpy(
                dtype=np.float64
            )

            skor = hitung_intersection(
                histogram_input[channel],
                referensi
            )

            skor_per_kanal[kategori][channel] = skor

    hasil = {}

    for kategori in KATEGORI:
        skor_hsv = np.mean([
            skor_per_kanal[kategori][channel]
            for channel in KANAL_HSV
        ])

        hasil[kategori] = {
            "HSV": round(float(skor_hsv), 2)
        }

    kategori_terdekat = max(
        hasil,
        key=lambda kategori: hasil[kategori]["HSV"]
    )

    return {
        "skor_per_kanal": skor_per_kanal,
        "hasil": hasil,
        "kategori_terdekat": kategori_terdekat,
        "skor_tertinggi": hasil[kategori_terdekat]["HSV"],
    }


# ==================================================
# UJI MANDIRI
# ==================================================

if __name__ == "__main__":
    print("Modul perbandingan kemiripan histogram HSV siap digunakan.")
    print(f"Folder referensi: {REFERENCE_DIR}")

    for channel in KANAL_HSV:
        file_csv = (
            REFERENCE_DIR /
            f"normalisasi_histogram_{channel}.csv"
        )

        if not file_csv.exists():
            raise FileNotFoundError(
                f"File histogram referensi belum tersedia: {file_csv}"
            )

    print("Tiga file histogram HSV ditemukan.")
    print("Metode penentuan kategori menggunakan HSV saja.")
