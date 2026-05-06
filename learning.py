import json
import os

LEARNING_FILE = "learning.json"

learned = {}

STOPWORDS = {
    "the", "and", "for", "with", "from", "into",
    "guide", "introduction", "advanced", "volume",
    "book", "edition", "series", "manual",
    "course", "notes", "study", "reference"
}


def load(path=LEARNING_FILE):
    global learned
    if not os.path.exists(path):
        learned = {}
        return

    try:
        with open(path, "r", encoding="utf-8") as f:
            learned = json.load(f)
    except Exception:
        learned = {}


def save(path=LEARNING_FILE):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(learned, f)
    except Exception:
        pass


def predict(text):
    if not text:
        return None, 0

    text = text.lower()

    # remove stopwords from input
    words = set(w for w in text.split() if w not in STOPWORDS)

    best_cat = None
    best_conf = 0
    second_conf = 0

    for k, v in learned.items():

        # skip bad keys
        if not isinstance(k, str):
            continue

        # build keyword set safely
        try:
            key_words = set(w for w in k.split() if w not in STOPWORDS)
        except Exception:
            continue

        # 🔒 safety check
        if not key_words or len(key_words) < 3:
            continue

        overlap = len(words & key_words)

        min_overlap = max(2, int(0.4 * len(key_words)))

        if overlap >= min_overlap:
            confidence = overlap / max(len(key_words), 1)

            if confidence > best_conf:
                second_conf = best_conf
                best_conf = confidence
                best_cat = v
            elif confidence > second_conf:
                second_conf = confidence

    # 🔥 require strong confidence + margin
    if best_conf >= 0.8 and (best_conf - second_conf) >= 0.2:

        # extra guard for fiction
        if best_cat == "Fiction":
            if not any(x in text for x in ["novel", "story", "chapter", "book"]):
                return None, 0

        return best_cat, best_conf

    return None, 0