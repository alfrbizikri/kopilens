import sys
from pathlib import Path
import random

import cv2
import numpy as np
import pandas as pd


# ==========================================================
# 1. KONFIGURASI VALIDASI
# Mengatur lokasi dataset, folder hasil, kategori,
# kanal warna, dan pembagian data validasi.
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

# Lokasi folder data training
TRAIN_DIR = BASE_DIR / "dataset" / "archive" / "train"

# Lokasi penyimpanan hasil validasi
OUTPUT_DIR = BASE_DIR / "experiments" / "validasi_metode"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Kategori tingkat roasting biji kopi
CATEGORIES = ["Green", "Light", "Medium", "Dark"]

# Kanal warna yang dianalisis
CHANNELS = ["R", "G", "B", "H", "S", "V"]

# Format gambar yang dapat diproses
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}

# Pembagian data: 20% validasi dan 80% referensi
VALIDATION_RATIO = 0.20

# Angka pengacakan agar pembagian data konsisten
RANDOM_SEED = 42


# Memanggil fungsi segmentasi V8
# untuk memisahkan objek biji kopi dari background.
from src.segmentation.segmentasi_v8 import segmentasi_v8


# ==========================================================
# 2. EKSTRAKSI HISTOGRAM RGB DAN HSV
# Mengambil karakteristik warna biji kopi berdasarkan
# piksel objek yang diperoleh dari mask segmentasi.
# ==========================================================

def get_histograms(image_bgr, mask):

    """Histogram RGB/HSV dari piksel objek; tiap kanal dinormalisasi ke 100%."""

    # Memilih area objek berdasarkan mask hasil segmentasi
    object_mask = mask > 0

    # Memastikan mask memiliki area objek
    if not np.any(object_mask):
        raise ValueError("Mask segmentasi kosong.")

    # Mengubah format gambar BGR menjadi RGB dan HSV
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)

    # Mengambil piksel RGB dan HSV hanya pada area biji kopi
    rp = rgb[object_mask]
    hp = hsv[object_mask]

    # Menghitung histogram setiap kanal warna
    hist = {
        "R": np.histogram(rp[:, 0], bins=256, range=(0, 256))[0],
        "G": np.histogram(rp[:, 1], bins=256, range=(0, 256))[0],
        "B": np.histogram(rp[:, 2], bins=256, range=(0, 256))[0],
        "H": np.histogram(hp[:, 0], bins=180, range=(0, 180))[0],
        "S": np.histogram(hp[:, 1], bins=256, range=(0, 256))[0],
        "V": np.histogram(hp[:, 2], bins=256, range=(0, 256))[0],
    }

    # Normalisasi histogram setiap kanal menjadi 100%
    for channel in CHANNELS:
        total = hist[channel].sum()

        if total == 0:
            raise ValueError(f"Histogram {channel} kosong.")

        hist[channel] = hist[channel].astype(float) / total * 100.0

    return hist


# ==========================================================
# 3. PEMBAGIAN DATA REFERENSI DAN VALIDASI
# Data pada folder train dibagi menjadi:
# 80% data referensi dan 20% data validasi.
# ==========================================================

def split_files():

    """Pembagian stratified per kategori: 80% referensi, 20% validasi."""

    rng = random.Random(RANDOM_SEED)

    reference_files = {}
    validation_files = {}

    # Melakukan pembagian pada setiap kategori roasting
    for category in CATEGORIES:

        folder = TRAIN_DIR / category

        # Memastikan folder kategori tersedia
        if not folder.exists():
            raise FileNotFoundError(f"Folder kategori tidak ditemukan: {folder}")

        # Mengambil daftar file gambar
        files = sorted(
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
        )

        if len(files) < 2:
            raise ValueError(f"Data kategori {category} kurang dari 2 gambar.")

        # Mengacak urutan gambar
        shuffled = files.copy()
        rng.shuffle(shuffled)

        # Menghitung jumlah gambar untuk validasi
        validation_count = max(1, round(len(shuffled) * VALIDATION_RATIO))

        # Memisahkan data validasi dan referensi
        validation_files[category] = shuffled[:validation_count]
        reference_files[category] = shuffled[validation_count:]

    return reference_files, validation_files


# ==========================================================
# 4. MEMBANGUN HISTOGRAM REFERENSI
# Membentuk histogram acuan dari gambar-gambar referensi
# untuk masing-masing kategori roasting.
# ==========================================================

