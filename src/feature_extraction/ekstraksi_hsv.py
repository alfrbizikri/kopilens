import cv2
import numpy as np


def ekstraksi_hsv(image_bgr, mask_final):
    """
    Menghitung rata-rata H, S, dan V
    dari objek berdasarkan mask Segmentasi V8.
    """

    # Konversi BGR menjadi HSV
    image_hsv = cv2.cvtColor(
        image_bgr,
        cv2.COLOR_BGR2HSV
    )

    # Ambil piksel objek berdasarkan mask
    mask = mask_final > 0

    if not np.any(mask):
        raise ValueError(
            "Objek tidak ditemukan pada mask segmentasi."
        )

    piksel_objek = image_hsv[mask]

    # Hitung rata-rata setiap kanal HSV
    rata_h = np.mean(piksel_objek[:, 0])
    rata_s = np.mean(piksel_objek[:, 1])
    rata_v = np.mean(piksel_objek[:, 2])

    return {
        "H": round(float(rata_h), 2),
        "S": round(float(rata_s), 2),
        "V": round(float(rata_v), 2)
    }
