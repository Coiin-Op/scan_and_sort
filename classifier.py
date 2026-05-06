import os
import re

from learning_authors import get_authors, learn_author
from pdf_utils import extract_pdf_text
from pdf_cache import get_pdf_text
from rules import score
from learning import predict
from memory_vector import memory
from ai_classifier import ai_classify

AI_CALLS = 0
AI_LIMIT = 10


# =========================================
# CATEGORY NORMALIZATION
# =========================================

CATEGORY_MAP = {

    # =========================
    # TOP LEVEL DOMAINS
    # =========================

    "Programming": "Programming",
    "Computing": "Computing",
    "AI": "AI",
    "Cybersecurity": "Cybersecurity",
    "Linux": "Linux",
    "Networking": "Networking",
    "Databases": "Databases",
    "WebDev": "WebDev",
    "GameDev": "GameDev",

    "Science": "Science",
    "Physics": "Physics",
    "Chemistry": "Chemistry",
    "Biology": "Biology",
    "Astronomy": "Astronomy",
    "Math": "Math",
    "Engineering": "Engineering",
    "Electronics": "Electronics",
    "Medical": "Medical",

    "History": "History",
    "Philosophy": "Philosophy",
    "Psychology": "Psychology",
    "Religion": "Religion",
    "Politics": "Politics",
    "Economics": "Economics",
    "Social": "Social",

    "Fiction": "Fiction",
    "Fantasy": "Fantasy",
    "Sci-Fi": "SciFi",
    "Mystery": "Mystery",
    "Horror": "Horror",
    "Romance": "Romance",
    "Adventure": "Adventure",

    "Documents": "Documents",
    "Manuals": "Manuals",
    "Reference": "Reference",
    "DIY": "DIY",
    "Military": "Military",
    "Survival": "Survival",
    "Technical": "Technical",
    "Notes": "Notes",

    "Unsorted": "_Unsorted",
}


def normalize_category(cat):
    return CATEGORY_MAP.get(cat, cat)


def out(cat, reason):
    return normalize_category(cat), reason


