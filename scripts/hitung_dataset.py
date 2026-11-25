from pathlib import Path

FOLDER_DATASET = Path(r"D:\KopiLens\archive")

kategori = ["Green", "Light", "Medium", "Dark"]
ekstensi = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

print("=" * 45)
print("       DISTRIBUSI DATASET KOPILENS")
print("=" * 45)

total = 0

for split in ["train", "test"]:
    print(f"\n[{split.upper()}]")

    for kelas in kategori:
        folder = FOLDER_DATASET / split / kelas

        if not folder.exists():
            print(f"{kelas}: Folder tidak ditemukan")
            continue

        jumlah = sum(
            1 for file in folder.rglob("*")
            if file.is_file() and file.suffix.lower() in ekstensi
        )

        total += jumlah
        print(f"{kelas:10} : {jumlah} gambar")

print("\n" + "=" * 45)
print(f"TOTAL GAMBAR TERSISA: {total}")
print("=" * 45)
