import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = Path(r"D:\KopiLens")

INPUT_DIR = BASE_DIR / "hasil_preprocessing"
OUTPUT_DIR = BASE_DIR / "hasil_uji_segmentasi"

KATEGORI = ["Green", "Light", "Medium", "Dark"]

# =====================================
# FUNGSI SEGMENTASI GRABCUT
# =====================================


def segmentasi_grabcut(image):

    tinggi, lebar = image.shape[:2]

    # Mask awal
    mask = np.zeros((tinggi, lebar), np.uint8)

    # Persegi lebih sempit agar area luar
    # dapat dikenali sebagai latar belakang
    x = int(lebar * 0.20)
    y = int(tinggi * 0.15)
    w = int(lebar * 0.60)
    h = int(tinggi * 0.70)

    rectangle = (x, y, w, h)

    background_model = np.zeros((1, 65), np.float64)
    foreground_model = np.zeros((1, 65), np.float64)

    # Proses GrabCut
    cv2.grabCut(
        image,
        mask,
        rectangle,
        background_model,
        foreground_model,
        8,
        cv2.GC_INIT_WITH_RECT
    )

    # Membuat mask biner
    mask_biner = np.where(
        (mask == cv2.GC_FGD) |
        (mask == cv2.GC_PR_FGD),
        255,
        0
    ).astype(np.uint8)

    # Mengambil kontur terbesar
    contours, _ = cv2.findContours(
        mask_biner,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        raise ValueError("Objek tidak ditemukan")

    kontur_terbesar = max(
        contours,
        key=cv2.contourArea
    )

    # Mask final
    mask_final = np.zeros_like(mask_biner)

    cv2.drawContours(
        mask_final,
        [kontur_terbesar],
        -1,
        255,
        cv2.FILLED
    )

    # Mengambil objek
    objek = cv2.bitwise_and(
        image,
        image,
        mask=mask_final
    )

    return mask_final, objek


# =====================================
# PENGUJIAN EMPAT KATEGORI
# =====================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(
    len(KATEGORI),
    3,
    figsize=(12, 14)
)

for i, kelas in enumerate(KATEGORI):

    folder = INPUT_DIR / "train" / kelas

    daftar_gambar = sorted(folder.glob("*.png"))

    if not daftar_gambar:
        print("Gambar tidak ditemukan:", kelas)
        continue

    path = daftar_gambar[0]

    image = cv2.imread(str(path))

    if image is None:
        print("Gagal membaca:", path)
        continue

    try:
        mask, objek = segmentasi_grabcut(image)

        # Simpan hasil
        folder_output = OUTPUT_DIR / kelas
        folder_output.mkdir(parents=True, exist_ok=True)

        cv2.imwrite(
            str(folder_output / f"{kelas}_mask.png"),
            mask
        )

        cv2.imwrite(
            str(folder_output / f"{kelas}_segmentasi.png"),
            objek
        )

        # Konversi untuk matplotlib
        image_rgb = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB
        )

        objek_rgb = cv2.cvtColor(
            objek,
            cv2.COLOR_BGR2RGB
        )

        axes[i, 0].imshow(image_rgb)
        axes[i, 0].set_title(f"{kelas} - Asli")

        axes[i, 1].imshow(mask, cmap="gray")
        axes[i, 1].set_title(f"{kelas} - Mask")

        axes[i, 2].imshow(objek_rgb)
        axes[i, 2].set_title(f"{kelas} - Hasil Segmentasi")

        for ax in axes[i]:
            ax.axis("off")

        print("Berhasil:", kelas)

    except Exception as e:
        print("Gagal:", kelas, "|", e)

plt.tight_layout()

hasil_visual = OUTPUT_DIR / "perbandingan_segmentasi.png"

plt.savefig(
    hasil_visual,
    dpi=150,
    bbox_inches="tight"
)

plt.show()

print("\nPengujian segmentasi selesai!")
print("Hasil:", hasil_visual)
