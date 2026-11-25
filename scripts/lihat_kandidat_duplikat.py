
from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw
import math

CSV_PATH = Path(r"D:\KopiLens\laporan_duplikat_visual.csv")
OUTPUT_DIR = Path(r"D:\KopiLens\pemeriksaan_phash")

OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(CSV_PATH)

LEBAR = 220
TINGGI = 260
PER_HALAMAN = 20

for halaman, awal in enumerate(range(0, len(df), PER_HALAMAN), start=1):
    bagian = df.iloc[awal:awal + PER_HALAMAN]

    kolom = 2
    baris = math.ceil(len(bagian) / kolom)

    sheet = Image.new(
        "RGB",
        (kolom * LEBAR, baris * TINGGI),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for posisi, (_, row) in enumerate(bagian.iterrows()):
        img1_path = Path(row["Gambar 1"])
        img2_path = Path(row["Gambar 2"])
        jarak = row["Jarak pHash"]

        try:
            img1 = Image.open(img1_path).convert("RGB")
            img2 = Image.open(img2_path).convert("RGB")

            img1.thumbnail((190, 145))
            img2.thumbnail((190, 145))

            x = (posisi % kolom) * LEBAR
            y = (posisi // kolom) * TINGGI

            sheet.paste(img1, (x + 10, y + 25))
            sheet.paste(img2, (x + 10, y + 170))

            draw.text(
                (x + 10, y + 5),
                f"Pasangan {awal + posisi + 1} | Jarak {jarak}",
                fill="black"
            )

            draw.text((x + 10, y + 150), "Gambar 1", fill="black")
            draw.text((x + 10, y + 295 - 115), "Gambar 2", fill="black")

        except Exception as e:
            print("Gagal membaca:", img1_path, img2_path, e)

    output = OUTPUT_DIR / f"halaman_{halaman}.jpg"
    sheet.save(output, quality=90)

    print("Tersimpan:", output)

print("\nSelesai membuat contact sheet.")
