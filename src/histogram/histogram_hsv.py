import cv2
import numpy as np


def hitung_histogram_hsv(image_bgr, mask_final):
    """
    Menghitung histogram kanal H, S, dan V
    berdasarkan piksel objek biji kopi.
    """

    # Konversi gambar BGR menjadi HSV
    image_hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)

    # Ambil area objek biji kopi dari mask
    mask = mask_final > 0

    if not np.any(mask):
        raise ValueError("Objek biji kopi tidak ditemukan pada mask.")

    # Ambil piksel objek
    piksel_objek = image_hsv[mask]

    # Hitung histogram masing-masing kanal
    histogram_h = np.histogram(
        piksel_objek[:, 0], bins=180, range=(0, 180)
    )[0]

    histogram_s = np.histogram(
        piksel_objek[:, 1], bins=256, range=(0, 256)
    )[0]

    histogram_v = np.histogram(
        piksel_objek[:, 2], bins=256, range=(0, 256)
    )[0]

    return {
        "H": histogram_h,
        "S": histogram_s,
        "V": histogram_v
    }