def build_references(reference_files):

    """Membentuk histogram referensi dari subset train-reference."""

    # Menyiapkan tempat penyimpanan histogram setiap kanal
    # untuk masing-masing kategori.
    sums = {
        channel: {
            category: None for category in CATEGORIES
        }
        for channel in CHANNELS
    }

    counts = {category: 0 for category in CATEGORIES}
    failures = []

    # Memproses gambar referensi berdasarkan kategori
    for category in CATEGORIES:

        print(f"\nMembangun referensi {category}: {len(reference_files[category])} gambar")

        for index, path in enumerate(reference_files[category], start=1):

            try:
                # Membaca gambar
                image = cv2.imread(str(path))

                if image is None:
                    raise ValueError("Gambar tidak dapat dibaca.")

                # Melakukan segmentasi V8
                seg = segmentasi_v8(image)

                # Mengambil histogram dari mask final
                hist = get_histograms(image, seg["mask_final"])

                # Mengumpulkan histogram berdasarkan kanal dan kategori
                for channel in CHANNELS:

                    if sums[channel][category] is None:
                        sums[channel][category] = hist[channel].copy()
                    else:
                        sums[channel][category] += hist[channel]

                counts[category] += 1

                # Menampilkan progres setiap 20 gambar
                # atau ketika mencapai gambar terakhir
                if index % 20 == 0 or index == len(reference_files[category]):
                    print(f"  {index}/{len(reference_files[category])}")

            except Exception as error:

                # Mencatat gambar yang gagal diproses
                failures.append({
                    "Nama File": path.name,
                    "Kategori": category,
                    "Tahap": "Referensi",
                    "Kesalahan": str(error)
                })

                print(f"  [GAGAL] {path.name}: {error}")

    # Membentuk histogram referensi akhir
    references = {channel: {} for channel in CHANNELS}

    for channel in CHANNELS:

        for category in CATEGORIES:

            if sums[channel][category] is None or counts[category] == 0:
                raise RuntimeError(
                    f"Tidak ada referensi berhasil untuk {category}, kanal {channel}."
                )

            # Menghitung rata-rata histogram antargambar
            average = sums[channel][category] / counts[category]

            # Menormalisasi histogram referensi menjadi 100%
            total = average.sum()
            references[channel][category] = average / total * 100.0

    return references, counts, failures


# ==========================================================
# 5. PERHITUNGAN KEMIRIPAN HISTOGRAM
# Membandingkan histogram gambar yang diuji dengan
# histogram referensi menggunakan Histogram Intersection.
# ==========================================================

def calculate_scores(input_hist, references):

    channel_scores = {}

    for category in CATEGORIES:

        channel_scores[category] = {

            # Histogram Intersection:
            # Menjumlahkan nilai minimum dari dua histogram
            # yang dibandingkan.
            channel: float(np.minimum(
                input_hist[channel],
                references[channel][category]
            ).sum())

            for channel in CHANNELS
        }

    scenario_scores = {}

    for category in CATEGORIES:

        # Menghitung rata-rata skor kanal RGB
        rgb_score = np.mean([
            channel_scores[category][channel] for channel in ["R", "G", "B"]
        ])

        # Menghitung rata-rata skor kanal HSV
        hsv_score = np.mean([
            channel_scores[category][channel] for channel in ["H", "S", "V"]
        ])

        # Menyimpan hasil RGB, HSV, dan gabungan keduanya
        scenario_scores[category] = {
            "RGB saja": float(rgb_score),
            "HSV saja": float(hsv_score),
            "Gabungan RGB-HSV 50:50": float((rgb_score + hsv_score) / 2)
        }

    return scenario_scores


# ==========================================================
# 6. MEMBUAT CONFUSION MATRIX
# Membandingkan kategori aktual dengan kategori prediksi.
# ==========================================================

def confusion_matrix(actual, predicted):

    return [
        [
            sum(1 for a, p in zip(actual, predicted)
                if a == real_category and p == predicted_category)
            for predicted_category in CATEGORIES
        ]
        for real_category in CATEGORIES
    ]


# ==========================================================
# 7. PROSES UTAMA VALIDASI RGB DAN HSV
# Menjalankan pembagian data, membangun referensi,
# menguji gambar, menghitung hasil, dan menyimpan laporan.
# ==========================================================

