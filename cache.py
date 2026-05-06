"""Persistent classification cache."""

import json
import os

cache = {}

def load_cache(path):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            cache[obj["key"]] = (obj["category"], obj["confidence"])

def save_cache(path, key, category, confidence):
    cache[key] = (category, confidence)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "key": key,
            "category": category,
            "confidence": confidence
        }) + "\n")
