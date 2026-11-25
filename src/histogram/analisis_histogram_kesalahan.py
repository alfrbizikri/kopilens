import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================================
# KONFIGURASI
# ==========================================================
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

TEST_DIR = BASE_DIR / "dataset" / "archive" / "test"
PREDICTION_FILE = BASE_DIR / "experiments" / "hasil_evaluasi" / "hasil_prediksi_test.csv"
REFERENCE_DIR = BASE_DIR / "experiments" / "hasil_normalisasi_histogram"
OUTPUT_DIR = BASE_DIR / "experiments" / "analisis_histogram_21_kesalahan"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHANNELS = ["R", "G", "B", "H", "S", "V"]
CATEGORIES = ["Green", "Light", "Medium", "Dark"]


# ==========================================================
# MODUL KOPILENS
# ==========================================================
from src.segmentation.segmentasi_v8 import segmentasi_v8


def histogram_gambar(image_bgr, mask):
    """Menghitung histogram RGB dan HSV hanya dari piksel objek."""
    mask_bool = mask > 0
    if not np.any(mask_bool):
        raise ValueError("Mask segmentasi kosong.")

    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)

    pixels_rgb = rgb[mask_bool]
    pixels_hsv = hsv[mask_bool]

    hasil = {
        "R": np.histogram(pixels_rgb[:, 0], bins=256, range=(0, 256))[0],
        "G": np.histogram(pixels_rgb[:, 1], bins=256, range=(0, 256))[0],
        "B": np.histogram(pixels_rgb[:, 2], bins=256, range=(0, 256))[0],
        "H": np.histogram(pixels_hsv[:, 0], bins=180, range=(0, 180))[0],
        "S": np.histogram(pixels_hsv[:, 1], bins=256, range=(0, 256))[0],
        "V": np.histogram(pixels_hsv[:, 2], bins=256, range=(0, 256))[0],
    }

    for channel in hasil:
        total = hasil[channel].sum()
        if total:
            hasil[channel] = hasil[channel] / total * 100.0

    return hasil


def baca_referensi():
    """Membaca histogram referensi hasil normalisasi untuk empat kategori."""
    referensi = {}
    for channel in CHANNELS:
        path = REFERENCE_DIR / f"normalisasi_histogram_{channel}.csv"
        if not path.exists():
            raise FileNotFoundError(f"File referensi tidak ditemukan: {path}")

        df = pd.read_csv(path)
        if not set(CATEGORIES).issubset(df.columns):
            raise ValueError(
                f"Kolom kategori tidak lengkap pada {path.name}. "
                f"Kolom ditemukan: {list(df.columns)}"
            )

        referensi[channel] = {
            kategori: df[kategori].to_numpy(dtype=float)
            for kategori in CATEGORIES
        }

    return referensi


def cari_gambar(kategori, nama_file):
    """Mencari gambar berdasarkan kategori aktual dan nama file."""
    path = TEST_DIR / kategori / nama_file
    if path.exists():
        return path

    # Pencarian alternatif jika nama file tersimpan di subfolder.
    matches = list((TEST_DIR / kategori).rglob(nama_file))
    return matches[0] if matches else None


def buat_grafik(nama_file, aktual, prediksi, hist, referensi, skor):
    """Membuat satu gambar berisi enam perbandingan histogram."""
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.suptitle(
        f"{nama_file}\nAktual: {aktual} | Prediksi: {prediksi}",
        fontsize=15,
        fontweight="bold"
    )

    warna = {"R": "red", "G": "green", "B": "blue",
             "H": "darkorange", "S": "purple", "V": "gray"}

    for ax, channel in zip(axes.flat, CHANNELS):
        panjang = len(hist[channel])
        x = np.arange(panjang)

        ax.plot(
            x, hist[channel],
            color=warna[channel],
            linewidth=1.8,
            label="Histogram gambar"
        )
        ax.plot(
            x, referensi[channel][aktual],
            linestyle="--",
            linewidth=1.5,
            label=f"Referensi {aktual}"
        )
        ax.plot(
            x, referensi[channel][prediksi],
            linestyle=":",
            linewidth=1.8,
            label=f"Referensi {prediksi}"
        )

        ax.set_title(f"Kanal {channel}")
        ax.set_xlabel("Intensitas")
        ax.set_ylabel("Persentase piksel (%)")
        ax.set_xlim(0, panjang - 1)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    safe_name = Path(nama_file).stem.replace(" ", "_")
    output_path = OUTPUT_DIR / f"histogram_{safe_name}.png"
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return output_path


