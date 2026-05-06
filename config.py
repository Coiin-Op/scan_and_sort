import os
from multiprocessing import cpu_count

SOURCE_DIRS = [
    r"K:\organized_books",
]

DEST_DIR = r"K:\The Library"

RECOLLQ = r"D:\recoll\recollq.exe"

CACHE_PATH = r"K:\classification_cache.jsonl"
LEARNING_PATH = r"K:\learning.json"

DRY_RUN = False
MAX_PROCESSES = min(6, max(1, cpu_count() - 5))

FALLBACK_THRESHOLD = 0.80

print("CONFIG LOADED FROM:", __file__)