def classify(doc):
    global AI_CALLS

    path = doc.get("path", "")
    title = doc.get("title", "")

    filename = os.path.basename(path)
    name = filename.lower()
    ext = os.path.splitext(filename)[1].lower()

    text = f"{name} {title}".lower()

    # =========================================
    # LEARNED AUTHORS
    # =========================================

    learned_authors = get_authors()

    for author, cat in learned_authors.items():
        if author in name:
            return out(cat, "learned_author")

    # =========================================
    # BUILT-IN FICTION AUTHORS
    # =========================================

    fiction_authors = [
        "patterson", "higgins", "lee child",
        "child", "king", "weber", "flint",
        "macomber", "pratchett", "asimov",
        "clarke", "mosley", "koontz",
        "grisham", "roberts", "cornwell",
        "campbell", "connelly", "deaver",
        "gabaldon", "spark", "twain",
        "doyle", "hamilton", "stross",
        "wolfe", "bloch", "simak",
        "anderson", "mankell"
    ]

    for author in fiction_authors:
        if author in name:
            learn_author(author, "Fiction")
            return out("Fiction", "author")

    # =========================================
    # PDF TITLE CHECK
    # =========================================

    if ext == ".pdf":

        nonfiction_words = [
            "python",
            "linux",
            "guide",
            "manual",
            "history",
            "engineering",
            "physics",
            "chemistry",
            "math",
            "algorithm",
            "database",
            "network",
            "machine learning",
            "tutorial",
            "reference",
        ]

        if " - " in name:

            if not any(x in name for x in nonfiction_words):
                return out("Fiction", "pdf_title")

    # =========================================
    # RULES
    # =========================================

    cat, conf = score(text)

    if cat:
        return out(cat, "rules")

    # =========================================
    # LEARNED MEMORY
    # =========================================

    cat, conf = predict(name)

    if cat and conf >= 0.60:
        return out(cat, "learned")

    # =========================================
    # VECTOR MEMORY
    # =========================================

    try:
        cat, conf = memory.search(text)

        if cat and conf >= 0.75:
            return out(cat, "semantic")

    except Exception:
        pass

    # =========================================
    # PDF CONTENT
    # =========================================

    if ext == ".pdf":

        try:
            pdf = get_pdf_text(path, extract_pdf_text)

            if pdf and len(pdf) > 100:

                lowpdf = pdf.lower()

                cat, conf = score(lowpdf)

                if cat:
                    return out(cat, "pdf_rules")

                if any(x in lowpdf for x in [
                    "chapter",
                    "copyright",
                    "isbn",
                    "contents",
                    "table of contents",
                    "introduction"
                ]):
                    return out("Documents", "pdf_weak")

        except Exception:
            pass

    # =========================================
    # EBOOKS
    # =========================================

    if ext in [".epub", ".mobi", ".fb2", ".lit", ".azw", ".azw3"]:

        nonfiction_words = [
            "guide", "manual", "history",
            "biography", "memoir", "questions",
            "lessons", "how to", "cookbook",
            "recipes", "fitness", "diet",
            "leadership", "success", "money",
            "investing", "reference",
            "dictionary", "encyclopedia",
            "study", "training", "business",
            "psychology", "tips"
        ]

        fiction_words = [
            "novel", "chronicles", "curse",
            "storm", "dragon", "murder",
            "dark", "shadow", "ring",
            "empire", "quest", "wizard",
            "throne", "spell", "fortress"
        ]

        if any(x in name for x in nonfiction_words):
            return out("Documents", "ebook_nonfiction")

        for author in fiction_authors:
            if author in name:
                learn_author(author, "Fiction")
                return out("Fiction", "ebook_author")

        if any(x in name for x in fiction_words):
            return out("Fantasy", "ebook_title")

        return out("Fiction", "ebook_default")

    # =========================================
    # TXT / DOC / RTF
    # =========================================

    if ext in [".txt", ".doc", ".docx", ".rtf"]:

        nonfiction_words = [
            "manual", "guide", "history",
            "engineering", "science",
            "reference", "biography",
            "memoir", "training"
        ]

        if " - " in name:
            return out("Fiction", "book_title")

        for author in fiction_authors:
            if author in name:
                learn_author(author, "Fiction")
                return out("Fiction", "book_author")

        if any(x in name for x in nonfiction_words):
            return out("Documents", "book_nonfiction")

        return out("Documents", "book_default")

    # =========================================
    # CHM
    # =========================================

    if ext == ".chm":
        return out("Programming", "chm_book")

    # =========================================
    # HTML
    # =========================================

    if ext in [".html", ".htm"]:

        if any(x in name for x in [
            "tutorial",
            "python",
            "linux",
            "code",
            "programming",
            "javascript",
            "html",
            "css",
            "sql"
        ]):
            return out("Programming", "html_tech")

        return out("Documents", "html_doc")

    # =========================================
    # REFERENCE / MILITARY
    # =========================================

    if any(x in name for x in [
        "dictionary",
        "encyclopedia",
        "handbook",
        "atlas",
        "reference"
    ]):
        return out("Reference", "reference_book")

    if any(x in name for x in [
        "tm ",
        "fm ",
        "field manual",
        "training circular",
        "army",
        "navy",
        "air force",
        "marine corps"
    ]):
        return out("Military", "military_manual")

    # =========================================
    # LIMITED AI
    # =========================================

    tokens = re.findall(r"\b[a-zA-Z]{3,}\b", text)

    if len(tokens) >= 8 and AI_CALLS < AI_LIMIT:

        try:
            result = ai_classify(text)

            if result:
                AI_CALLS += 1
                return out(result, "ai")

        except Exception:
            pass

    # =========================================
    # FALLBACKS
    # =========================================

    if ext == ".pdf":
        return out("Documents", "fallback")

    return out("Unsorted", "low")