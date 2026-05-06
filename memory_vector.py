# scan_and_sort/memory_vector.py

import os
import pickle
from embeddings import embed

try:
    import faiss
except ImportError:
    faiss = None


class VectorMemory:
    def __init__(self):
        self.texts = []
        self.labels = []
        self.index = None

    def _ensure_index(self, dim):
        if faiss is None:
            return
        if self.index is None:
            self.index = faiss.IndexFlatIP(dim)

    def add(self, text, label):
        if faiss is None:
            return

        vec = embed(text)
        self._ensure_index(len(vec[0]))
        self.index.add(vec)

        self.texts.append(text)
        self.labels.append(label)

    def search(self, text):
        if faiss is None or self.index is None:
            return None, 0

        vec = embed(text)
        scores, indices = self.index.search(vec, 3)

        best_score = float(scores[0][0])
        best_idx = indices[0][0]

        if best_idx < len(self.labels):
            label = self.labels[best_idx]

            # only accept strong matches
            if best_score > 0.75:
                return label, best_score

        return None, 0


# 🔥 GLOBAL INSTANCE (must be before functions)
memory = VectorMemory()


def save_memory(path="vector_memory.pkl"):
    if faiss is None or memory.index is None:
        return

    data = {
        "texts": memory.texts,
        "labels": memory.labels,
        "index": faiss.serialize_index(memory.index),
    }

    with open(path, "wb") as f:
        pickle.dump(data, f)


def load_memory(path="vector_memory.pkl"):
    if not os.path.exists(path):
        return

    with open(path, "rb") as f:
        data = pickle.load(f)

    memory.texts = data.get("texts", [])
    memory.labels = data.get("labels", [])

    if faiss is not None and data.get("index") is not None:
        memory.index = faiss.deserialize_index(data["index"])