
import base64
import pickle
import sys
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

# ==================================================
# KONFIGURASI PATH PROYEK
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from database import get_db_connection

from src.segmentation.segmentasi_v8 import segmentasi_v8
from src.feature_extraction.ekstraksi_rgb import ekstraksi_rgb
from src.feature_extraction.ekstraksi_hsv import ekstraksi_hsv
from src.histogram.histogram_rgb import hitung_histogram_rgb
from src.histogram.histogram_hsv import hitung_histogram_hsv
from src.histogram.perbandingan_kemiripan import bandingkan_kemiripan


# ==================================================
# MODEL VALIDASI COFFEE / NON-COFFEE
# ==================================================

MODEL_VALIDASI_PATH = BASE_DIR / "models" / "validasi_kopi.pkl"

if not MODEL_VALIDASI_PATH.exists():
    raise FileNotFoundError(
        f"Model validasi tidak ditemukan: {MODEL_VALIDASI_PATH}"
    )

with open(MODEL_VALIDASI_PATH, "rb") as file:
    model_validasi = pickle.load(file)


def ekstraksi_fitur_validasi(gambar_bgr):
    """
    Ekstraksi fitur HSV histogram.
    Harus sama dengan fitur saat pelatihan model.
    """

    gambar = cv2.resize(gambar_bgr, (224, 224))
    hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)

    histogram = cv2.calcHist(
        [hsv],
        [0, 1, 2],
        None,
        [8, 8, 8],
        [0, 180, 0, 256, 0, 256]
    )

    cv2.normalize(histogram, histogram)

    return histogram.flatten().reshape(1, -1)


def validasi_gambar_kopi(gambar_bgr):
    """Memprediksi gambar termasuk Coffee atau Non-Coffee."""

    fitur = ekstraksi_fitur_validasi(gambar_bgr)

    hasil = model_validasi.predict(fitur)[0]

    return str(hasil)


# ==================================================
# KONFIGURASI FLASK
# ==================================================

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}


# ==================================================
# FUNGSI PENDUKUNG
# ==================================================

def allowed_file(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def image_to_base64(image, color_image=False):
    """Mengubah array OpenCV menjadi data URI."""

    if image is None:
        return None

    output = image

    if color_image and len(output.shape) == 3:
        output = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)
        output = cv2.cvtColor(output, cv2.COLOR_RGB2BGR)

    success, encoded = cv2.imencode(".png", output)

    if not success:
        raise ValueError("Gambar hasil analisis gagal dikonversi.")

    payload = base64.b64encode(encoded.tobytes()).decode("ascii")

    return f"data:image/png;base64,{payload}"


def image_rgb_to_base64(image_rgb):
    success, encoded = cv2.imencode(
        ".png",
        cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    )

    if not success:
        raise ValueError("Gambar gagal dikonversi.")

    payload = base64.b64encode(encoded.tobytes()).decode("ascii")

    return f"data:image/png;base64,{payload}"


def histogram_to_list(histogram):
    return [
        float(value)
        for value in np.asarray(histogram).ravel()
    ]


# ==================================================
# SIMPAN HASIL ANALISIS KE MYSQL
# ==================================================

def simpan_riwayat(result):
    """
    Menyimpan hasil analisis ke tabel riwayat_analisis.
    Mengembalikan True jika berhasil dan False jika gagal.
    """

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            raise ConnectionError("Koneksi database tidak tersedia.")

        cursor = connection.cursor()

        query = """
            INSERT INTO riwayat_analisis (
                nama_file,
                lebar_gambar,
                tinggi_gambar,
                kategori_prediksi,
                skor_kemiripan,
                skor_green,
                skor_light,
                skor_medium,
                skor_dark,
                nilai_r,
                nilai_g,
                nilai_b,
                nilai_h,
                nilai_s,
                nilai_v,
                total_piksel,
                piksel_objek,
                piksel_latar
            )
            VALUES (
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s
            )
        """

        values = (
            result["filename"],
            result["width"],
            result["height"],
            result["nearest_category"],
            result["highest_score"],

            result["scores"]["Green"],
            result["scores"]["Light"],
            result["scores"]["Medium"],
            result["scores"]["Dark"],

            result["rgb"]["R"],
            result["rgb"]["G"],
            result["rgb"]["B"],

            result["hsv"]["H"],
            result["hsv"]["S"],
            result["hsv"]["V"],

            result["total_pixels"],
            result["object_pixels"],
            result["background_pixels"]
        )

        cursor.execute(query, values)
        connection.commit()

        app.logger.info(
            "Riwayat analisis berhasil disimpan. ID: %s",
            cursor.lastrowid
        )

        return True

    except Exception:
        if connection is not None:
            connection.rollback()

        app.logger.exception("Gagal menyimpan riwayat analisis.")

        return False

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# ==================================================
# DASHBOARD
# ==================================================

