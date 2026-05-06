# scan_and_sort/pdf_cache.py

import os
import json
import hashlib

CACHE_FILE = "pdf_cache.json"


def load_cache():
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f)


cache = load_cache()


def file_hash(path):
    try:
        with open(path, "rb") as f:
            return hashlib.md5(f.read(4096)).hexdigest()
    except Exception:
        return None


def get_pdf_text(path, extractor):
    h = file_hash(path)
    if not h:
        return ""

    if h in cache:
        return cache[h]

    text = extractor(path)
    cache[h] = text
    return text