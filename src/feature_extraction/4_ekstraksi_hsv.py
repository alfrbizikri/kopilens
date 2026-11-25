import cv2
import numpy as np
import pandas as pd
from pathlib import Path

# ==================================================
# 1. MENENTUKAN FOLDER
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

FOLDER_HASIL = ROOT / "experiments" / "hasil_uji_segmentasi_v8"
FOLDER_OUTPUT = ROOT / "experiments" / "hasil_ekstraksi_hsv"

FOLDER_OUTPUT.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]

data = []

# ==================================================
# 2. PROSES EKSTRAKSI HSV
# ==================================================

for kelas in KATEGORI:

    folder_kelas = FOLDER_HASIL / kelas

    if not folder_kelas.exists():
        print(f"Folder tidak ditemukan: {folder_kelas}")
        continue

    daftar_hasil = sorted(folder_kelas.glob("*_hasil.png"))

    for file_hasil in daftar_hasil:

        nama = file_hasil.name.replace("_hasil.png", "")

        file_mask = folder_kelas / f"{nama}_mask_final.png"

        if not file_mask.exists():
            print(f"Mask tidak ditemukan: {file_mask.name}")
            continue

        # Membaca citra hasil segmentasi dan mask
        citra = cv2.imread(str(file_hasil))
        mask = cv2.imread(str(file_mask), cv2.IMREAD_GRAYSCALE)

        if citra is None or mask is None:
            print(f"Gagal membaca: {nama}")
            continue

        # Mengubah BGR menjadi HSV
        hsv = cv2.cvtColor(citra, cv2.COLOR_BGR2HSV)

        # Mengambil piksel objek berdasarkan mask
        piksel_objek = hsv[mask > 0]

        if len(piksel_objek) == 0:
            print(f"Tidak ada piksel objek: {nama}")
            continue

        # Memisahkan channel H, S, dan V
        H = piksel_objek[:, 0]
        S = piksel_objek[:, 1]
        V = piksel_objek[:, 2]

        # Menghitung rata-rata setiap channel
        rata_H = np.mean(H)
        rata_S = np.mean(S)
        rata_V = np.mean(V)

        data.append({
            "Kategori": kelas,
            "Nama_Gambar": file_hasil.name,
            "Jumlah_Piksel": len(piksel_objek),
            "Rata_H": round(rata_H, 2),
            "Rata_S": round(rata_S, 2),
            "Rata_V": round(rata_V, 2)
        })

        print(
            f"{kelas} | {nama} | "
            f"H={rata_H:.2f}, "
            f"S={rata_S:.2f}, "
            f"V={rata_V:.2f}"
        )

# ==================================================
# 3. MENYIMPAN HASIL KE CSV
# ==================================================

if data:

    df = pd.DataFrame(data)

    file_csv = FOLDER_OUTPUT / "hasil_ekstraksi_hsv_semua_kategori.csv"

    df.to_csv(file_csv, index=False)

    print("\n===================================")
    print("EKSTRAKSI HSV SELESAI")
    print("===================================")
    print(f"Jumlah gambar diproses: {len(df)}")
    print(f"Hasil disimpan di: {file_csv}")

else:
    print("Tidak ada data yang berhasil diekstraksi.")
