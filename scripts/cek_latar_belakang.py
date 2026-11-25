import cv2
import random
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(r"D:\KopiLens")
DATASET_DIR = BASE_DIR / "hasil_preprocessing"

OUTPUT = BASE_DIR / "pemeriksaan_latar_belakang.png"

kategori = ["Green", "Light", "Medium", "Dark"]
split_data = ["train", "test"]

random.seed(42)

fig, axes = plt.subplots(8, 5, figsize=(15, 20))

for baris, split in enumerate(split_data):

    for i, kelas in enumerate(kategori):

        folder = DATASET_DIR / split / kelas
        daftar = list(folder.glob("*.png"))

        sampel = random.sample(
            daftar,
            min(5, len(daftar))
        )

        for j, path in enumerate(sampel):

            image = cv2.imread(str(path))
            image = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2RGB
            )

            posisi_baris = baris * 4 + i

            axes[posisi_baris, j].imshow(image)
            axes[posisi_baris, j].set_title(
                f"{kelas} | {split}\n{path.name}",
                fontsize=7
            )
            axes[posisi_baris, j].axis("off")

plt.tight_layout()
plt.savefig(OUTPUT, dpi=150)
plt.show()

print("Pemeriksaan selesai!")
print("Hasil:", OUTPUT)
