import os
import shutil


def log(message):
    with open("moves.log", "a", encoding="utf-8") as f:
        f.write(message + "\n")


def safe_move(src, dest_dir, dry_run=True):

    os.makedirs(dest_dir, exist_ok=True)

    filename = os.path.basename(src)
    dest_path = os.path.join(dest_dir, filename)

    base, ext = os.path.splitext(filename)
    counter = 1

    # avoid overwriting files
    while os.path.exists(dest_path):
        dest_path = os.path.join(
            dest_dir,
            f"{base}_{counter}{ext}"
        )
        counter += 1

    if dry_run:
        print(f"[DRY] {src} -> {dest_path}")
        return dest_path

    try:
        shutil.move(src, dest_path)

        print(f"[MOVE] {src} -> {dest_path}")

        log(f"[MOVE] {src} -> {dest_path}")

        return dest_path

    except Exception as e:

        print(f"[ERROR] {src}: {e}")

        log(f"[ERROR] {src} -> {e}")

        return None