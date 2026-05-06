import re
def clean_text(name, title):
    return (name + " " + (title or "")).lower()

PHRASES = [
    ("machine learning", "Science"),
    ("fluid dynamics", "Science"),
    ("quantum mechanics", "Science"),
    ("operating system", "Programming"),
    ("data structures", "Programming"),
    ("user guide", "Documents"),
    ("instruction manual", "Documents"),
    ("training manual", "Documents"),
    ("python", "Programming"),
    ("linux", "Linux"),
    ("network security", "Cybersecurity"),
    ("quantum mechanics", "Physics"),
    ("linear algebra", "Math"),
    ("organic chemistry", "Chemistry"),
    ("world war", "History"),
    ("roman empire", "History"),
    ("dragon", "Fantasy"),
    ("spaceship", "Sci-Fi"),
]
def score(text):
    rules = [
    (["python", "java", "c++", "programming", "code", "developer"], "Programming"),
    (["physics", "chemistry", "biology", "machine", "learning", "ai",
    "theory", "thermal", "fluid", "dynamics", "oscillation",
    "quantum", "energy", "magnetic", "electron"], "Science"),
    (["history", "empire", "war", "ancient", "rome", "civilization"], "History"),
    ]
    # 🔥 phrase detection FIRST (before anything else)
    for phrase, cat in PHRASES:
        if phrase in text:
            return cat, 1.0

    scores = {}
    # 🔥 phrase detection (high confidence)
    for phrase, cat in PHRASES:
        if phrase in text:
            return cat, 1.0

    # ✅ compute once (faster)
    words = set(re.findall(r"[a-zA-Z]+", text))

    for keys, cat in rules:
        s = sum(1 for k in keys if k in words)
        if s:
            scores[cat] = scores.get(cat, 0) + s

    if not scores:
        return None, None

    # 🔻 NEGATIVE SIGNALS (penalties)
    penalties = {
        "Programming": ["novel", "story", "chapter"],
        "Fiction": ["python", "java", "code", "algorithm"],
        "History": ["guide", "manual", "tutorial"],
    }

    for cat in list(scores.keys()):
        for bad in penalties.get(cat, []):
            if bad in words:
                scores[cat] -= 1

    best = max(scores, key=scores.get)

    # allow even 1 match and return confidence
    confidence = scores[best] / 3

    # 🔒 make History stricter
    if best == "History" and confidence < 0.6:
        return None, None

    # 🔒 make Romance stricter too (same issue)
    if best == "Romance" and confidence < 0.6:
        return None, None

    return best, confidence