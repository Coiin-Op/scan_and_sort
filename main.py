# file: main.py

"""
Library Brain - Main Pipeline

Processes large ebook collections by:
1. Scanning source directories
2. Classifying content
3. Moving files into structured folders
4. Saving progress via checkpoints

Designed for large-scale (100k+ files) processing.
"""
print("FILE STARTED")
import argparse
import os
import json

from pipeline import run
from safety import abort
from evaluator import evaluate
from review import sample
from learning import load, save
from config import *
from memory_vector import load_memory, save_memory

CHECKPOINT_FILE = "checkpoint.json"
BATCH_SIZE = 1500


# -----------------------------------------
# CHECKPOINTS
# -----------------------------------------

def load_checkpoint():
    if not os.path.exists(CHECKPOINT_FILE):
        return {"last_index": 0}

    with open(CHECKPOINT_FILE, "r") as f:
        return json.load(f)


def save_checkpoint(index):
    with open(CHECKPOINT_FILE, "w") as f:
        json.dump({"last_index": index}, f)


# -----------------------------------------
# SCAN MULTIPLE SOURCES
# -----------------------------------------

def scan_all_sources():
    count = 0

    for base in SOURCE_DIRS:
        print(f"[SCAN] {base}")

        for root, _, files in os.walk(base):
            for f in files:
                count += 1

                if count % 1000 == 0:
                    print(f"[FOUND] {count} files...")

                yield {
                    "path": os.path.join(root, f),
                    "title": ""
                }

    print(f"[SCAN DONE] Total files: {count}")


# -----------------------------------------
# BATCH GENERATOR
# -----------------------------------------

def batched(iterable, batch_size):
    batch = []

    for item in iterable:
        batch.append(item)

        if len(batch) >= batch_size:
            yield batch
            batch = []

    if batch:
        yield batch


# -----------------------------------------
# MAIN
# -----------------------------------------
def main():
    print(">>> ENTERED MAIN <<<")

    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluate")
    parser.add_argument("--live-run", action="store_true")
    args = parser.parse_args()

    load(LEARNING_PATH)
    load_memory()

    if args.evaluate:
        evaluate(args.evaluate)
        return

    print("Scanning folders:")
    for d in SOURCE_DIRS:
        print(" -", d)

    docs_stream = scan_all_sources()

    checkpoint = load_checkpoint()
    last_index = checkpoint["last_index"]

    print(f"Resuming from batch {last_index}")

    processed = last_index * BATCH_SIZE
    moved_total = 0

    for batch_index, batch in enumerate(
        batched(docs_stream, BATCH_SIZE)
    ):
        if batch_index < last_index:
            continue

        results = run(
            batch,
            MAX_PROCESSES,
            dry_run=not args.live_run
        )

        processed += len(batch)

        moved_total += sum(
            1 for _, cat, _ in results
            if cat != "Unsorted"
        )

        sample(results)

        save(LEARNING_PATH)
        save_memory()
        save_checkpoint(batch_index)

        from pdf_cache import save_cache, cache
        from seen import save_seen, seen

        save_seen(seen)
        save_cache(cache)

    print("\nFinished.")
    print("Processed:", processed)
    print("Moved:", moved_total)


if __name__ == "__main__":
    main()