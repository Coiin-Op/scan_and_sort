# pipeline.py

import subprocess
import os
import shutil
from classifier import classify


RECOLLQ_PATH = "D:/recoll/recollq.exe"

SOURCE_DIRS = [
    #"k:/the library",
    # "k:/the library 2",
    "k:/organized_books",
    #r"K:\The Library\Unsorted",
]

TARGET_ROOT = "k:/organized_books"

DRY_RUN = False  # 🔥 set to False to actually move files


# -----------------------------
# Recoll Query
# -----------------------------
def get_recoll_files():
    result = subprocess.run(
        [RECOLLQ_PATH, ""],
        capture_output=True,
        text=True
    )

    paths = []

    for line in result.stdout.splitlines():
        if not line.startswith("file://"):
            continue

        path = line.replace("file://", "").strip()

        if should_skip(path):
            continue

        paths.append(path)

    return paths


# -----------------------------
# Filters
# -----------------------------
def should_skip(path):
    p = path.lower()

    return (
        ".gradle" in p or
        ".codex" in p or
        ".tmp" in p or
        "node_modules" in p or
        ".jar|" in path or
        "|" in path or  # internal archive paths
        TARGET_ROOT in p or
        not any(src in p for src in SOURCE_DIRS)
    )


# -----------------------------
# Safe Move
# -----------------------------
def safe_move(src, dest_dir):
    os.makedirs(dest_dir, exist_ok=True)

    filename = os.path.basename(src)
    dest_path = os.path.join(dest_dir, filename)

    base, ext = os.path.splitext(filename)
    counter = 1

    while os.path.exists(dest_path):
        dest_path = os.path.join(dest_dir, f"{base}_{counter}{ext}")
        counter += 1

    if DRY_RUN:
        print(f"[DRY] {src} → {dest_path}")
    else:
        shutil.move(src, dest_path)
        print(f"[MOVE] {src} → {dest_path}")


# -----------------------------
# Main Pipeline
# -----------------------------
def run():
    files = get_recoll_files()

    print(f"\nFound {len(files)} files\n")

    for path in files:
        try:
            doc = {"path": path, "title": ""}
            category, conf = classify(doc)

            dest_dir = os.path.join(TARGET_ROOT, category)

            safe_move(path, dest_dir)

        except Exception as e:
            print(f"[ERROR] {path} → {e}")


if __name__ == "__main__":
    run()