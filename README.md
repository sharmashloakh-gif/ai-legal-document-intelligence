
# AI Legal Document Intelligence

A legal-operations portfolio application that extracts text from common documents, creates a quick extractive summary, flags likely clause references, searches text and compares two text versions.

## Features
- PDF, DOCX, TXT and Markdown text extraction.
- Quick extractive summary.
- Keyword-based clause spotting for confidentiality, termination, indemnity, liability, governing law, payment, data protection and IP.
- In-document keyword search.
- Side-by-side version upload and text diff.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Limitations
This is a demonstrator, not a legal advice system. Clause spotting is keyword-based and may miss clauses or flag irrelevant text. PDF extraction does not perform OCR on scanned images. The summary is extractive, not a verified legal interpretation.

## Safe portfolio use
Use public sample contracts or documents you created yourself. Never upload confidential Quislex/client/employer material. Remove personal and commercially sensitive information.
