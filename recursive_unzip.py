# file: recursive_unzip.py

"""
Recursive Archive Extractor

Recursively scans configured directories and extracts all .zip files,
including nested archives.

Features:
- Handles nested zip files via iterative scanning
- Skips already extracted archives
- Optional deletion of original zip files
- Progress reporting for large datasets

Designed for preprocessing large document libraries before classification.
"""

import os
import zipfile
from typing import Set, List


SCAN_DIRS = [
    r"K:\organized_books"
]

DRY_RUN = False
DELETE_ZIPS = True


def is_zip(file_path: str) -> bool:
    """Return True if file is a zip archive."""
    return file_path.lower().endswith(".zip")


def extract_zip(zip_path: str) -> None:
    """
    Extract a zip file into a directory of the same name.

    Skips extraction if target directory already exists.
    Optionally deletes the original zip file after extraction.
    """
    extract_dir = os.path.splitext(zip_path)[0]

    # Prevent reprocessing already-extracted archives
    if os.path.exists(extract_dir):
        print(f"[SKIP] Already extracted: {zip_path}")
        return

    print(f"[EXTRACT] {zip_path} -> {extract_dir}")

    if DRY_RUN:
        return

    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(extract_dir)
    except Exception as e:
        print(f"[ERROR] {zip_path}: {e}")
        return

    if DELETE_ZIPS:
        try:
            os.remove(zip_path)
            print(f"[DELETE ZIP] {zip_path}")
        except Exception as e:
            print(f"[ERROR DELETE] {zip_path}: {e}")


def find_all_zips(base_dir: str) -> List[str]:
    """Return all zip files within a directory tree."""
    zips = []

    for root, _, files in os.walk(base_dir):
        for f in files:
            full = os.path.join(root, f)
            if is_zip(full):
                zips.append(full)

    return zips


def recursive_unzip() -> None:
    """
    Repeatedly scan and extract zip files until no new archives remain.

    This allows handling nested archives without recursion complexity.
    """
    processed: Set[str] = set()
    total_processed = 0

    while True:
        all_zips: List[str] = []

        for base in SCAN_DIRS:
            all_zips.extend(find_all_zips(base))

        new_zips = [z for z in all_zips if z not in processed]

        if not new_zips:
            print("\n[DONE] No more zip files found")
            break

        print(f"\n[ROUND] Found {len(new_zips)} new zip(s)")

        for i, zip_path in enumerate(new_zips, 1):
            extract_zip(zip_path)
            processed.add(zip_path)
            total_processed += 1

            # periodic progress update for large runs
            if i % 10 == 0 or i == len(new_zips):
                print(f"[PROGRESS] {i}/{len(new_zips)} | Total: {total_processed}")


def main() -> None:
    """Entry point."""
    print("=== RECURSIVE UNZIP START ===")

    recursive_unzip()

    if DRY_RUN:
        print("\n*** DRY RUN MODE: No files extracted ***")


if __name__ == "__main__":
    main()