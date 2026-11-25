import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import random

# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = Path(r"D:\KopiLens")

INPUT_DIR = BASE_DIR / "hasil_preprocessing" / "train"
OUTPUT_DIR = BASE_DIR / "hasil_uji_segmentasi_v7"

KATEGORI = ["Green", "Light", "Medium", "Dark"]

JUMLAH_SAMPEL = 5
RANDOM_SEED = 42


# =====================================
# SEGMENTASI LAB + GRABCUT
# =====================================

def segmentasi_v7(image):

    tinggi, lebar = image.shape[:2]
    tepi = 8

    # 1. Konversi ke LAB
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    lab_float = lab.astype(np.float32)

    # 2. Estimasi warna background dari tepi
    area_tepi = np.concatenate([
        lab_float[:tepi, :, :].reshape(-1, 3),
        lab_float[-tepi:, :, :].reshape(-1, 3),
        lab_float[:, :tepi, :].reshape(-1, 3),
        lab_float[:, -tepi:, :].reshape(-1, 3)
    ])

    warna_bg = np.median(area_tepi, axis=0)

    # 3. Menghitung jarak warna LAB
    jarak_lab = np.linalg.norm(
        lab_float - warna_bg,
        axis=2
    )

    jarak_uint8 = np.clip(
        jarak_lab, 0, 255
    ).astype(np.uint8)

    # 4. Threshold Otsu
    _, kandidat = cv2.threshold(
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

    mask[kandidat > 0] = cv2.GC_PR_FGD

    # Tepi gambar dipastikan background
    mask[:tepi, :] = cv2.GC_BGD
    mask[-tepi:, :] = cv2.GC_BGD
    mask[:, :tepi] = cv2.GC_BGD
    mask[:, -tepi:] = cv2.GC_BGD

    # Area pusat sebagai foreground
    pusat = (lebar // 2, tinggi // 2)

    cv2.ellipse(
        mask,
        pusat,
        (int(lebar * 0.13), int(tinggi * 0.18)),
        0, 0, 360,
        cv2.GC_FGD,
        -1
    )

    # 6. GrabCut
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

    mask_grabcut = np.where(
        (mask == cv2.GC_FGD) |
        (mask == cv2.GC_PR_FGD),
        255,
        0
    ).astype(np.uint8)

    # 7. Mengambil komponen yang memuat pusat objek
    jumlah, labels, stats, _ = (
        cv2.connectedComponentsWithStats(
            mask_grabcut,
            connectivity=8
        )
    )

    label_pusat = labels[pusat[1], pusat[0]]

    if label_pusat == 0:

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

    # 8. Mencari kontur terbesar
    kontur, _ = cv2.findContours(
        mask_objek,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if not kontur:
        raise ValueError("Kontur objek tidak ditemukan")

    kontur_terbesar = max(
        kontur,
        key=cv2.contourArea
    )

    # 9. Membuat pembatas elips dari kontur
    # Margin 8% digunakan agar bentuk biji tidak
    # terlalu mudah terpotong.
    mask_elips = np.zeros(
        (tinggi, lebar),
        dtype=np.uint8
    )

    if len(kontur_terbesar) >= 5:

        ellipse = cv2.fitEllipse(kontur_terbesar)

        (cx, cy), (diameter1, diameter2), sudut = ellipse

        axes = (
            max(1, int(diameter1 * 0.54)),
            max(1, int(diameter2 * 0.54))
        )

        cv2.ellipse(
            mask_elips,
            (
                (int(cx), int(cy)),
                axes,
                sudut
            ),
            255,
            -1
        )

        # Menggabungkan mask GrabCut dengan
        # pembatas bentuk elips
        mask_final = cv2.bitwise_and(
            mask_objek,
            mask_elips
        )

        # Jika hasil terlalu kecil, gunakan
        # mask GrabCut agar objek tidak hilang.
        rasio = (
            np.count_nonzero(mask_final) /
            max(1, np.count_nonzero(mask_objek))
        )

        if rasio < 0.70:
            mask_final = mask_objek.copy()

    else:
        mask_final = mask_objek.copy()

    # 10. Membersihkan noise kecil
    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (3, 3)
    )

    mask_final = cv2.morphologyEx(
        mask_final,
        cv2.MORPH_CLOSE,
        kernel
    )

    # 11. Mengambil objek
    hasil = cv2.bitwise_and(
        image,
        image,
        mask=mask_final
    )

    return mask_objek, mask_final, hasil


# =====================================
# PENGUJIAN 20 GAMBAR ACAK
# =====================================

random.seed(RANDOM_SEED)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

for kelas in KATEGORI:

    folder = INPUT_DIR / kelas
    daftar = sorted(folder.glob("*.png"))

    if len(daftar) < JUMLAH_SAMPEL:
        print("Sampel tidak cukup:", kelas)
        continue

    sampel = random.sample(
        daftar,
        JUMLAH_SAMPEL
    )

    folder_output = OUTPUT_DIR / kelas
    folder_output.mkdir(
        parents=True,
        exist_ok=True
    )

    fig, axes = plt.subplots(
        JUMLAH_SAMPEL,
        4,
        figsize=(14, 16)
    )

    for i, path in enumerate(sampel):

        image = cv2.imread(str(path))

        if image is None:
            print("Gagal membaca:", path.name)
            continue

        try:

            mask_gc, mask_final, hasil = (
                segmentasi_v7(image)
            )

            nama = path.stem

            cv2.imwrite(
                str(folder_output / f"{nama}_mask_gc.png"),
                mask_gc
            )

            cv2.imwrite(
                str(folder_output / f"{nama}_mask_final.png"),
                mask_final
            )

            cv2.imwrite(
                str(folder_output / f"{nama}_hasil.png"),
                hasil
            )

            image_rgb = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2RGB
            )

            hasil_rgb = cv2.cvtColor(
                hasil,
                cv2.COLOR_BGR2RGB
            )

            axes[i, 0].imshow(image_rgb)
            axes[i, 0].set_title(
                f"Asli: {path.name}"
            )

            axes[i, 1].imshow(
                mask_gc,
                cmap="gray",
                vmin=0,
                vmax=255
            )
            axes[i, 1].set_title("Mask GrabCut")

            axes[i, 2].imshow(
                mask_final,
                cmap="gray",
                vmin=0,
                vmax=255
            )
            axes[i, 2].set_title("Mask Kontur")

            axes[i, 3].imshow(hasil_rgb)
            axes[i, 3].set_title("Hasil Segmentasi")

            print("Berhasil:", kelas, path.name)

        except Exception as e:
            print("Gagal:", path.name, "|", e)

            for ax in axes[i]:
                ax.axis("off")

        for ax in axes[i]:
            ax.axis("off")

    plt.tight_layout()

    hasil_visual = (
        folder_output / f"evaluasi_{kelas}.png"
    )

    plt.savefig(
        hasil_visual,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Gambar evaluasi:", hasil_visual)

print("\nPengujian V7 selesai!")
print("Lokasi hasil:", OUTPUT_DIR)
