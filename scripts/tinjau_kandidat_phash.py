from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

# Lokasi file
BASE_DIR = Path(r"D:\KopiLens")
CSV_PATH = BASE_DIR / "reports" / "laporan_duplikat_visual.csv"
OUTPUT_DIR = BASE_DIR / "experiments" / "pemeriksaan_phash_manual"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Baca laporan pHash
df = pd.read_csv(CSV_PATH)

# Ukuran gambar
THUMB_W = 220
THUMB_H = 180
PAIR_HEIGHT = 250
PAIRS_PER_PAGE = 4

try:
    font = ImageFont.truetype("arial.ttf", 13)
except OSError:
    font = ImageFont.load_default()


def load_image(path):
    path = Path(path)

    # Coba lokasi asli dari laporan
    if path.exists():
        target = path
    else:
        # Jika masih memakai alamat lama, arahkan ke dataset/archive
        parts = path.parts
        try:
            archive_index = parts.index("archive")
            relative_path = Path(*parts[archive_index + 1:])
            target = BASE_DIR / "dataset" / "archive" / relative_path
        except ValueError:
            target = path

    try:
        img = Image.open(target).convert("RGB")
        img.thumbnail((THUMB_W, THUMB_H))
        return img
    except Exception as e:
        print(f"Gagal membuka: {target} | {e}")
        return None


total_pages = (len(df) + PAIRS_PER_PAGE - 1) // PAIRS_PER_PAGE

for page in range(total_pages):
    start = page * PAIRS_PER_PAGE
    end = min(start + PAIRS_PER_PAGE, len(df))
    batch = df.iloc[start:end]

    canvas = Image.new(
        "RGB",
        (THUMB_W * 2 + 60, PAIR_HEIGHT * len(batch)),
        "white"
    )
    draw = ImageDraw.Draw(canvas)

    for row_index, (_, row) in enumerate(batch.iterrows()):
        y = row_index * PAIR_HEIGHT

        path1 = Path(row["Gambar 1"])
        path2 = Path(row["Gambar 2"])
        distance = row["Jarak pHash"]

        img1 = load_image(path1)
        img2 = load_image(path2)

        draw.text(
            (10, y + 5),
            f"Pasangan {start + row_index + 1} | Jarak pHash: {distance}",
            fill="black",
            font=font
        )

        if img1:
            canvas.paste(img1, (10, y + 30))
        else:
            draw.text((10, y + 50), "Gambar gagal dibuka", fill="red")

        if img2:
            canvas.paste(img2, (THUMB_W + 40, y + 30))
        else:
            draw.text(
                (THUMB_W + 40, y + 50),
                "Gambar gagal dibuka",
                fill="red"
            )

        draw.text(
            (10, y + 215),
            path1.name,
            fill="black",
            font=font
        )
        draw.text(
            (THUMB_W + 40, y + 215),
            path2.name,
            fill="black",
            font=font
        )

    output_path = OUTPUT_DIR / f"halaman_{page + 1}.jpg"
    canvas.save(output_path, quality=90)

print("Pemeriksaan selesai!")
print("Jumlah pasangan:", len(df))
print("Jumlah halaman:", total_pages)
print("Hasil disimpan di:", OUTPUT_DIR)
