import os

def extract_preview(path):
    ext = path.lower()

    # ---- PDF handling ----
    if ext.endswith(".pdf"):
        try:
            from pypdf import PdfReader

            reader = PdfReader(path, strict=False)

            text = ""
            pages = min(5, len(reader.pages))

            for i in range(pages):
                try:
                    text += reader.pages[i].extract_text() or ""
                except:
                    continue

            if text.strip():
                return clean(text)

        except Exception:
            pass  # silently fail

        # fallback to OCR
        try:
            return ocr_pdf(path)
        except Exception:
            return ""

    # ---- fallback (non-pdf) ----
    try:
        with open(path, "rb") as f:
            raw = f.read(3000).decode(errors="ignore")
        return clean(raw)
    except:
        return ""


def clean(text):
    text = text.lower()
    text = "".join(c if c.isalnum() or c.isspace() else " " for c in text)
    return " ".join(text.split())


def ocr_pdf(path):
    from PIL import Image
    import pytesseract
    from pdf2image import convert_from_path

    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    images = convert_from_path(path, first_page=1, last_page=3)

    text = ""
    for img in images:
        text += pytesseract.image_to_string(img)

    return clean(text)