import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

TEST_DIR = BASE_DIR / "dataset" / "archive" / "test"
PREDICTION_FILE = BASE_DIR / "experiments" / "hasil_evaluasi" / "hasil_prediksi_test.csv"
REFERENCE_DIR = BASE_DIR / "experiments" / "hasil_normalisasi_histogram"
OUTPUT_DIR = BASE_DIR / "experiments" / "analisis_skor_per_kanal"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHANNELS = ["R", "G", "B", "H", "S", "V"]
CATEGORIES = ["Green", "Light", "Medium", "Dark"]

from src.segmentation.segmentasi_v8 import segmentasi_v8


def load_references():
    references = {}
    for channel in CHANNELS:
        path = REFERENCE_DIR / f"normalisasi_histogram_{channel}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Referensi tidak ditemukan: {path}")

        df = pd.read_csv(path)
        missing = [c for c in CATEGORIES if c not in df.columns]
        if missing:
            raise ValueError(
                f"Kolom kategori {missing} tidak ditemukan pada {path.name}"
            )

        references[channel] = {
            category: df[category].to_numpy(dtype=float)
            for category in CATEGORIES
        }
    return references


def calculate_input_histograms(image_bgr, mask):
    object_mask = mask > 0
    if not np.any(object_mask):
        raise ValueError("Mask segmentasi kosong.")

    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)

    rgb_pixels = rgb[object_mask]
    hsv_pixels = hsv[object_mask]

    histograms = {
        "R": np.histogram(rgb_pixels[:, 0], bins=256, range=(0, 256))[0],
        "G": np.histogram(rgb_pixels[:, 1], bins=256, range=(0, 256))[0],
        "B": np.histogram(rgb_pixels[:, 2], bins=256, range=(0, 256))[0],
        "H": np.histogram(hsv_pixels[:, 0], bins=180, range=(0, 180))[0],
        "S": np.histogram(hsv_pixels[:, 1], bins=256, range=(0, 256))[0],
        "V": np.histogram(hsv_pixels[:, 2], bins=256, range=(0, 256))[0],
    }

    for channel, histogram in histograms.items():
        total = histogram.sum()
        if total == 0:
            raise ValueError(f"Histogram kanal {channel} kosong.")
        histograms[channel] = histogram.astype(float) / total * 100.0

    return histograms


def intersection_score(input_histogram, reference_histogram):
    if len(input_histogram) != len(reference_histogram):
        raise ValueError(
            "Jumlah bin histogram gambar dan referensi tidak sama."
        )
    return float(np.minimum(input_histogram, reference_histogram).sum())


def find_test_image(category, filename):
    direct = TEST_DIR / category / filename
    if direct.exists():
        return direct
    matches = list((TEST_DIR / category).rglob(filename))
    return matches[0] if matches else None


