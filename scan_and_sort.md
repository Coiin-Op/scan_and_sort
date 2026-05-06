# scan_and_sort

Automated document scanning, OCR extraction, sorting, and organization pipeline built with Python.

## Features

- Scan and process image/PDF files
- OCR text extraction
- Automatic file sorting
- Batch processing support
- Folder organization workflow
- Configurable input/output directories
- Windows-friendly file handling

## Project Goals

`scan_and_sort` is designed to reduce manual document organization by automatically:

1. Detecting incoming files
2. Extracting readable text
3. Classifying or organizing documents
4. Moving files into structured folders
5. Preparing archives for long-term storage

Useful for:
- personal archives
- libraries
- scanned paperwork
- receipts
- PDFs
- media/document cleanup

---

## Requirements

- Python 3.11+
- Tesseract OCR (if OCR enabled)

Install dependencies:

```bash
pip install -r requirements.txt