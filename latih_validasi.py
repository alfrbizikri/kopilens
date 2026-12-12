from pathlib import Path
import cv2
import numpy as np
import pickle

from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# =====================================
# 1. LOKASI DATASET
# =====================================

BASE_DIR = Path(__file__).resolve().parent

# Dataset asli: hanya folder train
DATASET_KOPI = BASE_DIR / "dataset" / "archive" / "train"

# Dataset gambar bukan kopi
DATASET_NON_KOPI = BASE_DIR / "dataset_validasi" / "Non-Coffe"

KATEGORI_KOPI = [
    "Green",
    "Light",
    "Medium",
    "Dark"
]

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

# Mengambil gambar dari empat kategori kopi
for kategori in KATEGORI_KOPI:

    folder = DATASET_KOPI / kategori

    if not folder.exists():
        raise FileNotFoundError(
            f"Folder kopi tidak ditemukan: {folder}"
        )

    daftar_gambar = [
        f for f in folder.rglob("*")
        if f.is_file() and f.suffix.lower() in EXTENSIONS
    ]

    jumlah = 0

    for file in daftar_gambar:

        gambar = cv2.imread(str(file))

        if gambar is None:
            print("Gagal membaca:", file.name)
            continue

        gambar = cv2.resize(gambar, (224, 224))

        fitur.append(ekstraksi_fitur(gambar))
        label.append("Coffee")

        jumlah += 1

    print(f"{kategori}: {jumlah} gambar kopi")


# Mengambil gambar Non-Coffee
if not DATASET_NON_KOPI.exists():
    raise FileNotFoundError(
        f"Folder Non-Coffee tidak ditemukan: {DATASET_NON_KOPI}"
    )

daftar_non_kopi = [
    f for f in DATASET_NON_KOPI.rglob("*")
    if f.is_file() and f.suffix.lower() in EXTENSIONS
]

jumlah_non_kopi = 0

for file in daftar_non_kopi:

    gambar = cv2.imread(str(file))

    if gambar is None:
        print("Gagal membaca:", file.name)
        continue

    gambar = cv2.resize(gambar, (224, 224))

    fitur.append(ekstraksi_fitur(gambar))
    label.append("Non-Coffee")

    jumlah_non_kopi += 1


# =====================================
# 4. MEMERIKSA DATA
# =====================================

print("\nJumlah data pelatihan:")
print("Coffee     :", label.count("Coffee"))
print("Non-Coffee :", label.count("Non-Coffee"))

if len(set(label)) < 2:
    raise ValueError("Dataset harus memiliki dua kelas.")

if jumlah_non_kopi == 0:
    raise ValueError("Tidak ada gambar Non-Coffee yang berhasil dibaca.")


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

print("\nModel validasi berhasil dilatih!")
print("Model disimpan di:", MODEL_PATH)
print("Kelas model:", model.classes_)
print("Total gambar:", len(X))
