import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = Path(r"D:\KopiLens")

INPUT_DIR = BASE_DIR / "hasil_preprocessing"
OUTPUT_DIR = BASE_DIR / "hasil_uji_segmentasi_v5"

KATEGORI = ["Green", "Light", "Medium", "Dark"]


# =====================================
# FUNGSI SEGMENTASI LAB + GRABCUT
# =====================================

def segmentasi_lab_grabcut(image):

    tinggi, lebar = image.shape[:2]

    # 1. Konversi BGR ke LAB
    lab = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2LAB
    )

    lab_float = lab.astype(np.float32)

    # 2. Mengambil sampel warna background
    tepi = 8

    area_tepi = np.concatenate([
        lab_float[:tepi, :, :].reshape(-1, 3),
        lab_float[-tepi:, :, :].reshape(-1, 3),
        lab_float[:, :tepi, :].reshape(-1, 3),
        lab_float[:, -tepi:, :].reshape(-1, 3)
    ])

    warna_background = np.median(
        area_tepi,
        axis=0
    )

    # 3. Menghitung jarak warna LAB
    jarak_warna = np.linalg.norm(
        lab_float - warna_background,
        axis=2
    )

    # 4. Membuat threshold Otsu
    jarak_uint8 = np.clip(
        jarak_warna,
        0,
        255
    ).astype(np.uint8)

    threshold, mask_otsu = cv2.threshold(
        jarak_uint8,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # 5. Inisialisasi mask GrabCut
    mask = np.full(
        (tinggi, lebar),
        cv2.GC_PR_BGD,
        dtype=np.uint8
    )

    # Area dengan perbedaan warna besar
    # menjadi probable foreground
    mask[mask_otsu > 0] = cv2.GC_PR_FGD

    # 6. Area tepi dipastikan background
    mask[:tepi, :] = cv2.GC_BGD
    mask[-tepi:, :] = cv2.GC_BGD
    mask[:, :tepi] = cv2.GC_BGD
    mask[:, -tepi:] = cv2.GC_BGD

    # 7. Area tengah sebagai definite foreground
    pusat = (lebar // 2, tinggi // 2)

    sumbu = (
        int(lebar * 0.15),
        int(tinggi * 0.20)
    )

    cv2.ellipse(
        mask,
        pusat,
        sumbu,
        0,
        0,
        360,
        cv2.GC_FGD,
        -1
    )

    # 8. Proses GrabCut
    bg_model = np.zeros(
        (1, 65),
        np.float64
    )

    fg_model = np.zeros(
        (1, 65),
        np.float64
    )

    cv2.grabCut(
        image,
        mask,
        None,
        bg_model,
        fg_model,
        10,
        cv2.GC_INIT_WITH_MASK
    )

    # 9. Membuat mask biner
    mask_biner = np.where(
        (mask == cv2.GC_FGD) |
        (mask == cv2.GC_PR_FGD),
        255,
        0
    ).astype(np.uint8)

    # 10. Membersihkan noise ringan
    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (3, 3)
    )

    mask_bersih = cv2.morphologyEx(
        mask_biner,
        cv2.MORPH_OPEN,
        kernel
    )

    # 11. Mengambil komponen terbesar
    jumlah, labels, stats, _ = (
        cv2.connectedComponentsWithStats(
            mask_bersih,
            connectivity=8
        )
    )

    if jumlah <= 1:
        raise ValueError("Objek tidak ditemukan")

    area = stats[1:, cv2.CC_STAT_AREA]

    label_terbesar = 1 + np.argmax(area)

    mask_final = np.where(
        labels == label_terbesar,
        255,
        0
    ).astype(np.uint8)

    # 12. Mengambil objek dari gambar asli
    objek = cv2.bitwise_and(
        image,
        image,
        mask=mask_final
    )

    return jarak_uint8, mask_otsu, mask_final, objek


# =====================================
# PENGUJIAN EMPAT KATEGORI
# =====================================

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

fig, axes = plt.subplots(
    len(KATEGORI),
    5,
    figsize=(16, 15)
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
        jarak, mask_otsu, mask_final, objek = (
            segmentasi_lab_grabcut(image)
        )

        folder_output = OUTPUT_DIR / kelas

        folder_output.mkdir(
            parents=True,
            exist_ok=True
        )

        cv2.imwrite(
            str(folder_output / "jarak_lab.png"),
            jarak
        )

        cv2.imwrite(
            str(folder_output / "mask_otsu.png"),
            mask_otsu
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
            image,
            cv2.COLOR_BGR2RGB
        )

        objek_rgb = cv2.cvtColor(
            objek,
            cv2.COLOR_BGR2RGB
        )

        axes[i, 0].imshow(image_rgb)
        axes[i, 0].set_title(f"{kelas} - Asli")

        axes[i, 1].imshow(
            jarak,
            cmap="gray"
        )
        axes[i, 1].set_title("Jarak Warna LAB")

        axes[i, 2].imshow(
            mask_otsu,
            cmap="gray"
        )
        axes[i, 2].set_title("Mask Otsu")

        axes[i, 3].imshow(
            mask_final,
            cmap="gray"
        )
        axes[i, 3].set_title("Mask GrabCut")

        axes[i, 4].imshow(objek_rgb)
        axes[i, 4].set_title("Hasil Segmentasi")

        for ax in axes[i]:
            ax.axis("off")

        print("Berhasil:", kelas)

    except Exception as e:
        print("Gagal:", kelas, "|", e)

plt.tight_layout()

hasil_visual = (
    OUTPUT_DIR / "perbandingan_segmentasi_v5.png"
)

plt.savefig(
    hasil_visual,
    dpi=150,
    bbox_inches="tight"
)

plt.show()

print("\nPengujian V5 selesai!")
print("Hasil:", hasil_visual)
