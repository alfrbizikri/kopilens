
from pathlib import Path
import cv2
import numpy as np
import pickle

from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score

# =====================================
# 1. LOKASI DATASET
# =====================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset_validasi"

FOLDERS = {
    "Coffee": DATASET_DIR / "Coffe",
    "Non-Coffee": DATASET_DIR / "Non-Coffe"
}

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

MODEL_PATH = MODEL_DIR / "validasi_kopi.pkl"

EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


# =====================================
# 2. EKSTRAKSI FITUR HSV
# =====================================

def ekstraksi_fitur(gambar):

    hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)

    histogram = cv2.calcHist(
        [hsv],
        [0, 1, 2],
        None,
        [8, 8, 8],
        [0, 180, 0, 256, 0, 256]
    )

    cv2.normalize(histogram, histogram)

    return histogram.flatten()


# =====================================
# 3. MEMBACA DATASET
# =====================================

fitur = []
label = []

for nama_kelas, folder in FOLDERS.items():

    if not folder.exists():
        raise FileNotFoundError(
            f"Folder tidak ditemukan: {folder}"
        )

    daftar_gambar = [
        f for f in folder.rglob("*")
        if f.is_file() and f.suffix.lower() in EXTENSIONS
    ]

    if len(daftar_gambar) == 0:
        raise ValueError(
            f"Tidak ada gambar di folder: {folder}"
        )

    print(f"\nKelas: {nama_kelas}")

    for file in daftar_gambar:

        gambar = cv2.imread(str(file))

        if gambar is None:
            print("Gagal membaca:", file.name)
            continue

        gambar = cv2.resize(gambar, (224, 224))

        fitur.append(ekstraksi_fitur(gambar))
        label.append(nama_kelas)

        print("Dibaca:", file.name)


# =====================================
# 4. MEMERIKSA JUMLAH DATA
# =====================================

if len(set(label)) < 2:
    raise ValueError("Dataset harus memiliki dua kelas.")

print("\nJumlah data:")
print("Coffee     :", label.count("Coffee"))
print("Non-Coffee :", label.count("Non-Coffee"))


# =====================================
# 5. MELATIH MODEL SVM
# =====================================

X = np.array(fitur)
y = np.array(label)

model = make_pipeline(
    StandardScaler(),
    SVC(kernel="linear", probability=True)
)

model.fit(X, y)


# =====================================
# 6. MENYIMPAN MODEL
# =====================================

with open(MODEL_PATH, "wb") as file:
    pickle.dump(model, file)

print("\nModel berhasil dilatih!")
print("Model disimpan di:", MODEL_PATH)

print("\nKelas model:", model.classes_)
print("Jumlah gambar:", len(X))
