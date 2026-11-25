from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(r"D:\KopiLens")
CSV_PATH = BASE_DIR / "reports" / "laporan_duplikat_visual.csv"
DATASET_DIR = BASE_DIR / "dataset" / "archive"
OUTPUT_DIR = BASE_DIR / "experiments" / "pemeriksaan_lintas_train_test_manual"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV_PATH)

# Ambil hanya pasangan train-test
mask = (
    (df["Gambar 1"].str.contains(r"\\train\\", case=False) &
     df["Gambar 2"].str.contains(r"\\test\\", case=False))
    |
    (df["Gambar 1"].str.contains(r"\\test\\", case=False) &
     df["Gambar 2"].str.contains(r"\\train\\", case=False))
)

pairs = df[mask].reset_index(drop=True)

def resolve_path(old_path):
    old_path = Path(old_path)
    parts = old_path.parts

    try:
        idx = next(i for i, p in enumerate(parts) if p.lower() == "archive")
        relative = Path(*parts[idx + 1:])
        return DATASET_DIR / relative
    except StopIteration:
        return old_path

def load_image(path):
    path = resolve_path(path)

    try:
        img = Image.open(path).convert("RGB")
        img.thumbnail((220, 180))
        return img
    except Exception as e:
        print("Gagal membuka:", path, e)
        return None

try:
    font = ImageFont.truetype("arial.ttf", 13)
except OSError:
    font = ImageFont.load_default()

PER_PAGE = 4
WIDTH = 500
HEIGHT = 250

total_pages = (len(pairs) + PER_PAGE - 1) // PER_PAGE

for page in range(total_pages):
    batch = pairs.iloc[
        page * PER_PAGE:(page + 1) * PER_PAGE
    ]

    canvas = Image.new(
        "RGB",
        (WIDTH, HEIGHT * len(batch)),
        "white"
    )
    draw = ImageDraw.Draw(canvas)

    for i, (_, row) in enumerate(batch.iterrows()):
        y = i * HEIGHT

        p1 = resolve_path(row["Gambar 1"])
        p2 = resolve_path(row["Gambar 2"])

        img1 = load_image(row["Gambar 1"])
        img2 = load_image(row["Gambar 2"])

        draw.text(
            (10, y + 5),
            f"Pasangan {page * PER_PAGE + i + 1} | "
            f"pHash: {row['Jarak pHash']}",
            fill="black",
            font=font
        )

        if img1:
            canvas.paste(img1, (10, y + 30))
        else:
            draw.text((10, y + 50), "Gagal membuka gambar 1", fill="red")

        if img2:
            canvas.paste(img2, (260, y + 30))
        else:
            draw.text((260, y + 50), "Gagal membuka gambar 2", fill="red")

        draw.text((10, y + 215), p1.name, fill="black", font=font)
        draw.text((260, y + 215), p2.name, fill="black", font=font)

    canvas.save(
        OUTPUT_DIR / f"halaman_{page + 1}.jpg",
        quality=90
    )

print("Jumlah pasangan lintas train-test:", len(pairs))
print("Jumlah halaman:", total_pages)
print("Hasil tersimpan di:", OUTPUT_DIR)
