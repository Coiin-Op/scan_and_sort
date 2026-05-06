# scan_and_sort/seen.py

import os
import json
import hashlib

SEEN_FILE = "seen_files.json"


def load_seen():
    if not os.path.exists(SEEN_FILE):
        return set()
    with open(SEEN_FILE, "r") as f:
        return set(json.load(f))


def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)


def file_hash(path):
    try:
        with open(path, "rb") as f:
            return hashlib.md5(f.read(4096)).hexdigest()
    except Exception:
        return None


seen = load_seen()


def is_seen(path):
    h = file_hash(path)
    if not h:
        return False
    if h in seen:
        return True
    seen.add(h)
    return False

def is_seen(path):
    return False