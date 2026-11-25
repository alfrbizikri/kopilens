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
REFERENCE_DIR = BASE_DIR / "experiments" / "hasil_normalisasi_histogram"
OUTPUT_DIR = BASE_DIR / "experiments" / "eksperimen_pembobotan"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CATEGORIES = ["Green", "Light", "Medium", "Dark"]
CHANNELS = ["R", "G", "B", "H", "S", "V"]

from src.segmentation.segmentasi_v8 import segmentasi_v8


def load_references():
    refs = {}
    for ch in CHANNELS:
        path = REFERENCE_DIR / f"normalisasi_histogram_{ch}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Referensi tidak ditemukan: {path}")
        df = pd.read_csv(path)
        missing = [c for c in CATEGORIES if c not in df.columns]
        if missing:
            raise ValueError(f"Kolom {missing} tidak ada pada {path.name}")
        refs[ch] = {
            cat: df[cat].to_numpy(dtype=float)
            for cat in CATEGORIES
        }
    return refs


def get_input_histograms(image_bgr, mask):
    object_mask = mask > 0
    if not np.any(object_mask):
        raise ValueError("Mask segmentasi kosong.")

    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    rgb_pixels = rgb[object_mask]
    hsv_pixels = hsv[object_mask]

    hist = {
        "R": np.histogram(rgb_pixels[:, 0], bins=256, range=(0, 256))[0],
        "G": np.histogram(rgb_pixels[:, 1], bins=256, range=(0, 256))[0],
        "B": np.histogram(rgb_pixels[:, 2], bins=256, range=(0, 256))[0],
        "H": np.histogram(hsv_pixels[:, 0], bins=180, range=(0, 180))[0],
        "S": np.histogram(hsv_pixels[:, 1], bins=256, range=(0, 256))[0],
        "V": np.histogram(hsv_pixels[:, 2], bins=256, range=(0, 256))[0],
    }

    for ch in hist:
        total = hist[ch].sum()
        if total == 0:
            raise ValueError(f"Histogram kanal {ch} kosong.")
        hist[ch] = hist[ch].astype(float) / total * 100.0
    return hist


def intersection(a, b):
    if len(a) != len(b):
        raise ValueError("Panjang histogram input dan referensi tidak sama.")
    return float(np.minimum(a, b).sum())


def channel_scores(input_hist, refs):
    scores = {}
    for category in CATEGORIES:
        scores[category] = {
            ch: intersection(input_hist[ch], refs[ch][category])
            for ch in CHANNELS
        }
    return scores


def score_scenarios(scores):
    """Skor per skenario untuk tiap kategori."""
    output = {}
    for category in CATEGORIES:
        rgb = np.mean([scores[category][ch] for ch in ["R", "G", "B"]])
        hsv = np.mean([scores[category][ch] for ch in ["H", "S", "V"]])
        equal = (rgb + hsv) / 2

        # Dua skenario bobot tetap hanya untuk eksplorasi awal.
        # Bobot ini bukan hasil optimasi dan tidak boleh langsung
        # dinyatakan sebagai metode final.
        rgb_heavy = 0.60 * rgb + 0.40 * hsv
        hsv_heavy = 0.40 * rgb + 0.60 * hsv

        output[category] = {
            "RGB saja": rgb,
            "HSV saja": hsv,
            "Gabungan sama rata": equal,
            "RGB 60% - HSV 40%": rgb_heavy,
            "RGB 40% - HSV 60%": hsv_heavy,
        }
    return output


