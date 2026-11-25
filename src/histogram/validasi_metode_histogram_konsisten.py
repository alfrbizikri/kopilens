import sys
from pathlib import Path
import random

import cv2
import numpy as np
import pandas as pd

# ==========================================================
# VALIDASI KONSISTEN DENGAN PIPELINE REFERENSI KOPILENS
# ==========================================================
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

TRAIN_DIR = BASE_DIR / "dataset" / "archive" / "train"
OUTPUT_DIR = BASE_DIR / "experiments" / "validasi_metode_konsisten"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CATEGORIES = ["Green", "Light", "Medium", "Dark"]
CHANNELS = ["R", "G", "B", "H", "S", "V"]
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}
VALIDATION_RATIO = 0.20
RANDOM_SEED = 42

from src.segmentation.segmentasi_v8 import segmentasi_v8


def get_histograms(image_bgr, mask, normalize=True):
    """Histogram objek; normalize=False menghasilkan frekuensi mentah."""
    object_mask = mask > 0
    if not np.any(object_mask):
        raise ValueError("Mask segmentasi kosong.")

    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    rp = rgb[object_mask]
    hp = hsv[object_mask]

    hist = {
        "R": np.histogram(rp[:, 0], bins=256, range=(0, 256))[0].astype(float),
        "G": np.histogram(rp[:, 1], bins=256, range=(0, 256))[0].astype(float),
        "B": np.histogram(rp[:, 2], bins=256, range=(0, 256))[0].astype(float),
        "H": np.histogram(hp[:, 0], bins=180, range=(0, 180))[0].astype(float),
        "S": np.histogram(hp[:, 1], bins=256, range=(0, 256))[0].astype(float),
        "V": np.histogram(hp[:, 2], bins=256, range=(0, 256))[0].astype(float),
    }

    if normalize:
        for channel in CHANNELS:
            total = hist[channel].sum()
            if total <= 0:
                raise ValueError(f"Histogram {channel} kosong.")
            hist[channel] = hist[channel] / total * 100.0

    return hist


def split_files():
    """Stratified split 80:20 dari folder train; seed tetap 42."""
    rng = random.Random(RANDOM_SEED)
    reference_files, validation_files = {}, {}

    for category in CATEGORIES:
        folder = TRAIN_DIR / category
        if not folder.exists():
            raise FileNotFoundError(f"Folder kategori tidak ditemukan: {folder}")

        files = sorted(
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
        )
        if len(files) < 2:
            raise ValueError(f"Data kategori {category} kurang dari 2 gambar.")

        shuffled = files.copy()
        rng.shuffle(shuffled)
        n_validation = max(1, round(len(shuffled) * VALIDATION_RATIO))
        validation_files[category] = shuffled[:n_validation]
        reference_files[category] = shuffled[n_validation:]

    return reference_files, validation_files


def build_references(reference_files):
    """
    Meniru pipeline referensi KopiLens:
    1) histogram frekuensi mentah per gambar,
    2) rata-rata frekuensi mentah per kategori,
    3) normalisasi total histogram kategori menjadi 100%.
    """
    sums = {ch: {cat: None for cat in CATEGORIES} for ch in CHANNELS}
    counts = {cat: 0 for cat in CATEGORIES}
    failures = []

    for category in CATEGORIES:
        paths = reference_files[category]
        print(f"\nMembangun referensi {category}: {len(paths)} gambar")
        for i, path in enumerate(paths, start=1):
            try:
                image = cv2.imread(str(path))
                if image is None:
                    raise ValueError("Gambar tidak dapat dibaca.")
                seg = segmentasi_v8(image)
                hist = get_histograms(image, seg["mask_final"], normalize=False)

                for channel in CHANNELS:
                    if sums[channel][category] is None:
                        sums[channel][category] = hist[channel].copy()
                    else:
                        sums[channel][category] += hist[channel]
                counts[category] += 1

                if i % 20 == 0 or i == len(paths):
                    print(f"  {i}/{len(paths)}")

            except Exception as exc:
                failures.append({
                    "Nama File": path.name,
                    "Kategori": category,
                    "Tahap": "Referensi",
                    "Kesalahan": str(exc)
                })
                print(f"  [GAGAL] {path.name}: {exc}")

    references = {ch: {} for ch in CHANNELS}
    for channel in CHANNELS:
        for category in CATEGORIES:
            if sums[channel][category] is None or counts[category] == 0:
                raise RuntimeError(f"Tidak ada referensi berhasil: {category}/{channel}")

            average_raw = sums[channel][category] / counts[category]
            total = average_raw.sum()
            if total <= 0:
                raise RuntimeError(f"Histogram referensi kosong: {category}/{channel}")
            references[channel][category] = average_raw / total * 100.0

    return references, counts, failures


