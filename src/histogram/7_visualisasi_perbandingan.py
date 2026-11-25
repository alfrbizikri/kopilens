import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import re

# ==================================================
# 1. MENENTUKAN FOLDER
# ==================================================

ROOT = Path(__file__).resolve().parents[2]
FOLDER_EXPERIMENTS = ROOT / "experiments"

FOLDER_OUTPUT = (
    FOLDER_EXPERIMENTS / "hasil_perbandingan_rgb_hsv"
)

FOLDER_OUTPUT.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]


# ==================================================
# 2. MENCARI FILE CSV
# ==================================================

def cari_file(nama_file):

    hasil = list(FOLDER_EXPERIMENTS.rglob(nama_file))

    if not hasil:
        raise FileNotFoundError(
            f"File {nama_file} tidak ditemukan di folder experiments."
        )

    return hasil[0]


FILE_RGB = cari_file(
    "hasil_ekstraksi_rgb_semua_kategori.csv"
)

FILE_HSV = cari_file(
    "hasil_ekstraksi_hsv_semua_kategori.csv"
)


# ==================================================
# 3. MEMBACA DATA CSV
# ==================================================

rgb = pd.read_csv(FILE_RGB)
hsv = pd.read_csv(FILE_HSV)

print("===================================")
print("DATA BERHASIL DIBACA")
print("===================================")

print("\nKolom RGB:")
print(rgb.columns.tolist())

print("\nKolom HSV:")
print(hsv.columns.tolist())


# ==================================================
# 4. MENCARI NAMA KOLOM SECARA OTOMATIS
# ==================================================

def cari_kolom(df, channel):

    # Menormalkan nama kolom
    kolom_normal = {
        col: re.sub(r"[^a-z0-9]", "", str(col).lower())
        for col in df.columns
    }

    # Nama kolom kategori tidak ikut dicari
    for col, nama in kolom_normal.items():

        if nama == channel.lower():
            return col

        # Contoh: rata_r, rata_rata_r, mean_r, r_mean
        if (
            channel.lower() in nama
            and any(kata in nama for kata in [
                "rata", "mean", "avg", "average"
            ])
        ):
            return col

    raise ValueError(
        f"Kolom channel {channel} tidak ditemukan. "
        f"Kolom tersedia: {df.columns.tolist()}"
    )


# ==================================================
# 5. MENENTUKAN KOLOM RGB DAN HSV
# ==================================================

kolom_rgb = {
    "R": cari_kolom(rgb, "R"),
    "G": cari_kolom(rgb, "G"),
    "B": cari_kolom(rgb, "B")
}

kolom_hsv = {
    "H": cari_kolom(hsv, "H"),
    "S": cari_kolom(hsv, "S"),
    "V": cari_kolom(hsv, "V")
}

print("\nKolom RGB yang digunakan:", kolom_rgb)
print("Kolom HSV yang digunakan:", kolom_hsv)


# ==================================================
# 6. MENGHITUNG RATA-RATA SETIAP KATEGORI
# ==================================================

if "Kategori" not in rgb.columns or "Kategori" not in hsv.columns:
    raise ValueError("Kolom 'Kategori' harus tersedia pada kedua CSV.")

rata_rgb = (
    rgb.groupby("Kategori")[
        list(kolom_rgb.values())
    ].mean()
)

rata_hsv = (
    hsv.groupby("Kategori")[
        list(kolom_hsv.values())
    ].mean()
)

# Mengganti nama kolom agar lebih mudah dibaca
rata_rgb.columns = ["R", "G", "B"]
rata_hsv.columns = ["H", "S", "V"]

# Mengurutkan kategori
rata_rgb = rata_rgb.reindex(KATEGORI)
rata_hsv = rata_hsv.reindex(KATEGORI)


# ==================================================
# 7. MENYIMPAN RINGKASAN DATA
# ==================================================

ringkasan = pd.concat(
    [
        rata_rgb.add_prefix("RGB_"),
        rata_hsv.add_prefix("HSV_")
    ],
    axis=1
)

ringkasan.to_csv(
    FOLDER_OUTPUT / "ringkasan_perbandingan.csv"
)


# ==================================================
# 8. MEMBUAT VISUALISASI RGB DAN HSV
# ==================================================

fig, axes = plt.subplots(
    1, 2,
    figsize=(16, 7)
)

# ---------------- RGB ----------------

rata_rgb.plot(
    kind="bar",
    ax=axes[0]
)

axes[0].set_title(
    "Perbandingan Rata-rata RGB",
    fontsize=14
)

axes[0].set_xlabel("Kategori Biji Kopi")
axes[0].set_ylabel("Nilai Rata-rata")

axes[0].set_xticklabels(
    KATEGORI,
    rotation=0
)

axes[0].legend(
    ["Red (R)", "Green (G)", "Blue (B)"]
)

axes[0].grid(
    axis="y",
    alpha=0.3
)


# ---------------- HSV ----------------

rata_hsv.plot(
    kind="bar",
    ax=axes[1]
)

axes[1].set_title(
    "Perbandingan Rata-rata HSV",
    fontsize=14
)

axes[1].set_xlabel("Kategori Biji Kopi")
axes[1].set_ylabel("Nilai Rata-rata")

axes[1].set_xticklabels(
    KATEGORI,
    rotation=0
)

axes[1].legend(
    ["Hue (H)", "Saturation (S)", "Value (V)"]
)

axes[1].grid(
    axis="y",
    alpha=0.3
)


# ==================================================
# 9. MENYIMPAN GRAFIK
# ==================================================

plt.suptitle(
    "Analisis Karakteristik Warna Biji Kopi",
    fontsize=16
)

plt.tight_layout()

file_grafik = (
    FOLDER_OUTPUT / "perbandingan_rgb_hsv.png"
)

plt.savefig(
    file_grafik,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==================================================
# 10. MENAMPILKAN HASIL
# ==================================================

print("\n===================================")
print("VISUALISASI BERHASIL DIBUAT")
print("===================================")

print("\nRATA-RATA RGB:")
print(rata_rgb.round(2))

print("\nRATA-RATA HSV:")
print(rata_hsv.round(2))

print("\nRINGKASAN PERBANDINGAN:")
print(ringkasan.round(2))

print("\nFile grafik:")
print(file_grafik)

print("\nFile CSV:")
print(FOLDER_OUTPUT / "ringkasan_perbandingan.csv")

print("\nPROSES SELESAI!")
