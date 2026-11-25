
from pathlib import Path
from PIL import Image
import imagehash
import pandas as pd
from itertools import combinations

# =====================================
# KONFIGURASI
# =====================================

FOLDER_DATASET = Path(r"D:\KopiLens\archive")
FILE_OUTPUT = Path(r"D:\KopiLens\laporan_duplikat_visual.csv")

EKSTENSI = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

# Semakin kecil threshold, semakin ketat pencarian.
# Kandidat dengan jarak <= 5 akan dilaporkan.
THRESHOLD = 5


# =====================================
# MEMBACA GAMBAR DAN MENGHITUNG PHASH
# =====================================

daftar_gambar = []

print("Menghitung perceptual hash...")

for path in FOLDER_DATASET.rglob("*"):

    if not path.is_file():
        continue

    if path.suffix.lower() not in EKSTENSI:
        continue

    try:
        with Image.open(path) as img:
            phash = imagehash.phash(img.convert("RGB"))

        daftar_gambar.append({
            "path": str(path),
            "hash": phash
        })

    except Exception as e:
        print("Gagal membaca:", path, e)


print("Total gambar diperiksa:", len(daftar_gambar))


# =====================================
# MEMBANDINGKAN HASH ANTAR GAMBAR
# =====================================

hasil = []

print("\nMencari gambar yang mirip secara visual...")

for gambar1, gambar2 in combinations(daftar_gambar, 2):

    jarak = gambar1["hash"] - gambar2["hash"]

    if jarak <= THRESHOLD:

        hasil.append({
            "Gambar 1": gambar1["path"],
            "Gambar 2": gambar2["path"],
            "Jarak pHash": jarak
        })


# =====================================
# MENYIMPAN HASIL
# =====================================

df = pd.DataFrame(
    hasil,
    columns=["Gambar 1", "Gambar 2", "Jarak pHash"]
)

if not df.empty:
    df = df.sort_values("Jarak pHash")

df.to_csv(FILE_OUTPUT, index=False, encoding="utf-8-sig")


# =====================================
# RINGKASAN
# =====================================

print("\n====================================")
print("       HASIL PEMERIKSAAN pHASH")
print("====================================")

print("Total gambar:", len(daftar_gambar))
print("Pasangan kandidat mirip:", len(hasil))
print("Laporan:", FILE_OUTPUT)

if len(hasil) == 0:
    print("\nTidak ditemukan kandidat duplikasi visual.")

else:
    print("\nContoh kandidat yang ditemukan:")

    for _, baris in df.head(10).iterrows():
        print("\nJarak:", baris["Jarak pHash"])
        print("Gambar 1:", baris["Gambar 1"])
        print("Gambar 2:", baris["Gambar 2"])

print("\nPemeriksaan selesai.")