def main():
    if not PREDICTION_FILE.exists():
        raise FileNotFoundError(f"File prediksi tidak ditemukan: {PREDICTION_FILE}")
    if not TEST_DIR.exists():
        raise FileNotFoundError(f"Folder test tidak ditemukan: {TEST_DIR}")

    references = load_references()
    predictions = pd.read_csv(PREDICTION_FILE)

    required = {"Nama File", "Kategori Aktual", "Kategori Prediksi"}
    if not required.issubset(predictions.columns):
        raise ValueError("Kolom wajib tidak lengkap pada hasil_prediksi_test.csv")

    errors = predictions[
        predictions["Kategori Aktual"] != predictions["Kategori Prediksi"]
    ].copy()

    if errors.empty:
        print("Tidak ada gambar yang salah diprediksi.")
        return

    rows = []
    failures = []

    print(f"Menganalisis skor per kanal untuk {len(errors)} gambar salah prediksi.\n")

    for number, (_, row) in enumerate(errors.iterrows(), start=1):
        filename = str(row["Nama File"])
        actual = str(row["Kategori Aktual"])
        predicted = str(row["Kategori Prediksi"])

        image_path = find_test_image(actual, filename)
        if image_path is None:
            failures.append({
                "Nama File": filename,
                "Kategori Aktual": actual,
                "Kategori Prediksi": predicted,
                "Kesalahan": "File gambar tidak ditemukan"
            })
            print(f"[GAGAL] {filename}: file tidak ditemukan")
            continue

        try:
            image_bgr = cv2.imread(str(image_path))
            if image_bgr is None:
                raise ValueError("Gambar tidak dapat dibaca oleh OpenCV.")

            segmentation = segmentasi_v8(image_bgr)
            input_histograms = calculate_input_histograms(
                image_bgr, segmentation["mask_final"]
            )

            output = {
                "Nama File": filename,
                "Kategori Aktual": actual,
                "Kategori Prediksi": predicted
            }

            actual_scores = []
            predicted_scores = []

            for channel in CHANNELS:
                score_actual = intersection_score(
                    input_histograms[channel],
                    references[channel][actual]
                )
                score_predicted = intersection_score(
                    input_histograms[channel],
                    references[channel][predicted]
                )

                output[f"{channel} - Aktual (%)"] = round(score_actual, 2)
                output[f"{channel} - Prediksi (%)"] = round(score_predicted, 2)
                output[f"{channel} - Selisih (Prediksi-Aktual)"] = round(
                    score_predicted - score_actual, 2
                )

                actual_scores.append(score_actual)
                predicted_scores.append(score_predicted)

            output["Rata-rata Aktual (%)"] = round(float(np.mean(actual_scores)), 2)
            output["Rata-rata Prediksi (%)"] = round(float(np.mean(predicted_scores)), 2)
            output["Selisih Rata-rata"] = round(
                float(np.mean(predicted_scores) - np.mean(actual_scores)), 2
            )
            rows.append(output)
            print(f"[{number}/{len(errors)}] Selesai: {filename}")

        except Exception as error:
            failures.append({
                "Nama File": filename,
                "Kategori Aktual": actual,
                "Kategori Prediksi": predicted,
                "Kesalahan": str(error)
            })
            print(f"[GAGAL] {filename}: {error}")

    if not rows:
        raise RuntimeError("Tidak ada gambar salah prediksi yang berhasil dianalisis.")

    result_df = pd.DataFrame(rows)
    result_path = OUTPUT_DIR / "skor_per_kanal_21_kesalahan.csv"
    result_df.to_csv(result_path, index=False, encoding="utf-8-sig")

    # Ringkasan: seberapa sering kanal lebih mirip kategori prediksi
    # daripada kategori aktual pada kumpulan gambar yang salah.
    summary_rows = []
    for channel in CHANNELS:
        actual_col = f"{channel} - Aktual (%)"
        predicted_col = f"{channel} - Prediksi (%)"
        delta_col = f"{channel} - Selisih (Prediksi-Aktual)"
        deltas = result_df[delta_col]

        summary_rows.append({
            "Kanal": channel,
            "Rata-rata skor ke kategori aktual (%)": round(
                result_df[actual_col].mean(), 2
            ),
            "Rata-rata skor ke kategori prediksi (%)": round(
                result_df[predicted_col].mean(), 2
            ),
            "Rata-rata selisih (prediksi-aktual)": round(deltas.mean(), 2),
            "Jumlah gambar lebih mirip prediksi": int((deltas > 0).sum()),
            "Jumlah gambar lebih mirip aktual": int((deltas < 0).sum()),
            "Jumlah skor sama": int((deltas == 0).sum())
        })

    summary_df = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / "ringkasan_pengaruh_kanal.csv"
    summary_df.to_csv(summary_path, index=False, encoding="utf-8-sig")

    if failures:
        pd.DataFrame(failures).to_csv(
            OUTPUT_DIR / "gambar_gagal_dianalisis.csv",
            index=False,
            encoding="utf-8-sig"
        )

    print("\n" + "=" * 65)
    print("ANALISIS SKOR PER KANAL SELESAI")
    print("=" * 65)
    print(f"Gambar berhasil dianalisis: {len(rows)}")
    print(f"Gambar gagal dianalisis   : {len(failures)}")
    print("\nRingkasan per kanal:")
    print(summary_df.to_string(index=False))
    print(f"\nHasil tersimpan di: {OUTPUT_DIR}")
    print(f"- {result_path.name}")
    print(f"- {summary_path.name}")
    if failures:
        print("- gambar_gagal_dianalisis.csv")
    print(
        "\nCatatan: analisis ini hanya untuk 21 gambar yang salah diprediksi. "
        "Skor merupakan kemiripan Histogram Intersection, bukan probabilitas."
    )


if __name__ == "__main__":
    main()