def main():

    # Memastikan folder train tersedia
    if not TRAIN_DIR.exists():
        raise FileNotFoundError(f"Folder train tidak ditemukan: {TRAIN_DIR}")

    print("=" * 65)
    print("VALIDASI METODE HISTOGRAM KOPILENS")
    print("=" * 65)

    print("Pembagian data: 80% referensi dan 20% validation dari folder train")
    print(f"Random seed: {RANDOM_SEED}")
    print("Folder test tidak digunakan pada eksperimen ini.")

    # Membagi dataset menjadi data referensi dan validasi
    reference_files, validation_files = split_files()

    # Menyimpan informasi jumlah data setiap kategori
    split_rows = []

    for category in CATEGORIES:

        split_rows.append({
            "Kategori": category,
            "Data Referensi": len(reference_files[category]),
            "Data Validation": len(validation_files[category])
        })

    # Menyimpan pembagian data ke CSV
    pd.DataFrame(split_rows).to_csv(
        OUTPUT_DIR / "pembagian_data_validasi.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Membentuk histogram referensi
    references, reference_counts, failures = build_references(reference_files)

    records = []
    actual_labels = []

    # Menyiapkan tempat menyimpan hasil prediksi
    predictions = {
        "RGB saja": [],
        "HSV saja": [],
        "Gabungan RGB-HSV 50:50": []
    }

    # ======================================================
    # 8. PENGUJIAN GAMBAR VALIDASI
    # Setiap gambar diuji menggunakan RGB, HSV,
    # dan gabungan RGB-HSV.
    # ======================================================

    for category in CATEGORIES:

        files = validation_files[category]

        print(f"\nValidasi {category}: {len(files)} gambar")

        for index, path in enumerate(files, start=1):

            try:
                # Membaca gambar validasi
                image = cv2.imread(str(path))

                if image is None:
                    raise ValueError("Gambar tidak dapat dibaca.")

                # Melakukan segmentasi V8
                seg = segmentasi_v8(image)

                # Mengambil histogram RGB dan HSV dari mask final
                input_hist = get_histograms(image, seg["mask_final"])

                # Menghitung skor kemiripan terhadap histogram referensi
                scores = calculate_scores(input_hist, references)

                # Menyimpan nama gambar dan kategori sebenarnya
                row = {
                    "Nama File": path.name,
                    "Kategori Aktual": category
                }

                # Menguji setiap skenario metode
                for scenario in predictions:

                    # Mengambil skor setiap kategori
                    category_scores = {
                        c: scores[c][scenario] for c in CATEGORIES
                    }

                    # Memilih kategori dengan skor tertinggi
                    predicted = max(category_scores, key=category_scores.get)

                    # Menyimpan hasil prediksi
                    predictions[scenario].append(predicted)

                    row[f"Prediksi - {scenario}"] = predicted

                    row[f"Skor Tertinggi - {scenario} (%)"] = round(
                        category_scores[predicted], 2
                    )

                # Menyimpan kategori aktual dan hasil pengujian
                actual_labels.append(category)
                records.append(row)

                # Menampilkan progres setiap 10 gambar
                # atau ketika mencapai gambar terakhir
                if index % 10 == 0 or index == len(files):
                    print(f"  {index}/{len(files)}")

            except Exception as error:

                # Mencatat gambar yang gagal diproses
                failures.append({
                    "Nama File": path.name,
                    "Kategori": category,
                    "Tahap": "Validation",
                    "Kesalahan": str(error)
                })

                print(f"  [GAGAL] {path.name}: {error}")

    # Memastikan ada gambar yang berhasil diuji
    if not records:
        raise RuntimeError("Tidak ada gambar validation yang berhasil diproses.")

    # Menyimpan seluruh hasil prediksi ke CSV
    results = pd.DataFrame(records)

    results.to_csv(
        OUTPUT_DIR / "hasil_prediksi_validation.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # ======================================================
    # 9. PERHITUNGAN HASIL VALIDASI
    # Membandingkan prediksi dengan label aktual untuk
    # mendapatkan jumlah benar, salah, dan persentase.
    # ======================================================

    summary = []

    for scenario, predicted in predictions.items():

        # Menghitung jumlah prediksi yang benar
        correct = sum(
            1 for actual, prediction in zip(actual_labels, predicted)
            if actual == prediction
        )

        # Menghitung jumlah gambar yang berhasil diproses
        total = len(actual_labels)

        # Menghitung hasil prediksi benar, salah, dan persentase
        summary.append({
            "Metode": scenario,
            "Jumlah Data Berhasil": total,
            "Prediksi Benar": correct,
            "Prediksi Salah": total - correct,
            "Akurasi Validation (%)": round(correct / total * 100, 2)
        })

        # Membuat confusion matrix
        matrix = confusion_matrix(actual_labels, predicted)

        matrix_df = pd.DataFrame(
            matrix,
            index=[f"Aktual {c}" for c in CATEGORIES],
            columns=[f"Prediksi {c}" for c in CATEGORIES]
        )

        # Menyimpan confusion matrix setiap metode
        safe = scenario.lower().replace(" ", "_").replace("-", "_")

        matrix_df.to_csv(
            OUTPUT_DIR / f"confusion_matrix_{safe}.csv",
            encoding="utf-8-sig"
        )

    # Mengubah ringkasan hasil menjadi DataFrame
    summary_df = pd.DataFrame(summary)

    # Menyimpan ringkasan hasil validasi
    summary_df.to_csv(
        OUTPUT_DIR / "ringkasan_validasi_metode.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Menyimpan daftar gambar yang gagal diproses jika ada
    if failures:

        pd.DataFrame(failures).to_csv(
            OUTPUT_DIR / "gambar_gagal_diproses.csv",
            index=False,
            encoding="utf-8-sig"
        )

    # ======================================================
    # 10. MENAMPILKAN HASIL AKHIR
    # Menampilkan jumlah referensi, ringkasan akurasi,
    # dan lokasi penyimpanan hasil eksperimen.
    # ======================================================

    print("\n" + "=" * 65)
    print("HASIL VALIDASI")
    print("=" * 65)

    print("Jumlah data referensi berhasil per kategori:")

    for category in CATEGORIES:
        print(f"  {category}: {reference_counts[category]}")

    print("\nRingkasan akurasi:")
    print(summary_df.to_string(index=False))

    print(f"\nGambar gagal diproses: {len(failures)}")
    print(f"Hasil tersimpan di: {OUTPUT_DIR}")

    print("\nKeputusan metode ditentukan berdasarkan validation set.")
    print("Dataset test belum digunakan dalam eksperimen ini.")


# Menjalankan fungsi utama ketika program dieksekusi
if __name__ == "__main__":
    main()