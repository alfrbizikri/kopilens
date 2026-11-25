import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# ==================================================
# KONFIGURASI
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_DIR = (
    BASE_DIR / "experiments" / "hasil_perbandingan_histogram"
)

OUTPUT_DIR = (
    BASE_DIR / "experiments" / "hasil_normalisasi_histogram"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]

WARNA = {
    "Green": "#39804A",
    "Light": "#D6A85F",
    "Medium": "#9A663A",
    "Dark": "#493027"
}


# ==================================================
# FUNGSI NORMALISASI
# ==================================================

def normalisasi_histogram(data):

    hasil = data.copy()

    for kategori in KATEGORI:

        total = hasil[kategori].sum()

        if total == 0:
            raise ValueError(
                f"Total histogram kategori {kategori} adalah nol."
            )

        hasil[kategori] = (
            hasil[kategori] / total
        ) * 100

    return hasil


# ==================================================
# PROSES NORMALISASI SEMUA KANAL
# ==================================================

data_normalisasi = {}

KANAL = ["R", "G", "B", "H", "S", "V"]

for kanal in KANAL:

    file_input = INPUT_DIR / f"data_histogram_{kanal}.csv"

    if not file_input.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {file_input}"
        )

    print(f"Menormalisasi kanal {kanal}...")

    data = pd.read_csv(file_input)

    hasil = normalisasi_histogram(data)

    data_normalisasi[kanal] = hasil

    file_output = (
        OUTPUT_DIR / f"normalisasi_histogram_{kanal}.csv"
    )

    hasil.to_csv(
        file_output,
        index=False,
        float_format="%.6f"
    )


# ==================================================
# VISUALISASI HISTOGRAM RGB
# ==================================================

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

for i, kanal in enumerate(["R", "G", "B"]):

    data = data_normalisasi[kanal]

    for kategori in KATEGORI:

        axes[i].plot(
            data["Intensitas"],
            data[kategori],
            color=WARNA[kategori],
            label=kategori,
            linewidth=1.5
        )

    axes[i].set_title(
        f"Histogram Normalisasi {kanal}"
    )

    axes[i].set_xlabel("Intensitas Warna")
    axes[i].set_ylabel("Persentase Piksel (%)")
    axes[i].grid(alpha=0.25)
    axes[i].legend()

fig.suptitle(
    "Perbandingan Histogram RGB Ternormalisasi",
    fontsize=15,
    fontweight="bold"
)

fig.tight_layout(rect=[0, 0, 1, 0.97])

fig.savefig(
    OUTPUT_DIR / "normalisasi_histogram_rgb.png",
    dpi=200
)

plt.close(fig)


# ==================================================
# VISUALISASI HISTOGRAM HSV
# ==================================================

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

for i, kanal in enumerate(["H", "S", "V"]):

    data = data_normalisasi[kanal]

    for kategori in KATEGORI:

        axes[i].plot(
            data["Intensitas"],
            data[kategori],
            color=WARNA[kategori],
            label=kategori,
            linewidth=1.5
        )

    axes[i].set_title(
        f"Histogram Normalisasi {kanal}"
    )

    axes[i].set_xlabel("Intensitas Warna")
    axes[i].set_ylabel("Persentase Piksel (%)")
    axes[i].grid(alpha=0.25)
    axes[i].legend()

fig.suptitle(
    "Perbandingan Histogram HSV Ternormalisasi",
    fontsize=15,
    fontweight="bold"
)

fig.tight_layout(rect=[0, 0, 1, 0.97])

fig.savefig(
    OUTPUT_DIR / "normalisasi_histogram_hsv.png",
    dpi=200
)

plt.close(fig)


print("\n====================================")
print("NORMALISASI HISTOGRAM SELESAI")
print("====================================")
print(f"Hasil tersimpan di: {OUTPUT_DIR}")