def calculate_scores(input_hist, references):
    scores = {}
    for category in CATEGORIES:
        channel_scores = {
            ch: float(np.minimum(input_hist[ch], references[ch][category]).sum())
            for ch in CHANNELS
        }
        rgb_score = float(np.mean([channel_scores[ch] for ch in ["R", "G", "B"]]))
        hsv_score = float(np.mean([channel_scores[ch] for ch in ["H", "S", "V"]]))
        scores[category] = {
            "RGB saja": rgb_score,
            "HSV saja": hsv_score,
            "Gabungan RGB-HSV 50:50": (rgb_score + hsv_score) / 2
        }
    return scores


def make_confusion(actual, predicted):
    return [
        [
            sum(1 for a, p in zip(actual, predicted)
                if a == real and p == pred)
            for pred in CATEGORIES
        ]
        for real in CATEGORIES
    ]


def main():
    if not TRAIN_DIR.exists():
        raise FileNotFoundError(f"Folder train tidak ditemukan: {TRAIN_DIR}")

    print("=" * 68)
    print("VALIDASI METODE HISTOGRAM - PIPELINE REFERENSI KONSISTEN")
    print("=" * 68)
    print("Data: folder train, split 80% referensi dan 20% validation")
    print(f"Random seed: {RANDOM_SEED}")
    print("Folder test tidak digunakan.")

    ref_files, val_files = split_files()

    split_rows = [{
        "Kategori": cat,
        "Data Referensi Direncanakan": len(ref_files[cat]),
        "Data Validation Direncanakan": len(val_files[cat])
    } for cat in CATEGORIES]
    pd.DataFrame(split_rows).to_csv(
        OUTPUT_DIR / "pembagian_data_validasi.csv",
        index=False, encoding="utf-8-sig"
    )

    references, ref_counts, failures = build_references(ref_files)

    records, actual_labels = [], []
    predictions = {
        "RGB saja": [],
        "HSV saja": [],
        "Gabungan RGB-HSV 50:50": []
    }

    for category in CATEGORIES:
        paths = val_files[category]
        print(f"\nValidasi {category}: {len(paths)} gambar")
        for i, path in enumerate(paths, start=1):
            try:
                image = cv2.imread(str(path))
                if image is None:
                    raise ValueError("Gambar tidak dapat dibaca.")
                seg = segmentasi_v8(image)
                input_hist = get_histograms(image, seg["mask_final"], normalize=True)
                scores = calculate_scores(input_hist, references)

                row = {"Nama File": path.name, "Kategori Aktual": category}
                for method in predictions:
                    category_scores = {cat: scores[cat][method] for cat in CATEGORIES}
                    predicted = max(category_scores, key=category_scores.get)
                    predictions[method].append(predicted)
                    row[f"Prediksi - {method}"] = predicted
                    row[f"Skor Tertinggi - {method} (%)"] = round(
                        category_scores[predicted], 2
                    )

                actual_labels.append(category)
                records.append(row)

                if i % 10 == 0 or i == len(paths):
                    print(f"  {i}/{len(paths)}")
            except Exception as exc:
                failures.append({
                    "Nama File": path.name,
                    "Kategori": category,
                    "Tahap": "Validation",
                    "Kesalahan": str(exc)
                })
                print(f"  [GAGAL] {path.name}: {exc}")

    if not records:
        raise RuntimeError("Tidak ada citra validation yang berhasil diproses.")

    pd.DataFrame(records).to_csv(
        OUTPUT_DIR / "hasil_prediksi_validation.csv",
        index=False, encoding="utf-8-sig"
    )

    summary = []
    for method, predicted in predictions.items():
        total = len(actual_labels)
        correct = sum(a == p for a, p in zip(actual_labels, predicted))
        summary.append({
            "Metode": method,
            "Jumlah Data Berhasil": total,
            "Prediksi Benar": correct,
            "Prediksi Salah": total - correct,
            "Akurasi Validation (%)": round(correct / total * 100, 2)
        })

        matrix = make_confusion(actual_labels, predicted)
        pd.DataFrame(
            matrix,
            index=[f"Aktual {cat}" for cat in CATEGORIES],
            columns=[f"Prediksi {cat}" for cat in CATEGORIES]
        ).to_csv(
            OUTPUT_DIR / f"confusion_matrix_{method.lower().replace(' ', '_').replace('-', '_')}.csv",
            encoding="utf-8-sig"
        )

    pd.DataFrame(summary).to_csv(
        OUTPUT_DIR / "ringkasan_validasi_metode.csv",
        index=False, encoding="utf-8-sig"
    )

    print("\nJumlah referensi yang berhasil diproses:")
    for cat in CATEGORIES:
        print(f"  {cat}: {ref_counts[cat]}")
    print("\nRingkasan hasil:")
    print(pd.DataFrame(summary).to_string(index=False))
    print(f"\nCitra gagal diproses: {len(failures)}")
    if failures:
        pd.DataFrame(failures).to_csv(
            OUTPUT_DIR / "gambar_gagal_diproses.csv",
            index=False, encoding="utf-8-sig"
        )
    print(f"\nHasil tersimpan di: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
