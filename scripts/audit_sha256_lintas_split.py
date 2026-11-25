from pathlib import Path
import pandas as pd
import hashlib

BASE_DIR = Path(r"D:\KopiLens")
CSV_PATH = BASE_DIR / "reports" / "laporan_duplikat_visual.csv"
DATASET_DIR = BASE_DIR / "dataset" / "archive"

df = pd.read_csv(CSV_PATH)

mask = (
    (df["Gambar 1"].str.contains(r"\\train\\", case=False) &
     df["Gambar 2"].str.contains(r"\\test\\", case=False))
    |
    (df["Gambar 1"].str.contains(r"\\test\\", case=False) &
     df["Gambar 2"].str.contains(r"\\train\\", case=False))
)

pairs = df[mask].copy()

def resolve_path(old_path):
    parts = Path(old_path).parts
    idx = next(i for i, p in enumerate(parts) if p.lower() == "archive")
    return DATASET_DIR / Path(*parts[idx + 1:])

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

hasil = []

for _, row in pairs.iterrows():
    p1 = resolve_path(row["Gambar 1"])
    p2 = resolve_path(row["Gambar 2"])

    if not p1.exists() or not p2.exists():
        status = "FILE TIDAK DITEMUKAN"
    else:
        status = (
            "IDENTIK"
            if sha256(p1) == sha256(p2)
            else "BERBEDA"
        )

    hasil.append({
        "Gambar 1": str(p1),
        "Gambar 2": str(p2),
        "Jarak pHash": row["Jarak pHash"],
        "Status SHA256": status
    })

result = pd.DataFrame(hasil)
output = BASE_DIR / "reports" / "audit_sha256_lintas_split.csv"
result.to_csv(output, index=False)

print("Total pasangan:", len(result))
print(result["Status SHA256"].value_counts().to_string())
print("Laporan:", output)
