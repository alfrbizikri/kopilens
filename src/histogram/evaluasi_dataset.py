import sys
from pathlib import Path
import cv2
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================================
# KONFIGURASI FOLDER
# ==========================================================
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

TEST_DIR = BASE_DIR / "dataset" / "archive" / "test"
OUTPUT_DIR = BASE_DIR / "experiments" / "hasil_evaluasi"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

KATEGORI = ["Green", "Light", "Medium", "Dark"]

# ==========================================================
# IMPORT MODUL KOPILENS
# ==========================================================
from src.segmentation.segmentasi_v8 import segmentasi_v8
from src.histogram.perbandingan_kemiripan import bandingkan_kemiripan


def hitung_metrik(y_true, y_pred, labels):
    """Menghitung confusion matrix dan metrik tanpa library tambahan."""
    matrix = []
    for aktual in labels:
        row = []
        for prediksi in labels:
            row.append(sum(
                1 for a, p in zip(y_true, y_pred)
                if a == aktual and p == prediksi
            ))
        matrix.append(row)

    total = len(y_true)
    benar = sum(1 for a, p in zip(y_true, y_pred) if a == p)
    akurasi = (benar / total * 100) if total else 0.0

    laporan = []
    for i, label in enumerate(labels):
        tp = matrix[i][i]
        fp = sum(matrix[r][i] for r in range(len(labels)) if r != i)
        fn = sum(matrix[i][c] for c in range(len(labels)) if c != i)

        precision = tp / (tp + fp) * 100 if (tp + fp) else 0.0
        recall = tp / (tp + fn) * 100 if (tp + fn) else 0.0
        f1 = (
            2 * precision * recall / (precision + recall)
            if (precision + recall) else 0.0
        )

        laporan.append({
            "Kategori": label,
            "Precision (%)": round(precision, 2),
            "Recall (%)": round(recall, 2),
            "F1-Score (%)": round(f1, 2),
            "Jumlah Data": sum(matrix[i])
        })

    return matrix, akurasi, laporan, benar


