import cv2
import numpy as np


def ekstraksi_rgb(image_bgr, mask_final):
    """
    Menghitung rata-rata RGB dari objek
    berdasarkan mask hasil Segmentasi V8.
    """

    # Konversi gambar BGR menjadi RGB
    image_rgb = cv2.cvtColor(
        image_bgr,
        cv2.COLOR_BGR2RGB
    )

    # Pastikan mask berbentuk biner
    mask = mask_final > 0

    # Pastikan ada piksel objek yang terdeteksi
    if not np.any(mask):
        raise ValueError(
            "Objek tidak ditemukan pada mask segmentasi."
        )

    # Ambil piksel objek saja
    piksel_objek = image_rgb[mask]

    # Hitung rata-rata setiap kanal
    rata_r = np.mean(piksel_objek[:, 0])
    rata_g = np.mean(piksel_objek[:, 1])
    rata_b = np.mean(piksel_objek[:, 2])

    return {
        "R": round(float(rata_r), 2),
        "G": round(float(rata_g), 2),
        "B": round(float(rata_b), 2)
    }
