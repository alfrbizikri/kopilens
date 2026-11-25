
from pathlib import Path
import pandas as pd

DATASET_DIR = Path(r"D:\KopiLens\archive")
OUTPUT_FILE = Path(r"D:\KopiLens\metadata_dataset.csv")

kelas = ["Green", "Light", "Medium", "Dark"]
ekstensi = {".jpg", ".jpeg", ".png", ".bmp"}

data = []

for split in ["train", "test"]:
    for kategori in kelas:
        folder = DATASET_DIR / split / kategori

        if not folder.exists():
            print("Folder tidak ditemukan:", folder)
            continue

        for file in sorted(folder.iterdir()):
            if file.is_file() and file.suffix.lower() in ekstensi:

                jenis = (
                    "Kontrol (belum roasting)"
                    if kategori == "Green"
                    else "Biji kopi roasting"
                )

                data.append({
                    "filename": file.name,
                    "relative_path": str(file.relative_to(DATASET_DIR)),
                    "split": split,
                    "category": kategori,
                    "jenis": jenis,
                    "label_source": "Nama folder dataset",
                    "agtron_value": "",
                    "agtron_status": "Belum diukur",
                    "notes": ""
                })

df = pd.DataFrame(data)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("=" * 45)
print("       METADATA DATASET KOPILENS")
print("=" * 45)
print("Total gambar:", len(df))
print("\nDistribusi kategori:")
print(df["category"].value_counts())
print("\nDistribusi split:")
print(df["split"].value_counts())
print("\nFile metadata tersimpan:")
print(OUTPUT_FILE)
