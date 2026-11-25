import matplotlib.pyplot as plt


def tampilkan_histogram_hsv(histogram):
    """
    Menampilkan histogram warna HSV biji kopi.
    """

    fig, axes = plt.subplots(3, 1, figsize=(10, 8))

    # Histogram Hue
    axes[0].plot(histogram["H"], color="orange")
    axes[0].set_title("Histogram Hue (H)")
    axes[0].set_xlabel("Intensitas Hue (0–179)")
    axes[0].set_ylabel("Frekuensi Piksel")
    axes[0].set_xlim(0, 179)
    axes[0].grid(alpha=0.3)

    # Histogram Saturation
    axes[1].plot(histogram["S"], color="purple")
    axes[1].set_title("Histogram Saturation (S)")
    axes[1].set_xlabel("Intensitas Saturation (0–255)")
    axes[1].set_ylabel("Frekuensi Piksel")
    axes[1].set_xlim(0, 255)
    axes[1].grid(alpha=0.3)

    # Histogram Value
    axes[2].plot(histogram["V"], color="gray")
    axes[2].set_title("Histogram Value (V)")
    axes[2].set_xlabel("Intensitas Value (0–255)")
    axes[2].set_ylabel("Frekuensi Piksel")
    axes[2].set_xlim(0, 255)
    axes[2].grid(alpha=0.3)

    fig.suptitle("Histogram Warna HSV Biji Kopi")
    plt.tight_layout()
    plt.show()
