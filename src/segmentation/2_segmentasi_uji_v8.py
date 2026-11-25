import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import random
import csv

# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = Path(r"D:\KopiLens")

INPUT_DIR = BASE_DIR / "hasil_preprocessing" / "train"
OUTPUT_DIR = BASE_DIR / "hasil_uji_segmentasi_v8"

KATEGORI = ["Green", "Light", "Medium", "Dark"]

JUMLAH_SAMPEL = 5
RANDOM_SEED = 42


# =====================================
# FUNGSI SEGMENTASI V8
# =====================================

def segmentasi_v8(image):

    tinggi, lebar = image.shape[:2]
    tepi = 8

    # 1. Konversi BGR ke LAB
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    lab_float = lab.astype(np.float32)

    # 2. Mengambil kanal A dan B
    kanal_a = lab_float[:, :, 1]
    kanal_b = lab_float[:, :, 2]

    # 3. Mengambil sampel background dari area tepi
    area_tepi = np.concatenate([
        lab_float[:tepi, :, 1:3].reshape(-1, 2),
        lab_float[-tepi:, :, 1:3].reshape(-1, 2),
        lab_float[:, :tepi, 1:3].reshape(-1, 2),
        lab_float[:, -tepi:, 1:3].reshape(-1, 2)
    ])

    warna_bg = np.median(area_tepi, axis=0)

    # 4. Menghitung jarak kromatisitas A-B
    jarak_ab = np.sqrt(
        (kanal_a - warna_bg[0]) ** 2 +
        (kanal_b - warna_bg[1]) ** 2
    )

    jarak_ab_uint8 = np.clip(
        jarak_ab, 0, 255
    ).astype(np.uint8)

    # 5. Threshold Otsu
    _, kandidat = cv2.threshold(
        jarak_ab_uint8,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # 6. Inisialisasi mask GrabCut
    mask = np.full(
        (tinggi, lebar),
        cv2.GC_PR_BGD,
        dtype=np.uint8
    )

    # Area dengan perbedaan kromatisitas
    # menjadi kemungkinan foreground
    mask[kandidat > 0] = cv2.GC_PR_FGD

    # Area tepi dipastikan background
    mask[:tepi, :] = cv2.GC_BGD
    mask[-tepi:, :] = cv2.GC_BGD
    mask[:, :tepi] = cv2.GC_BGD
    mask[:, -tepi:] = cv2.GC_BGD

    # 7. Area tengah sebagai definite foreground
    pusat = (lebar // 2, tinggi // 2)

    cv2.ellipse(
        mask,
        pusat,
        (
            int(lebar * 0.13),
            int(tinggi * 0.18)
        ),
        0,
        0,
        360,
        cv2.GC_FGD,
        -1
    )

    # 8. Menjalankan GrabCut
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

    # 9. Membuat mask biner
    mask_grabcut = np.where(
        (mask == cv2.GC_FGD) |
        (mask == cv2.GC_PR_FGD),
        255,
        0
    ).astype(np.uint8)

    # 10. Mengambil komponen yang terhubung
    # dengan area pusat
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

    mask_final = np.where(
        labels == label_pusat,
        255,
        0
    ).astype(np.uint8)

    # 11. Membersihkan noise kecil
    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (3, 3)
    )

    mask_final = cv2.morphologyEx(
        mask_final,
        cv2.MORPH_CLOSE,
        kernel
    )

    # 12. Mengambil objek dari gambar asli
    hasil = cv2.bitwise_and(
        image,
        image,
        mask=mask_final
    )

    return (
        jarak_ab_uint8,
        kandidat,
        mask_grabcut,
        mask_final,
        hasil
    )


# =====================================
# PENGUJIAN 20 GAMBAR ACAK
# =====================================

random.seed(RANDOM_SEED)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

laporan = []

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
        6,
        figsize=(18, 17)
    )

    for i, path in enumerate(sampel):

        image = cv2.imread(str(path))

        if image is None:
            print("Gagal membaca:", path.name)
            continue

        try:

            (
                jarak_ab,
                kandidat,
                mask_gc,
                mask_final,
                hasil
            ) = segmentasi_v8(image)

            nama = path.stem

            # Simpan hasil setiap gambar
            cv2.imwrite(
                str(folder_output / f"{nama}_jarak_ab.png"),
                jarak_ab
            )

            cv2.imwrite(
                str(folder_output / f"{nama}_kandidat.png"),
                kandidat
            )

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

            # Konversi untuk visualisasi
            image_rgb = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2RGB
            )

            hasil_rgb = cv2.cvtColor(
                hasil,
                cv2.COLOR_BGR2RGB
            )

            # Menghitung persentase area mask
            rasio_objek = (
                np.count_nonzero(mask_final) /
                mask_final.size
            ) * 100

            laporan.append([
                kelas,
                path.name,
                round(rasio_objek, 2),
                "Berhasil"
            ])

            # Menampilkan hasil
            axes[i, 0].imshow(image_rgb)
            axes[i, 0].set_title("Citra Asli")

            axes[i, 1].imshow(
                jarak_ab,
                cmap="gray"
            )
            axes[i, 1].set_title("Jarak LAB A-B")

            axes[i, 2].imshow(
                kandidat,
                cmap="gray"
            )
            axes[i, 2].set_title("Mask Otsu")

            axes[i, 3].imshow(
                mask_gc,
                cmap="gray"
            )
            axes[i, 3].set_title("Mask GrabCut")

            axes[i, 4].imshow(
                mask_final,
                cmap="gray"
            )
            axes[i, 4].set_title("Mask Final")

            axes[i, 5].imshow(hasil_rgb)
            axes[i, 5].set_title("Hasil Segmentasi")

            print(
                f"Berhasil: {kelas} - {path.name} "
                f"| Area: {rasio_objek:.2f}%"
            )

        except Exception as e:

            print("Gagal:", path.name, "|", e)

            laporan.append([
                kelas,
                path.name,
                0,
                f"Gagal: {e}"
            ])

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

    print("Evaluasi tersimpan:", hasil_visual)


# =====================================
# MENYIMPAN LAPORAN
# =====================================

file_csv = OUTPUT_DIR / "laporan_v8.csv"

with open(
    file_csv,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Kategori",
        "Nama File",
        "Persentase Area Objek",
        "Status"
    ])

    writer.writerows(laporan)


print("\n====================================")
print("PENGUJIAN V8 SELESAI")
print("Total sampel:", len(laporan))
print("Laporan:", file_csv)
print("Folder hasil:", OUTPUT_DIR)
print("====================================")
