
from pathlib import Path
from PIL import Image, ImageDraw
import random

# Lokasi dataset
DATASET = Path(r"D:\KopiLens\archive")

# Kategori yang diperiksa
KATEGORI = ["Green", "Light", "Medium", "Dark"]

# Jumlah gambar yang ditampilkan per kategori
JUMLAH_SAMPEL = 12

# Ukuran setiap gambar
LEBAR = 180
TINGGI = 180

# Folder hasil
OUTPUT = Path(r"D:\KopiLens\hasil_pemeriksaan")
OUTPUT.mkdir(exist_ok=True)

EKSTENSI = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

for split in ["train", "test"]:

    print(f"\nMemeriksa {split.upper()}...")

    for kelas in KATEGORI:

        folder = DATASET / split / kelas

        if not folder.exists():
            print(f"Folder tidak ditemukan: {folder}")
            continue

        daftar = [
            f for f in folder.rglob("*")
            if f.is_file() and f.suffix.lower() in EKSTENSI
        ]

        if not daftar:
            print(f"Tidak ada gambar: {kelas}")
            continue

        # Mengambil sampel secara acak
        sampel = random.sample(
            daftar,
            min(JUMLAH_SAMPEL, len(daftar))
        )

        kolom = 4
        baris = (len(sampel) + kolom - 1) // kolom

        kanvas = Image.new(
            "RGB",
            (kolom * LEBAR, baris * (TINGGI + 30)),
            "white"
        )

        draw = ImageDraw.Draw(kanvas)

        for i, path in enumerate(sampel):

            with Image.open(path) as img:
                img = img.convert("RGB")
                img.thumbnail((LEBAR - 10, TINGGI - 10))

                x = (i % kolom) * LEBAR
                y = (i // kolom) * (TINGGI + 30)

                posisi_x = x + (LEBAR - img.width) // 2
                posisi_y = y + (TINGGI - img.height) // 2

                kanvas.paste(img, (posisi_x, posisi_y))

                draw.text(
                    (x + 5, y + TINGGI + 3),
                    path.name[:22],
                    fill="black"
                )

        nama_file = f"{split}_{kelas}.jpg"
        lokasi_simpan = OUTPUT / nama_file

        kanvas.save(lokasi_simpan)

        print(f"{kelas}: {lokasi_simpan}")

print("\nPemeriksaan sampel selesai!")
