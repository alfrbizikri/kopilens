import cv2
import numpy as np


def hitung_histogram_rgb(image_bgr, mask_final):
    """
    Menghitung histogram kanal R, G, dan B
    berdasarkan piksel objek biji kopi.
    """

    # Konversi gambar BGR menjadi RGB
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

    # Ambil area objek biji kopi dari mask
    mask = mask_final > 0

    if not np.any(mask):
        raise ValueError("Objek biji kopi tidak ditemukan pada mask.")

    # Ambil piksel objek
    piksel_objek = image_rgb[mask]

    # Hitung histogram masing-masing kanal
    histogram_r = np.histogram(
        piksel_objek[:, 0], bins=256, range=(0, 256)
    )[0]

    histogram_g = np.histogram(
        piksel_objek[:, 1], bins=256, range=(0, 256)
    )[0]

    histogram_b = np.histogram(
        piksel_objek[:, 2], bins=256, range=(0, 256)
    )[0]

    return {
        "R": histogram_r,
        "G": histogram_g,
        "B": histogram_b
    }
