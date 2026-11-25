from pathlib import Path
import pandas as pd

# Lokasi dataset dan metadata
DATASET_DIR = Path(r"D:\KopiLens\archive")
METADATA_FILE = Path(r"D:\KopiLens\metadata_dataset.csv")

# Baca metadata
df = pd.read_csv(METADATA_FILE)

print("=" * 55)
print("AUDIT METADATA DATASET KOPILENS")
print("=" * 55)

# 1. Informasi dasar
print("\n[1] INFORMASI DASAR")
print("Jumlah baris metadata :", len(df))
print("Jumlah kolom          :", len(df.columns))
print("Nama kolom            :", df.columns.tolist())

# 2. Pemeriksaan data kosong
print("\n[2] DATA KOSONG")
print(df.isnull().sum().to_string())

# 3. Pemeriksaan baris duplikat
print("\n[3] DUPLIKASI METADATA")

if "relative_path" in df.columns:
    duplikat = df[df.duplicated("relative_path", keep=False)]
    print("Baris dengan relative_path duplikat:", len(duplikat))
else:
    print("Kolom relative_path tidak ditemukan.")

# 4. Distribusi kategori
print("\n[4] DISTRIBUSI KATEGORI")

if {"split", "category"}.issubset(df.columns):
    print(pd.crosstab(df["split"], df["category"], margins=True))
else:
    print("Kolom split atau category tidak ditemukan.")

# 5. Pemeriksaan file fisik
print("\n[5] PEMERIKSAAN FILE FISIK")

file_tidak_ditemukan = []

if "relative_path" in df.columns:
    for path in df["relative_path"].dropna():
        lokasi = DATASET_DIR / str(path)

        if not lokasi.exists():
            file_tidak_ditemukan.append(str(path))

    print("File tidak ditemukan:", len(file_tidak_ditemukan))

    for path in file_tidak_ditemukan[:20]:
        print("-", path)

# 6. Pemeriksaan status Agtron
print("\n[6] STATUS AGTRON")

if "agtron_status" in df.columns:
    print(df["agtron_status"].value_counts(dropna=False).to_string())
else:
    print("Kolom agtron_status tidak ditemukan.")

print("\n" + "=" * 55)
print("AUDIT SELESAI")
print("=" * 55)
