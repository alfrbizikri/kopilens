import cv2
import pandas as pd
from pathlib import Path

# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = Path(r"D:\KopiLens")
DATASET_DIR = BASE_DIR / "archive"

OUTPUT_DIR = BASE_DIR / "hasil_preprocessing"

METADATA_FILE = BASE_DIR / "metadata_dataset.csv"

UKURAN = (224, 224)

# =====================================
# MEMBACA METADATA
# =====================================

df = pd.read_csv(METADATA_FILE)

berhasil = 0
gagal = []

print("=" * 50)
print("PREPROCESSING CITRA KOPILENS")
print("=" * 50)

# =====================================
# PROSES PREPROCESSING
# =====================================

for _, row in df.iterrows():

    relative_path = Path(row["relative_path"])

    input_path = DATASET_DIR / relative_path

    output_path = OUTPUT_DIR / relative_path

    try:
        # Membaca gambar
        image = cv2.imread(str(input_path))

        if image is None:
            raise ValueError("Gambar tidak dapat dibaca")

        # Konversi BGR ke RGB
        image_rgb = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB
        )

        # Resize gambar
        image_resize = cv2.resize(
            image_rgb,
            UKURAN,
            interpolation=cv2.INTER_AREA
        )

        # Konversi RGB ke BGR untuk penyimpanan OpenCV
        image_simpan = cv2.cvtColor(
            image_resize,
            cv2.COLOR_RGB2BGR
        )

        # Membuat folder tujuan
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Menyimpan hasil
        cv2.imwrite(
            str(output_path),
            image_simpan
        )

        berhasil += 1

    except Exception as e:
        gagal.append({
            "file": str(relative_path),
            "error": str(e)
        })

    if berhasil % 100 == 0 and berhasil > 0:
        print(f"Berhasil diproses: {berhasil}")

# =====================================
# LAPORAN HASIL
# =====================================

print("\n" + "=" * 50)
print("HASIL PREPROCESSING")
print("=" * 50)

print("Total metadata :", len(df))
print("Berhasil       :", berhasil)
print("Gagal          :", len(gagal))

if gagal:
    pd.DataFrame(gagal).to_csv(
        BASE_DIR / "laporan_preprocessing_gagal.csv",
        index=False
    )

print("\nProses preprocessing selesai!")
