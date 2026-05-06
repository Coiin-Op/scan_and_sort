# scan_and_sort/pipeline.py
import os   
import time
from collections import defaultdict
from classifier import classify
from move import safe_move
from seen import is_seen
from memory_vector import memory

def worker(doc, dry_run):
    path = doc.get("path", "unknown")

    if is_seen(path):
        return (path, "Skipped", "duplicate")

    try:
        cat, conf = classify(doc)

        if conf == "fail":
            return (path, "Unsorted", conf)

        if conf in ["low", "fail"]:
            return (path, "Unsorted", conf)
        print(f"[CLASSIFY] {cat} ({conf}) -> {path}")
        from config import DEST_DIR

        # move file if valid classification (DRY RUN SAFE)
        if cat != "Unsorted":
            safe_move(path, os.path.join(DEST_DIR, cat), dry_run)

        elif conf == "low":
            safe_move(path, os.path.join(DEST_DIR, "_review"), dry_run)

        else:
            safe_move(path, os.path.join(DEST_DIR, "_unknown"), dry_run)

            # 🧠 learn ONLY from strong signals
            try:
                text = path.lower()

                if conf in ["author", "keyword", "semantic", "high"]:
                    memory.add(text, cat)

                    import learning
                    learning.learned[text] = cat

            except Exception:
                pass

        return (path, cat, conf)

    except Exception as e:
        print(f"\n🔥 ERROR on file: {path}")
        print(f"   → {type(e).__name__}: {e}")

        return (path, "Error", "fail")
def run(docs, workers, dry_run=True):
    results = []
    total = len(docs)

    start = time.time()
    category_counts = defaultdict(int)

    for i, doc in enumerate(docs):
        result = worker(doc, dry_run)
        results.append(result)

        _, cat, _ = result
        category_counts[cat] += 1

        # stats
        processed = i + 1
        elapsed = time.time() - start
        speed = processed / elapsed if elapsed > 0 else 0
        per_min = speed * 60
        eta = (total - processed) / speed if speed > 0 else 0

        # build category string
        cat_str = " | ".join(
            f"{k}:{v}" for k, v in sorted(category_counts.items())
        )

        print(
            f"\r📊 {processed}/{total} | "
            f"{speed:.2f}/s | {per_min:.0f}/min | "
            f"⏱ {elapsed:.1f}s | ETA {eta:.1f}s | {cat_str}     ",
            end="",
            flush=True,
        )

    print()  # newline at end
    return results