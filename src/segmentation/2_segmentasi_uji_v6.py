import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = Path(r"D:\KopiLens")
INPUT_DIR = BASE_DIR / "hasil_preprocessing"
OUTPUT_DIR = BASE_DIR / "hasil_uji_segmentasi_v6"

KATEGORI = ["Green", "Light", "Medium", "Dark"]


# =====================================
# FUNGSI SEGMENTASI OTOMATIS V6
# =====================================

def segmentasi_otomatis(image):

    tinggi, lebar = image.shape[:2]

    # 1. Konversi BGR ke LAB
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    lab_float = lab.astype(np.float32)

    # 2. Mengambil sampel background dari tepi
    tepi = 8

    area_tepi = np.concatenate([
        lab_float[:tepi, :, :].reshape(-1, 3),
        lab_float[-tepi:, :, :].reshape(-1, 3),
        lab_float[:, :tepi, :].reshape(-1, 3),
        lab_float[:, -tepi:, :].reshape(-1, 3)
    ])

    # Median warna background
    warna_bg = np.median(area_tepi, axis=0)

    # 3. Menghitung perbedaan warna LAB
    jarak_lab = np.linalg.norm(
        lab_float - warna_bg,
        axis=2
    )

    jarak_uint8 = np.clip(
        jarak_lab, 0, 255
    ).astype(np.uint8)

    # 4. Threshold Otsu sebagai kandidat foreground
    _, kandidat = cv2.threshold(
        jarak_uint8,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # 5. Membuat mask awal GrabCut
    mask = np.full(
        (tinggi, lebar),
        cv2.GC_PR_BGD,
        dtype=np.uint8
    )

    # Kandidat dari analisis warna
    mask[kandidat > 0] = cv2.GC_PR_FGD

    # Area tepi dipastikan background
    mask[:tepi, :] = cv2.GC_BGD
    mask[-tepi:, :] = cv2.GC_BGD
    mask[:, :tepi] = cv2.GC_BGD
    mask[:, -tepi:] = cv2.GC_BGD

    # Area pusat sebagai definite foreground
    pusat = (lebar // 2, tinggi // 2)

    sumbu = (
        int(lebar * 0.13),
        int(tinggi * 0.18)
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

    # 6. Proses GrabCut
    bg_model = np.zeros((1, 65), np.float64)
    fg_model = np.zeros((1, 65), np.float64)

    cv2.grabCut(
        image,
        mask,
        None,
        bg_model,
        fg_model,
        10,
        cv2.GC_INIT_WITH_MASK
    )

    # 7. Mengubah hasil menjadi mask biner
    mask_biner = np.where(
        (mask == cv2.GC_FGD) |
        (mask == cv2.GC_PR_FGD),
        255,
        0
    ).astype(np.uint8)

    # 8. Menentukan komponen yang mencakup pusat objek
    jumlah, labels, stats, _ = (
        cv2.connectedComponentsWithStats(
            mask_biner,
            connectivity=8
        )
    )

    label_pusat = labels[pusat[1], pusat[0]]

    if label_pusat == 0:

        # Fallback: gunakan komponen terbesar
        if jumlah <= 1:
            raise ValueError("Objek tidak ditemukan")

        label_pusat = 1 + np.argmax(
            stats[1:, cv2.CC_STAT_AREA]
        )

    mask_objek = np.where(
        labels == label_pusat,
        255,
        0
    ).astype(np.uint8)

    # 9. Membersihkan noise kecil
    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (3, 3)
    )

    mask_objek = cv2.morphologyEx(
        mask_objek,
        cv2.MORPH_CLOSE,
        kernel
    )

    # 10. Mengambil objek
    hasil = cv2.bitwise_and(
        image,
        image,
        mask=mask_objek
    )

    return jarak_uint8, kandidat, mask_objek, hasil


# =====================================
# PENGUJIAN EMPAT KATEGORI
# =====================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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

        jarak, kandidat, mask, hasil = (
            segmentasi_otomatis(image)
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
            str(folder_output / "kandidat_otsu.png"),
            kandidat
        )

        cv2.imwrite(
            str(folder_output / "mask_final.png"),
            mask
        )

        cv2.imwrite(
            str(folder_output / "hasil_segmentasi.png"),
            hasil
        )

        image_rgb = cv2.cvtColor(
            image, cv2.COLOR_BGR2RGB
        )

        hasil_rgb = cv2.cvtColor(
            hasil, cv2.COLOR_BGR2RGB
        )

        axes[i, 0].imshow(image_rgb)
        axes[i, 0].set_title(f"{kelas} - Asli")

        axes[i, 1].imshow(
            jarak, cmap="gray"
        )
        axes[i, 1].set_title("Jarak LAB")

        axes[i, 2].imshow(
            kandidat, cmap="gray"
        )
        axes[i, 2].set_title("Kandidat Otsu")

        axes[i, 3].imshow(
            mask, cmap="gray"
        )
        axes[i, 3].set_title("Mask Final")

        axes[i, 4].imshow(hasil_rgb)
        axes[i, 4].set_title("Hasil Segmentasi")

        for ax in axes[i]:
            ax.axis("off")

        print("Berhasil:", kelas)

    except Exception as e:
        print("Gagal:", kelas, "|", e)

plt.tight_layout()

hasil_visual = (
    OUTPUT_DIR / "perbandingan_segmentasi_v6.png"
)

plt.savefig(
    hasil_visual,
    dpi=150,
    bbox_inches="tight"
)

plt.show()

print("\nPengujian V6 selesai!")
print("Hasil:", hasil_visual)
