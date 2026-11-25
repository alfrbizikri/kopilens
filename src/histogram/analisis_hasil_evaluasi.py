from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================================
# LOKASI DATA
# ==========================================================
BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_DIR = BASE_DIR / "experiments" / "hasil_evaluasi"
OUTPUT_DIR = BASE_DIR / "experiments" / "analisis_hasil_evaluasi"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FILE_PREDIKSI = INPUT_DIR / "hasil_prediksi_test.csv"
FILE_METRIK = INPUT_DIR / "laporan_metrik.csv"
FILE_CONFUSION = INPUT_DIR / "confusion_matrix.csv"


def main():
    for file in [FILE_PREDIKSI, FILE_METRIK, FILE_CONFUSION]:
        if not file.exists():
            raise FileNotFoundError(f"File tidak ditemukan: {file}")

    prediksi = pd.read_csv(FILE_PREDIKSI)
    metrik = pd.read_csv(FILE_METRIK)
    confusion = pd.read_csv(FILE_CONFUSION, index_col=0)

    # Pastikan kolom penting tersedia.
    required = {"Kategori Aktual", "Kategori Prediksi", "Nama File"}
    if not required.issubset(prediksi.columns):
        raise ValueError("Kolom pada hasil_prediksi_test.csv tidak sesuai.")

    total = len(prediksi)
    benar = int((prediksi["Kategori Aktual"] == prediksi["Kategori Prediksi"]).sum())
    salah = total - benar
    akurasi = benar / total * 100 if total else 0

    # ------------------------------------------------------
    # 1. Grafik metrik per kategori
    # ------------------------------------------------------
    metrik_plot = metrik.set_index("Kategori")[
        ["Precision (%)", "Recall (%)", "F1-Score (%)"]
    ]

    ax = metrik_plot.plot(kind="bar", figsize=(10, 6), width=0.75)
    ax.set_title("Precision, Recall, dan F1-Score per Kategori")
    ax.set_xlabel("Kategori")
    ax.set_ylabel("Nilai (%)")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="lower right")
    plt.xticks(rotation=0)
    plt.tight_layout()
    grafik_metrik = OUTPUT_DIR / "grafik_metrik_per_kategori.png"
    plt.savefig(grafik_metrik, dpi=200)
    plt.close()

    # ------------------------------------------------------
    # 2. Grafik jumlah prediksi benar dan salah
    # ------------------------------------------------------
    benar_per_kategori = (
        prediksi[prediksi["Kategori Aktual"] == prediksi["Kategori Prediksi"]]
        .groupby("Kategori Aktual").size()
    )
    salah_per_kategori = (
        prediksi[prediksi["Kategori Aktual"] != prediksi["Kategori Prediksi"]]
        .groupby("Kategori Aktual").size()
    )

    kategori = metrik["Kategori"].tolist()
    benar_values = [int(benar_per_kategori.get(k, 0)) for k in kategori]
    salah_values = [int(salah_per_kategori.get(k, 0)) for k in kategori]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.bar(kategori, benar_values, label="Prediksi benar")
    ax.bar(
        kategori, salah_values,
        bottom=benar_values,
        label="Prediksi salah"
    )
    ax.set_title("Jumlah Prediksi Benar dan Salah per Kategori")
    ax.set_xlabel("Kategori Aktual")
    ax.set_ylabel("Jumlah Gambar")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    grafik_prediksi = OUTPUT_DIR / "grafik_prediksi_benar_salah.png"
    plt.savefig(grafik_prediksi, dpi=200)
    plt.close()

    # ------------------------------------------------------
    # 3. Daftar gambar yang salah diprediksi
    # ------------------------------------------------------
    salah_df = prediksi[
        prediksi["Kategori Aktual"] != prediksi["Kategori Prediksi"]
    ].copy()

    salah_df["Kesalahan"] = (
        salah_df["Kategori Aktual"].astype(str)
        + " diprediksi sebagai "
        + salah_df["Kategori Prediksi"].astype(str)
    )

    salah_df = salah_df.sort_values(
        ["Kategori Aktual", "Kategori Prediksi", "Nama File"]
    )
    file_salah = OUTPUT_DIR / "daftar_gambar_salah_prediksi.csv"
    salah_df.to_csv(file_salah, index=False, encoding="utf-8-sig")

    # ------------------------------------------------------
    # 4. Ringkasan pasangan kesalahan
    # ------------------------------------------------------
    pasangan = (
        salah_df.groupby(["Kategori Aktual", "Kategori Prediksi"])
        .size()
        .reset_index(name="Jumlah")
        .sort_values("Jumlah", ascending=False)
    )
    file_pasangan = OUTPUT_DIR / "ringkasan_kesalahan_kategori.csv"
    pasangan.to_csv(file_pasangan, index=False, encoding="utf-8-sig")

    # ------------------------------------------------------
    # 5. Simpan ringkasan teks
    # ------------------------------------------------------
    lines = [
        "RINGKASAN ANALISIS EVALUASI KOPILENS",
        "=" * 45,
        f"Jumlah gambar berhasil dievaluasi : {total}",
        f"Prediksi benar                    : {benar}",
        f"Prediksi salah                    : {salah}",
        f"Akurasi                           : {akurasi:.2f}%",
        "",
        "METRIK PER KATEGORI",
        metrik.to_string(index=False),
        "",
        "PASANGAN KESALAHAN PREDIKSI",
        pasangan.to_string(index=False) if not pasangan.empty else "Tidak ada kesalahan.",
        "",
        "DAFTAR GAMBAR SALAH PREDIKSI",
        salah_df[[
            "Nama File", "Kategori Aktual", "Kategori Prediksi"
        ]].to_string(index=False) if not salah_df.empty else "Tidak ada kesalahan.",
        "",
        "Catatan: hasil ini menggambarkan performa pada dataset test yang digunakan.",
        "Skor kemiripan histogram bukan probabilitas prediksi."
    ]

    ringkasan = OUTPUT_DIR / "ringkasan_analisis.txt"
    ringkasan.write_text("\n".join(lines), encoding="utf-8")

    print("=" * 55)
    print("ANALISIS HASIL EVALUASI KOPILENS SELESAI")
    print("=" * 55)
    print(f"Total gambar : {total}")
    print(f"Benar        : {benar}")
    print(f"Salah        : {salah}")
    print(f"Akurasi      : {akurasi:.2f}%")
    print("\nRingkasan kesalahan:")
    print(pasangan.to_string(index=False) if not pasangan.empty else "Tidak ada kesalahan.")
    print(f"\nSemua hasil tersimpan di:\n{OUTPUT_DIR}")
    print("- grafik_metrik_per_kategori.png")
    print("- grafik_prediksi_benar_salah.png")
    print("- daftar_gambar_salah_prediksi.csv")
    print("- ringkasan_kesalahan_kategori.csv")
    print("- ringkasan_analisis.txt")


if __name__ == "__main__":
    main()
