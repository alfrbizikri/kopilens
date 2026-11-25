import cv2
import numpy as np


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

    # 10. Mengambil komponen yang terhubung dengan pusat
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

    # 11. Morphological Closing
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

    return {
        "jarak_ab": jarak_ab_uint8,
        "kandidat": kandidat,
        "mask_grabcut": mask_grabcut,
        "mask_final": mask_final,
        "hasil": hasil
    }