def main():
    print("=" * 60)
    print("EVALUASI DATASET KOPILENS")
    print("=" * 60)
    print(f"Folder test: {TEST_DIR}")
    print(f"Folder hasil: {OUTPUT_DIR}")
    print()

    if not TEST_DIR.exists():
        raise FileNotFoundError(
            f"Folder test tidak ditemukan: {TEST_DIR}"
        )

    # Pastikan keenam histogram referensi tersedia sebelum evaluasi.
    reference_dir = BASE_DIR / "experiments" / "hasil_normalisasi_histogram"
    required_files = [
        reference_dir / f"normalisasi_histogram_{channel}.csv"
        for channel in ["R", "G", "B", "H", "S", "V"]
    ]
    missing = [str(path) for path in required_files if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "File histogram referensi berikut tidak ditemukan:\n"
            + "\n".join(missing)
        )

    records = []
    y_true = []
    y_pred = []
    gagal = []

    for kategori in KATEGORI:
        folder_kategori = TEST_DIR / kategori
        if not folder_kategori.exists():
            print(f"[PERINGATAN] Folder kategori tidak ditemukan: {folder_kategori}")
            continue

        files = sorted([
            p for p in folder_kategori.iterdir()
            if p.is_file() and p.suffix.lower() in
            [".png", ".jpg", ".jpeg", ".bmp"]
        ])

        print(f"\nMemproses kategori {kategori}: {len(files)} gambar")

        for nomor, image_path in enumerate(files, start=1):
            try:
                image_bgr = cv2.imread(str(image_path))
                if image_bgr is None:
                    raise ValueError("Gambar tidak dapat dibaca")

                hasil_segmentasi = segmentasi_v8(image_bgr)
                hasil_perbandingan = bandingkan_kemiripan(
                    image_bgr,
                    hasil_segmentasi["mask_final"]
                )

                prediksi = hasil_perbandingan["kategori_terdekat"]
                skor_tertinggi = float(hasil_perbandingan["skor_tertinggi"])

                # Ambil skor gabungan untuk setiap kategori.
                skor = hasil_perbandingan["hasil"]
                record = {
                    "Nama File": image_path.name,
                    "Kategori Aktual": kategori,
                    "Kategori Prediksi": prediksi,
                    "Skor Tertinggi (%)": round(skor_tertinggi, 2),
                }

                for label in KATEGORI:
                    record[f"Skor {label} (%)"] = round(
                        float(skor[label]["Gabungan"]), 2
                    )

                records.append(record)
                y_true.append(kategori)
                y_pred.append(prediksi)

                if nomor % 10 == 0 or nomor == len(files):
                    print(f"  Progres: {nomor}/{len(files)}")

            except Exception as error:
                gagal.append({
                    "Nama File": image_path.name,
                    "Kategori Aktual": kategori,
                    "Kesalahan": str(error)
                })
                print(f"  [GAGAL] {image_path.name}: {error}")

    if not records:
        raise RuntimeError(
            "Tidak ada gambar yang berhasil dievaluasi. "
            "Periksa folder test dan modul yang digunakan."
        )

    # Simpan detail hasil prediksi.
    df_hasil = pd.DataFrame(records)
    hasil_csv = OUTPUT_DIR / "hasil_prediksi_test.csv"
    df_hasil.to_csv(hasil_csv, index=False, encoding="utf-8-sig")

    # Hitung metrik berdasarkan gambar yang berhasil diproses.
    labels_terpakai = [label for label in KATEGORI if label in y_true]
    matrix, akurasi, laporan, benar = hitung_metrik(
        y_true, y_pred, labels_terpakai
    )

    df_laporan = pd.DataFrame(laporan)
    laporan_csv = OUTPUT_DIR / "laporan_metrik.csv"
    df_laporan.to_csv(laporan_csv, index=False, encoding="utf-8-sig")

    # Simpan confusion matrix sebagai CSV.
    df_matrix = pd.DataFrame(
        matrix,
        index=[f"Aktual {x}" for x in labels_terpakai],
        columns=[f"Prediksi {x}" for x in labels_terpakai]
    )
    matrix_csv = OUTPUT_DIR / "confusion_matrix.csv"
    df_matrix.to_csv(matrix_csv, encoding="utf-8-sig")

    # Visualisasi confusion matrix.
    fig, ax = plt.subplots(figsize=(8, 6))
    image = ax.imshow(matrix, interpolation="nearest")
    ax.set_title("Confusion Matrix KopiLens")
    fig.colorbar(image, ax=ax, label="Jumlah Gambar")
    ax.set_xticks(range(len(labels_terpakai)))
    ax.set_yticks(range(len(labels_terpakai)))
    ax.set_xticklabels(labels_terpakai)
    ax.set_yticklabels(labels_terpakai)
    ax.set_xlabel("Kategori Prediksi")
    ax.set_ylabel("Kategori Aktual")

    for i in range(len(labels_terpakai)):
        for j in range(len(labels_terpakai)):
            ax.text(j, i, str(matrix[i][j]), ha="center", va="center")

    fig.tight_layout()
    matrix_png = OUTPUT_DIR / "confusion_matrix.png"
    fig.savefig(matrix_png, dpi=200)
    plt.close(fig)

    # Simpan daftar gambar yang gagal diproses, jika ada.
    if gagal:
        pd.DataFrame(gagal).to_csv(
            OUTPUT_DIR / "gambar_gagal_diproses.csv",
            index=False,
            encoding="utf-8-sig"
        )

    print("\n" + "=" * 60)
    print("RINGKASAN EVALUASI")
    print("=" * 60)
    print(f"Total gambar berhasil diuji : {len(records)}")
    print(f"Total gambar gagal diproses : {len(gagal)}")
    print(f"Prediksi benar              : {benar}")
    print(f"Prediksi salah              : {len(records) - benar}")
    print(f"Akurasi                     : {akurasi:.2f}%")
    print("\nLaporan per kategori:")
    print(df_laporan.to_string(index=False))

    print("\nFile hasil tersimpan di:")
    print(OUTPUT_DIR)
    print(f"- {hasil_csv.name}")
    print(f"- {laporan_csv.name}")
    print(f"- {matrix_csv.name}")
    print(f"- {matrix_png.name}")
    if gagal:
        print("- gambar_gagal_diproses.csv")

    print(
        "\nCatatan: evaluasi ini mengukur hasil pada folder test "
        "menggunakan histogram referensi dari folder train. "
        "Skor kemiripan bukan probabilitas."
    )


if __name__ == "__main__":
    main()
