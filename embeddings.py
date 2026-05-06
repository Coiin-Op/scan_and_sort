# scan_and_sort/embeddings.py

try:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(
        "all-MiniLM-L6-v2",
        local_files_only=True
    )
except Exception:
    model = None


def embed(text):
    if not text or model is None:
        return [[0.0]]
    return model.encode([text])