@app.route("/")
def index():
    return render_template("index.html")


# ==================================================
# HALAMAN DATA REFERENSI
# ==================================================

@app.route("/referensi")
def data_referensi():
    return render_template("data_referensi.html")


# ==================================================
# HALAMAN RIWAYAT ANALISIS
# ==================================================

@app.route("/riwayat")
def riwayat():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            raise ConnectionError("Koneksi database tidak tersedia.")

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                nama_file,
                tanggal_analisis,
                lebar_gambar,
                tinggi_gambar,
                kategori_prediksi,
                skor_kemiripan
            FROM riwayat_analisis
            ORDER BY tanggal_analisis DESC
        """)

        data_riwayat = cursor.fetchall()

        # Menghitung jumlah analisis setiap kategori
        jumlah_kategori = {
            "Green": 0,
            "Light": 0,
            "Medium": 0,
            "Dark": 0
        }

        for data in data_riwayat:
            kategori = data["kategori_prediksi"]

            if kategori in jumlah_kategori:
                jumlah_kategori[kategori] += 1

        return render_template(
            "riwayat.html",
            riwayat=data_riwayat,
            total_analisis=len(data_riwayat),
            jumlah_kategori=jumlah_kategori
        )

    except Exception as error:
        app.logger.exception("Gagal mengambil riwayat analisis.")

        return render_template(
            "riwayat.html",
            riwayat=[],
            total_analisis=0,
            jumlah_kategori={
                "Green": 0,
                "Light": 0,
                "Medium": 0,
                "Dark": 0
            },
            error=f"Gagal mengambil data riwayat: {error}"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# ==================================================
# PANEL ANALISIS
# ==================================================

@app.route("/analisis", methods=["GET", "POST"])
def analisis():

    if request.method == "GET":
        return render_template("analisis.html")

    uploaded = request.files.get("gambar")

    if uploaded is None or uploaded.filename == "":
        return render_template(
            "analisis.html",
            error="Silakan pilih gambar biji kopi terlebih dahulu."
        )

    if not allowed_file(uploaded.filename):
        return render_template(
            "analisis.html",
            error="Format gambar harus PNG, JPG, JPEG, atau BMP."
        )

    try:

        # ==================================================
        # 1. MEMBACA GAMBAR
        # ==================================================

        filename = secure_filename(uploaded.filename)

        raw_bytes = uploaded.read()

        image_array = np.frombuffer(
            raw_bytes,
            dtype=np.uint8
        )

        image_bgr = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

        if image_bgr is None:
            raise ValueError(
                "File tidak dapat dibaca sebagai gambar."
            )

        # ==================================================
        # 2. VALIDASI COFFEE / NON-COFFEE
        # ==================================================

        hasil_validasi = validasi_gambar_kopi(image_bgr)

        if hasil_validasi != "Coffee":
            return render_template(
                "analisis.html",
                error=(
                    "Gambar ditolak karena terdeteksi bukan biji kopi. "
                    "Silakan unggah gambar biji kopi."
                )
            )

        # ==================================================
        # 3. SEGMENTASI V8
        # ==================================================

        segmentation = segmentasi_v8(image_bgr)

        mask_final = segmentation["mask_final"]

        # ==================================================
        # 4. EKSTRAKSI FITUR RGB DAN HSV
        # ==================================================

        rgb_features = ekstraksi_rgb(
            image_bgr,
            mask_final
        )

        hsv_features = ekstraksi_hsv(
            image_bgr,
            mask_final
        )

        # ==================================================
        # 5. HISTOGRAM RGB DAN HSV
        # ==================================================

        histogram_rgb = hitung_histogram_rgb(
            image_bgr,
            mask_final
        )

        histogram_hsv = hitung_histogram_hsv(
            image_bgr,
            mask_final
        )

        # ==================================================
        # 6. PERBANDINGAN KEMIRIPAN HSV
        # ==================================================

        similarity = bandingkan_kemiripan(
            image_bgr,
            mask_final
        )

        # ==================================================
        # 7. MENYIAPKAN GAMBAR HASIL
        # ==================================================

        original_rgb = cv2.cvtColor(
            image_bgr,
            cv2.COLOR_BGR2RGB
        )

        segmented_rgb = cv2.cvtColor(
            segmentation["hasil"],
            cv2.COLOR_BGR2RGB
        )

        images = {
            "original": image_rgb_to_base64(original_rgb),

            "distance": image_to_base64(
                segmentation["jarak_ab"]
            ),

            "otsu": image_to_base64(
                segmentation["kandidat"]
            ),

            "grabcut": image_to_base64(
                segmentation["mask_grabcut"]
            ),

            "final_mask": image_to_base64(
                mask_final
            ),

            "segmented": image_rgb_to_base64(
                segmented_rgb
            )
        }

        # ==================================================
        # 8. INFORMASI JUMLAH PIKSEL
        # ==================================================

        total_pixels = int(mask_final.size)

        object_pixels = int(
            np.count_nonzero(mask_final)
        )

        background_pixels = (
            total_pixels - object_pixels
        )

        # ==================================================
        # 9. MENYIAPKAN HASIL ANALISIS
        # ==================================================

        result = {
            "filename": filename,

            "width": int(image_bgr.shape[1]),
            "height": int(image_bgr.shape[0]),

            "rgb": rgb_features,
            "hsv": hsv_features,

            "total_pixels": total_pixels,
            "object_pixels": object_pixels,
            "background_pixels": background_pixels,

            "nearest_category": similarity["kategori_terdekat"],

            "highest_score": similarity["skor_tertinggi"],

            "scores": {
                category: similarity["hasil"][category]["HSV"]
                for category in [
                    "Green",
                    "Light",
                    "Medium",
                    "Dark"
                ]
            },

            "images": images,

            "histogram_rgb": {
                channel: histogram_to_list(
                    histogram_rgb[channel]
                )
                for channel in ["R", "G", "B"]
            },

            "histogram_hsv": {
                channel: histogram_to_list(
                    histogram_hsv[channel]
                )
                for channel in ["H", "S", "V"]
            }
        }

        # ==================================================
        # 10. SIMPAN OTOMATIS KE MYSQL
        # ==================================================

        berhasil_disimpan = simpan_riwayat(result)

        result["database_saved"] = berhasil_disimpan

        if berhasil_disimpan:
            result["database_message"] = (
                "Hasil analisis berhasil disimpan ke database."
            )
        else:
            result["database_message"] = (
                "Analisis berhasil, tetapi riwayat gagal disimpan ke database."
            )

        # ==================================================
        # 11. TAMPILKAN HASIL
        # ==================================================

        return render_template(
            "analisis.html",
            result=result
        )

    except Exception as error:

        app.logger.exception(
            "Analisis citra gagal."
        )

        return render_template(
            "analisis.html",
            error=f"Analisis gagal: {error}"
        )


# ==================================================
# PENANGANAN FILE TERLALU BESAR
# ==================================================

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "analisis.html",
        error="Ukuran gambar terlalu besar. Maksimum file adalah 15 MB."
    ), 413


# ==================================================
# MENJALANKAN APLIKASI
# ==================================================

if __name__ == "__main__":
    app.run(debug=True)