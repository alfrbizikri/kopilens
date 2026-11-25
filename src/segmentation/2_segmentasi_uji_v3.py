import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = Path(r"D:\KopiLens")

INPUT_DIR = BASE_DIR / "hasil_preprocessing"
OUTPUT_DIR = BASE_DIR / "hasil_uji_segmentasi_v3"

KATEGORI = ["Green", "Light", "Medium", "Dark"]

# =====================================
# FUNGSI SEGMENTASI
# =====================================

def segmentasi_grabcut(image):

    tinggi, lebar = image.shape[:2]

    mask = np.zeros((tinggi, lebar), np.uint8)

    # Area awal objek
    x = int(lebar * 0.20)
    y = int(tinggi * 0.15)
    w = int(lebar * 0.60)
    h = int(tinggi * 0.70)

    rectangle = (x, y, w, h)

    bg_model = np.zeros((1, 65), np.float64)
    fg_model = np.zeros((1, 65), np.float64)

    cv2.grabCut(
        image,
        mask,
        rectangle,
        bg_model,
        fg_model,
        8,
        cv2.GC_INIT_WITH_RECT
    )

    # Mask awal hasil GrabCut
    mask_biner = np.where(
        (mask == cv2.GC_FGD) |
        (mask == cv2.GC_PR_FGD),
        255,
        0
    ).astype(np.uint8)

    # Kernel morfologi
    kernel_open = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, (3, 3)
    )

    kernel_close = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, (5, 5)
    )

    # Mengurangi noise kecil
    mask_open = cv2.morphologyEx(
        mask_biner,
        cv2.MORPH_OPEN,
        kernel_open
    )

    # Menutup celah kecil pada objek
    mask_close = cv2.morphologyEx(
        mask_open,
        cv2.MORPH_CLOSE,
        kernel_close
    )

    # Mencari komponen objek
    jumlah, labels, stats, centroids = (
        cv2.connectedComponentsWithStats(
            mask_close,
            connectivity=8
        )
    )

    if jumlah <= 1:
        raise ValueError("Objek tidak ditemukan")

    # Memilih komponen terbesar selain background
    area = stats[1:, cv2.CC_STAT_AREA]
    label_terbesar = 1 + np.argmax(area)

    mask_final = np.where(
        labels == label_terbesar,
        255,
        0
    ).astype(np.uint8)

    # Mengambil objek dari citra asli
    objek = cv2.bitwise_and(
        image,
        image,
        mask=mask_final
    )

    return mask_biner, mask_final, objek


# =====================================
# PENGUJIAN EMPAT KATEGORI
# =====================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(
    len(KATEGORI), 4,
    figsize=(14, 15)
)

for i, kelas in enumerate(KATEGORI):

    folder = INPUT_DIR / "train" / kelas
    daftar = sorted(folder.glob("*.png"))

    if not daftar:
        print("Gambar tidak ditemukan:", kelas)
        continue

    path = daftar[0]
    image = cv2.imread(str(path))

    if image is None:
        print("Gagal membaca:", path)
        continue

    try:
        mask_awal, mask_final, objek = (
            segmentasi_grabcut(image)
        )

        folder_output = OUTPUT_DIR / kelas
        folder_output.mkdir(parents=True, exist_ok=True)

        cv2.imwrite(
            str(folder_output / "mask_awal.png"),
            mask_awal
        )

        cv2.imwrite(
            str(folder_output / "mask_final.png"),
            mask_final
        )

        cv2.imwrite(
            str(folder_output / "hasil_segmentasi.png"),
            objek
        )

        image_rgb = cv2.cvtColor(
            image, cv2.COLOR_BGR2RGB
        )

        objek_rgb = cv2.cvtColor(
            objek, cv2.COLOR_BGR2RGB
        )

        axes[i, 0].imshow(image_rgb)
        axes[i, 0].set_title(f"{kelas} - Asli")

        axes[i, 1].imshow(mask_awal, cmap="gray")
        axes[i, 1].set_title("Mask GrabCut")

        axes[i, 2].imshow(mask_final, cmap="gray")
        axes[i, 2].set_title("Mask Morfologi")

        axes[i, 3].imshow(objek_rgb)
        axes[i, 3].set_title("Hasil Segmentasi")

        for ax in axes[i]:
            ax.axis("off")

        print("Berhasil:", kelas)

    except Exception as e:
        print("Gagal:", kelas, "|", e)

plt.tight_layout()

hasil_visual = OUTPUT_DIR / "perbandingan_segmentasi_v3.png"

plt.savefig(
    hasil_visual,
    dpi=150,
    bbox_inches="tight"
)

plt.show()

print("\nPengujian segmentasi V3 selesai!")
print("Hasil:", hasil_visual)
