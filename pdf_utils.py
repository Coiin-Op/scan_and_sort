# scan_and_sort/pdf_utils.py

import fitz  # PyMuPDF


def extract_pdf_text(path, max_pages=3):
    try:
        # 🔥 suppress MuPDF warnings
        fitz.TOOLS.mupdf_display_errors(False)

        doc = fitz.open(path)
        text = []

        for i, page in enumerate(doc):
            if i >= max_pages:
                break
            text.append(page.get_text())

        return " ".join(text)

    except Exception:
        return ""