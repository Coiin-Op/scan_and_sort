import json
import os
import threading

FILE = "learned_authors.json"
LOCK = threading.Lock()


def load():
    try:
        if os.path.exists(FILE):
            with open(FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except:
        pass
    return {}


def save(data):
    temp = FILE + ".tmp"

    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    os.replace(temp, FILE)


def learn_author(name, category):
    with LOCK:
        data = load()

        if name not in data:
            data[name] = category
            save(data)


def get_authors():
    return load()