def main():
    if not PREDICTION_FILE.exists():
        raise FileNotFoundError(
            f"File hasil prediksi tidak ditemukan: {PREDICTION_FILE}"
        )
    if not TEST_DIR.exists():
        raise FileNotFoundError(f"Folder test tidak ditemukan: {TEST_DIR}")

    prediksi_df = pd.read_csv(PREDICTION_FILE)
    required = {"Nama File", "Kategori Aktual", "Kategori Prediksi"}
    if not required.issubset(prediksi_df.columns):
        raise ValueError(
            "Kolom wajib tidak ditemukan pada hasil_prediksi_test.csv."
        )

    salah_df = prediksi_df[
        prediksi_df["Kategori Aktual"] != prediksi_df["Kategori Prediksi"]
    ].copy()

    if salah_df.empty:
        print("Tidak ada gambar salah prediksi.")
        return

    referensi = baca_referensi()
    ringkasan = []
    gagal = []

    print(f"Ditemukan {len(salah_df)} gambar salah prediksi.")
    print("Membuat perbandingan histogram untuk setiap gambar...\n")

    for nomor, (_, row) in enumerate(salah_df.iterrows(), start=1):
        nama_file = str(row["Nama File"])
        aktual = str(row["Kategori Aktual"])
        prediksi = str(row["Kategori Prediksi"])

        path_gambar = cari_gambar(aktual, nama_file)
        if path_gambar is None:
            gagal.append({
                "Nama File": nama_file,
                "Kesalahan": "File gambar tidak ditemukan"
            })
            print(f"[GAGAL] Gambar tidak ditemukan: {nama_file}")
            continue

        try:
            image_bgr = cv2.imread(str(path_gambar))
            if image_bgr is None:
                raise ValueError("Gambar tidak dapat dibaca.")

            hasil_segmentasi = segmentasi_v8(image_bgr)
            hist = histogram_gambar(
                image_bgr,
                hasil_segmentasi["mask_final"]
            )

            output = buat_grafik(
                nama_file, aktual, prediksi, hist, referensi, None
            )

            ringkasan.append({
                "Nama File": nama_file,
                "Kategori Aktual": aktual,
                "Kategori Prediksi": prediksi,
                "Grafik": output.name
            })

            print(f"[{nomor}/{len(salah_df)}] Selesai: {nama_file}")

        except Exception as error:
            gagal.append({
                "Nama File": nama_file,
                "Kesalahan": str(error)
            })
            print(f"[GAGAL] {nama_file}: {error}")

    if ringkasan:
        pd.DataFrame(ringkasan).to_csv(
            OUTPUT_DIR / "indeks_grafik_histogram.csv",
            index=False,
            encoding="utf-8-sig"
        )

    if gagal:
        pd.DataFrame(gagal).to_csv(
            OUTPUT_DIR / "gambar_gagal_dianalisis.csv",
            index=False,
            encoding="utf-8-sig"
        )

    print("\n" + "=" * 55)
    print("ANALISIS HISTOGRAM KESALAHAN SELESAI")
    print(f"Grafik berhasil dibuat: {len(ringkasan)}")
    print(f"Gambar gagal dianalisis: {len(gagal)}")
    print(f"Folder hasil: {OUTPUT_DIR}")
    print("Setiap grafik membandingkan histogram gambar dengan")
    print("referensi kategori aktual dan kategori prediksi.")


if __name__ == "__main__":
    main()
