import csv
from collections import defaultdict
from classifier import classify


def evaluate(path):
    total = 0
    correct = 0

    errors = []
    category_stats = defaultdict(lambda: {"correct": 0, "total": 0})

    with open(path, encoding="utf-8") as f:
        r = csv.DictReader(f)

        for row in r:
            name = row["name"]
            true_cat = row["category"]

            pred, _ = classify({"path": name, "title": row.get("title", "")})

            category_stats[true_cat]["total"] += 1

            if pred == true_cat:
                correct += 1
                category_stats[true_cat]["correct"] += 1
            else:
                errors.append((name, true_cat, pred))

            total += 1

    # overall accuracy
    print(f"\nOverall Accuracy: {correct/total:.2%}" if total else "No data")

    # per-category stats
    print("\nPer Category:")
    for cat, stats in category_stats.items():
        acc = stats["correct"] / stats["total"] if stats["total"] else 0
        print(f"{cat}: {acc:.2%} ({stats['correct']}/{stats['total']})")

    # show errors
    print("\nTop Errors:")
    for name, true_cat, pred in errors[:20]:
        print(f"{name} | TRUE: {true_cat} → PRED: {pred}")