def main():
    if not TEST_DIR.exists():
        raise FileNotFoundError(f"Folder test tidak ditemukan: {TEST_DIR}")

    refs = load_references()
    records = []
    failures = []

    scenarios = [
        "RGB saja",
        "HSV saja",
        "Gabungan sama rata",
        "RGB 60% - HSV 40%",
        "RGB 40% - HSV 60%",
    ]

    for actual in CATEGORIES:
        folder = TEST_DIR / actual
        if not folder.exists():
            raise FileNotFoundError(f"Folder kategori tidak ditemukan: {folder}")

        files = sorted([
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in
            [".png", ".jpg", ".jpeg", ".bmp"]
        ])

        print(f"\nKategori {actual}: {len(files)} gambar")

        for idx, path in enumerate(files, start=1):
            try:
                image = cv2.imread(str(path))
                if image is None:
                    raise ValueError("Gambar tidak dapat dibaca.")

                segmentation = segmentasi_v8(image)
                hist = get_input_histograms(image, segmentation["mask_final"])
                raw_scores = channel_scores(hist, refs)
                scenario_scores = score_scenarios(raw_scores)

                record = {
                    "Nama File": path.name,
                    "Kategori Aktual": actual
                }

                for scenario in scenarios:
                    category_values = {
                        cat: scenario_scores[cat][scenario]
                        for cat in CATEGORIES
                    }
                    predicted = max(category_values, key=category_values.get)
                    record[f"Prediksi - {scenario}"] = predicted
                    record[f"Skor - {scenario} (%)"] = round(
                        category_values[predicted], 2
                    )

                records.append(record)

                if idx % 10 == 0 or idx == len(files):
                    print(f"  Progres: {idx}/{len(files)}")

            except Exception as error:
                failures.append({
                    "Nama File": path.name,
                    "Kategori Aktual": actual,
                    "Kesalahan": str(error)
                })
                print(f"  [GAGAL] {path.name}: {error}")

    if not records:
        raise RuntimeError("Tidak ada gambar yang berhasil dievaluasi.")

    result = pd.DataFrame(records)
    result.to_csv(
        OUTPUT_DIR / "hasil_perbandingan_skenario.csv",
        index=False,
        encoding="utf-8-sig"
    )

    summary = []
    for scenario in scenarios:
        pred_col = f"Prediksi - {scenario}"
        correct = int((result["Kategori Aktual"] == result[pred_col]).sum())
        total = len(result)
        summary.append({
            "Skenario": scenario,
            "Jumlah Data": total,
            "Prediksi Benar": correct,
            "Prediksi Salah": total - correct,
            "Akurasi (%)": round(correct / total * 100, 2)
        })

    summary_df = pd.DataFrame(summary)
    summary_df.to_csv(
        OUTPUT_DIR / "ringkasan_akurasi_skenario.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Confusion matrix untuk setiap skenario.
    for scenario in scenarios:
        pred_col = f"Prediksi - {scenario}"
        matrix = []
        for actual in CATEGORIES:
            matrix.append([
                int(((result["Kategori Aktual"] == actual) &
                     (result[pred_col] == predicted)).sum())
                for predicted in CATEGORIES
            ])

        matrix_df = pd.DataFrame(
            matrix,
            index=[f"Aktual {c}" for c in CATEGORIES],
            columns=[f"Prediksi {c}" for c in CATEGORIES]
        )
        safe = (
            scenario.lower()
            .replace(" ", "_")
            .replace("%", "persen")
            .replace("-", "_")
        )
        matrix_df.to_csv(
            OUTPUT_DIR / f"confusion_matrix_{safe}.csv",
            encoding="utf-8-sig"
        )

    if failures:
        pd.DataFrame(failures).to_csv(
            OUTPUT_DIR / "gambar_gagal_diproses.csv",
            index=False,
            encoding="utf-8-sig"
        )

    print("\n" + "=" * 65)
    print("PERBANDINGAN SKENARIO SELESAI")
    print("=" * 65)
    print(f"Data berhasil diuji: {len(result)}")
    print(f"Data gagal diproses: {len(failures)}")
    print(summary_df.to_string(index=False))
    print(f"\nSemua hasil tersimpan di:\n{OUTPUT_DIR}")
    print(
        "\nCATATAN METODOLOGI:\n"
        "- Skenario bobot 60:40 hanya eksperimen eksploratif.\n"
        "- Bobot belum dioptimasi atau divalidasi.\n"
        "- Dataset test sudah pernah dipakai untuk evaluasi baseline.\n"
        "- Jangan memilih bobot final hanya berdasarkan hasil test ini.\n"
        "- Untuk evaluasi final yang independen, tentukan bobot memakai "
        "validation set lalu uji sekali pada test set yang belum disentuh."
    )


if __name__ == "__main__":
    main()
