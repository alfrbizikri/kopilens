
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
import pandas as pd
import math

# Lokasi file
CSV_PATH = Path(r"D:\KopiLens\laporan_duplikat_visual.csv")
OUTPUT_DIR = Path(r"D:\KopiLens\pemeriksaan_lintas_train_test")

OUTPUT_DIR.mkdir(exist_ok=True)

# Membaca laporan pHash
df = pd.read_csv(CSV_PATH)

def ambil_split(path):
    bagian = str(path).replace("\\", "/").split("/")
    for item in bagian:
        if item.lower() in ["train", "test"]:
            return item.lower()
    return "unknown"

def ambil_kelas(path):
    bagian = str(path).replace("\\", "/").split("/")
    if "train" in bagian:
        return bagian[bagian.index("train") + 1]
    if "test" in bagian:
        return bagian[bagian.index("test") + 1]
    return "unknown"

# Memilih pasangan lintas train dan test
df["Split 1"] = df["Gambar 1"].apply(ambil_split)
df["Split 2"] = df["Gambar 2"].apply(ambil_split)

lintas = df[df["Split 1"] != df["Split 2"]].copy()
lintas = lintas.reset_index(drop=True)

print("Total pasangan lintas train-test:", len(lintas))

# Pengaturan contact sheet
LEBAR_KARTU = 760
TINGGI_KARTU = 205
PER_HALAMAN = 10

LEBAR_GAMBAR = 210
TINGGI_GAMBAR = 145

for halaman, awal in enumerate(
    range(0, len(lintas), PER_HALAMAN), start=1
):
    bagian = lintas.iloc[awal:awal + PER_HALAMAN]

    jumlah_baris = math.ceil(len(bagian) / 2)

    sheet = Image.new(
        "RGB",
        (LEBAR_KARTU * 2, TINGGI_KARTU * jumlah_baris),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for posisi, (_, row) in enumerate(bagian.iterrows()):
        path1 = Path(row["Gambar 1"])
        path2 = Path(row["Gambar 2"])

        jarak = row["Jarak pHash"]

        kelas1 = ambil_kelas(path1)
        kelas2 = ambil_kelas(path2)

        nomor = awal + posisi + 1

        kolom = posisi % 2
        baris = posisi // 2

        x = kolom * LEBAR_KARTU
        y = baris * TINGGI_KARTU

        draw.rectangle(
            [x + 5, y + 5, x + LEBAR_KARTU - 5,
             y + TINGGI_KARTU - 5],
            outline="gray",
            width=2
        )

        draw.text(
            (x + 15, y + 12),
            f"Pasangan {nomor} | Jarak pHash: {jarak}",
            fill="black"
        )

        try:
            img1 = Image.open(path1).convert("RGB")
            img2 = Image.open(path2).convert("RGB")

            img1 = ImageOps.fit(
                img1,
                (LEBAR_GAMBAR, TINGGI_GAMBAR)
            )

            img2 = ImageOps.fit(
                img2,
                (LEBAR_GAMBAR, TINGGI_GAMBAR)
            )

            sheet.paste(img1, (x + 15, y + 38))
            sheet.paste(img2, (x + 250, y + 38))

            draw.text(
                (x + 15, y + 188),
                f"TEST - {kelas1}: {path1.name}",
                fill="black"
            )

            draw.text(
                (x + 250, y + 188),
                f"TRAIN - {kelas2}: {path2.name}",
                fill="black"
            )

        except Exception as e:
            draw.text(
                (x + 15, y + 80),
                f"Gagal membaca gambar: {e}",
                fill="red"
            )

    output = OUTPUT_DIR / f"lintas_train_test_{halaman}.jpg"
    sheet.save(output, quality=95)

    print("Tersimpan:", output)

print("\nPemeriksaan contact sheet selesai!")
