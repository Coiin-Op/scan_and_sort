# file: downloaders/pubmed_downloader.py

"""
PubMed Central Downloader

Downloads open-access papers from PMC using official APIs.
Saves PDFs + metadata for pipeline ingestion.

No login required.
"""

import os
import requests
import time
import xml.etree.ElementTree as ET

OUT_DIR = r"F:\incoming_books\pmc"
os.makedirs(OUT_DIR, exist_ok=True)

BASE_SEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
BASE_FETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


# -----------------------------------------
# SEARCH PMC
# -----------------------------------------

def search_pmc(query: str, max_results: int = 20):
    params = {
        "db": "pmc",
        "term": query,
        "retmax": max_results,
        "retmode": "xml"
    }

    r = requests.get(BASE_SEARCH_URL, params=params)
    root = ET.fromstring(r.text)

    ids = [id_elem.text for id_elem in root.findall(".//Id")]

    print(f"[SEARCH] Found {len(ids)} papers")
    return ids


# -----------------------------------------
# FETCH METADATA + PDF LINK
# -----------------------------------------

def fetch_paper(pmc_id: str):
    params = {
        "db": "pmc",
        "id": pmc_id,
        "retmode": "xml"
    }

    r = requests.get(BASE_FETCH_URL, params=params)
    root = ET.fromstring(r.text)

    title_elem = root.find(".//article-title")
    title = title_elem.text if title_elem is not None else f"PMC_{pmc_id}"

    title = title.replace("/", "_").strip()

    pdf_url = f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmc_id}/pdf/"

    return title, pdf_url


# -----------------------------------------
# DOWNLOAD PDF
# -----------------------------------------

def download_pdf(title: str, pdf_url: str):
    filename = os.path.join(OUT_DIR, f"{title}.pdf")

    if os.path.exists(filename):
        print(f"[SKIP] {title}")
        return

    try:
        r = requests.get(pdf_url, timeout=10)

        if r.status_code == 200 and "pdf" in r.headers.get("Content-Type", ""):
            with open(filename, "wb") as f:
                f.write(r.content)

            print(f"[DOWNLOADED] {title}")
        else:
            print(f"[NO PDF] {title}")

    except Exception as e:
        print(f"[ERROR] {title}: {e}")


# -----------------------------------------
# MAIN
# -----------------------------------------

def run(query: str, max_results: int = 20):
    ids = search_pmc(query, max_results)

    for i, pmc_id in enumerate(ids, 1):
        print(f"[{i}/{len(ids)}] Processing {pmc_id}")

        title, pdf_url = fetch_paper(pmc_id)
        download_pdf(title, pdf_url)

        time.sleep(1)  # be polite


if __name__ == "__main__":
    run("machine learning medicine", max_results=50)