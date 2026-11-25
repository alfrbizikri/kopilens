import cv2
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(r"D:\KopiLens")

# Ambil satu gambar dari masing-masing kategori
kategori = ["Green", "Light", "Medium", "Dark"]

fig, axes = plt.subplots(2, 4, figsize=(14, 7))

for i, kelas in enumerate(kategori):

    # Cari gambar asli
    folder_asli = BASE_DIR / "archive" / "train" / kelas
    gambar_asli = sorted(folder_asli.glob("*.png"))[0]

    # Cari gambar preprocessing
    folder_hasil = BASE_DIR / "hasil_preprocessing" / "train" / kelas
    gambar_hasil = folder_hasil / gambar_asli.name

    asli = cv2.imread(str(gambar_asli))
    hasil = cv2.imread(str(gambar_hasil))

    asli = cv2.cvtColor(asli, cv2.COLOR_BGR2RGB)
    hasil = cv2.cvtColor(hasil, cv2.COLOR_BGR2RGB)

    axes[0, i].imshow(asli)
    axes[0, i].set_title(f"{kelas} - Asli")
    axes[0, i].axis("off")

    axes[1, i].imshow(hasil)
    axes[1, i].set_title(f"{kelas} - Preprocessing")
    axes[1, i].axis("off")

plt.tight_layout()

output = BASE_DIR / "perbandingan_preprocessing.png"
plt.savefig(output, dpi=150)

plt.show()

print("Hasil disimpan:", output)
