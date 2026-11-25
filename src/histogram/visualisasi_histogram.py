import matplotlib.pyplot as plt


def tampilkan_histogram_rgb(histogram):
    """
    Menampilkan histogram warna RGB biji kopi.
    """

    plt.figure(figsize=(10, 5))

    plt.plot(histogram["R"], color="red", label="Red (R)")
    plt.plot(histogram["G"], color="green", label="Green (G)")
    plt.plot(histogram["B"], color="blue", label="Blue (B)")

    plt.title("Histogram Warna RGB Biji Kopi")
    plt.xlabel("Intensitas Warna (0–255)")
    plt.ylabel("Frekuensi Piksel")

    plt.xlim(0, 255)
    plt.legend()
    plt.grid(alpha=0.3)

    plt.tight_layout()
    plt.show()
