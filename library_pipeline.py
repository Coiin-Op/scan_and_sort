# file: library_pipeline.py

"""
Library Deduplication Pipeline

Processes large document collections by:
1. Recursively extracting archives
2. Hashing all files (parallelized)
3. Grouping duplicates by content hash
4. Selecting best file (EPUB > size > newest)
5. Moving duplicates to quarantine
6. Logging results to CSV

Designed for high-volume libraries (100k+ files).
"""

import os
import hashlib
import shutil
import zipfile
import csv
from typing import List, Dict, Set
from concurrent.futures import ProcessPoolExecutor, as_completed


SCAN_DIRS = [r"K:\organized_books"]

DRY_RUN = False
DELETE_ZIPS = True
LOG_CSV = r"K:\library_dedupe_log.csv"


# ---------- HASHING ----------

def get_file_hash(path: str) -> str:
    """Compute SHA-256 hash of a file using chunked reads."""
    h = hashlib.sha256()

    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)

    return h.hexdigest()


# ---------- ARCHIVE EXTRACTION ----------

def is_zip(path: str) -> bool:
    return path.lower().endswith(".zip")


def extract_zip(zip_path: str) -> None:
    extract_dir = os.path.splitext(zip_path)[0]

    if os.path.exists(extract_dir):
        return

    print(f"[EXTRACT] {zip_path}")

    if DRY_RUN:
        return

    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(extract_dir)
    except Exception as e:
        print(f"[ERROR] {zip_path}: {e}")
        return

    if DELETE_ZIPS:
        os.remove(zip_path)


def recursive_unzip(base_dir: str) -> None:
    """Iteratively extract nested zip files."""
    processed: Set[str] = set()

    while True:
        found = []

        for root, _, files in os.walk(base_dir):
            for f in files:
                full = os.path.join(root, f)
                if is_zip(full) and full not in processed:
                    found.append(full)

        if not found:
            break

        for z in found:
            extract_zip(z)
            processed.add(z)


# ---------- FILE COLLECTION ----------

def collect_files() -> List[str]:
    """Collect all file paths from configured directories."""
    files = []

    for base in SCAN_DIRS:
        for root, _, fs in os.walk(base):
            for f in fs:
                files.append(os.path.join(root, f))

    return files


# ---------- DEDUPLICATION ----------

def group_by_hash(files: List[str]) -> Dict[str, List[str]]:
    """
    Group files by SHA-256 hash using multiprocessing.

    This is CPU-bound, so parallelization provides major speed gains.
    """
    hash_map: Dict[str, List[str]] = {}

    def hash_file(path: str):
        try:
            return path, get_file_hash(path)
        except Exception:
            return path, None

    with ProcessPoolExecutor() as executor:
        futures = [executor.submit(hash_file, f) for f in files]

        for i, future in enumerate(as_completed(futures), 1):
            path, file_hash = future.result()

            if file_hash:
                hash_map.setdefault(file_hash, []).append(path)
            else:
                print(f"[HASH ERROR] {path}")

            if i % 200 == 0:
                print(f"[HASH] {i}/{len(files)}")

    return hash_map


def score_file(path: str):
    """
    Score file quality for duplicate selection.

    Priority:
    1. EPUB preferred
    2. Larger size (more complete)
    3. Newer modification time
    """
    return (
        path.lower().endswith(".epub"),
        os.path.getsize(path),
        os.path.getmtime(path),
    )


def pick_best(files: List[str]) -> str:
    """Select the best file from a duplicate group."""
    return max(files, key=score_file)


def get_base_dir(path: str) -> str:
    """Determine which configured root directory a file belongs to."""
    for base in SCAN_DIRS:
        if path.startswith(base):
            return base
    return SCAN_DIRS[0]


def move_to_quarantine(file_path: str) -> str:
    """Move duplicate file into quarantine folder."""
    base = get_base_dir(file_path)
    quarantine_dir = os.path.join(base, "_quarantine")

    os.makedirs(quarantine_dir, exist_ok=True)

    dest = os.path.join(quarantine_dir, os.path.basename(file_path))

    i = 1
    while os.path.exists(dest):
        name, ext = os.path.splitext(dest)
        dest = f"{name}_{i}{ext}"
        i += 1

    print(f"[MOVE] {file_path} -> {dest}")

    if not DRY_RUN:
        shutil.move(file_path, dest)

    return dest


def dedupe(files: List[str]):
    """Perform deduplication and return log rows."""
    groups = group_by_hash(files)
    log_rows = []

    for h, group in groups.items():
        if len(group) <= 1:
            continue

        best = pick_best(group)
        print(f"\n[DUPES] {len(group)} | KEEP: {best}")

        for f in group:
            if f == best:
                continue

            dest = move_to_quarantine(f)

            log_rows.append([h, f, dest, best])

    return log_rows


# ---------- LOGGING ----------

def save_log(rows):
    """Write deduplication results to CSV."""
    with open(LOG_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["hash", "original", "quarantine", "kept"])
        writer.writerows(rows)

    print(f"[CSV] {LOG_CSV}")


# ---------- MAIN ----------

def main():
    print("=== DEDUPE PIPELINE START ===")

    for base in SCAN_DIRS:
        print(f"[UNZIP] {base}")
        recursive_unzip(base)

    files = collect_files()
    print(f"[FILES] {len(files)}")

    rows = dedupe(files)

    print(f"[SUMMARY] {len(rows)} duplicates moved")

    save_log(rows)

    if DRY_RUN:
        print("\n*** DRY RUN ENABLED ***")


if __name__ == "__main__":
    main()