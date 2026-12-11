
import streamlit as st
import re
from difflib import unified_diff
from pathlib import Path

st.set_page_config(page_title="AI Legal Document Intelligence", page_icon="⚖️", layout="wide")
st.title("⚖️ AI Legal Document Intelligence")
st.caption("Document summarisation • Clause spotting • Version comparison • Search")

def extract_text(upload):
    name = upload.name.lower()
    raw = upload.getvalue()
    if name.endswith(".txt") or name.endswith(".md"):
        return raw.decode("utf-8", errors="ignore")
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            return f"PDF extraction error: {e}"
    if name.endswith(".docx"):
        try:
            from docx import Document
            import io
            doc = Document(io.BytesIO(raw))
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception as e:
            return f"DOCX extraction error: {e}"
    return "Unsupported file type."

def summarise(text, max_sentences=5):
    sentences = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text).strip())
    return " ".join(sentences[:max_sentences]) if sentences else "No readable text found."

CLAUSES = {
    "Confidentiality": r"confidential|non-disclosure|proprietary information",
    "Termination": r"termination|terminate|notice period",
    "Indemnity": r"indemnif|hold harmless",
    "Limitation of liability": r"limitation of liability|liable for|aggregate liability",
    "Governing law": r"governing law|jurisdiction|courts of",
    "Payment": r"payment terms|invoice|within \d+ days|late fee",
    "Data protection": r"personal data|data protection|privacy|security incident",
    "Intellectual property": r"intellectual property|work product|ownership of",
}

def find_clauses(text):
    found = []
    for label, pattern in CLAUSES.items():
        matches = list(re.finditer(pattern, text, flags=re.I))
        if matches:
            for m in matches[:3]:
                start, end = max(0, m.start()-180), min(len(text), m.end()+260)
                found.append((label, re.sub(r"\s+", " ", text[start:end]).strip()))
    return found

st.warning("Portfolio demonstration only. It does not provide legal advice or replace review by a qualified lawyer. Use public/sample documents only; do not upload confidential client or employer files.")
up = st.file_uploader("Upload a contract or policy", type=["pdf","docx","txt","md"])
if up:
    text = extract_text(up)
    if text.startswith("PDF extraction error") or text.startswith("DOCX extraction error"):
        st.error(text)
    elif not text.strip():
        st.error("No readable text found. Scanned PDFs may require OCR before analysis.")
    else:
        st.success(f"Extracted {len(text):,} characters from {up.name}")
        tab1, tab2, tab3 = st.tabs(["Summary", "Clause detection", "Search"])
        with tab1:
            st.subheader("Quick document summary")
            st.write(summarise(text))
            st.download_button("Download extracted text", text, "extracted_document.txt")
        with tab2:
            st.subheader("Potentially relevant clause references")
            clauses = find_clauses(text)
            if clauses:
                for label, excerpt in clauses:
                    with st.expander(label):
                        st.write(excerpt)
            else:
                st.info("No matching clause keywords found. This does not mean the clauses are absent.")
        with tab3:
            query = st.text_input("Search within the document", placeholder="e.g. termination notice")
            if query:
                chunks = [c.strip() for c in re.split(r"\n+", text) if query.lower() in c.lower()]
                if chunks:
                    for chunk in chunks[:20]:
                        st.write("• " + chunk[:1000])
                else:
                    st.info("No exact text match found.")

st.divider()
st.subheader("Compare two document versions")
c1, c2 = st.columns(2)
with c1:
    old_file = st.file_uploader("Older version", type=["txt","md"], key="old")
with c2:
    new_file = st.file_uploader("Newer version", type=["txt","md"], key="new")
if old_file and new_file:
    old = old_file.getvalue().decode("utf-8", errors="ignore").splitlines()
    new = new_file.getvalue().decode("utf-8", errors="ignore").splitlines()
    diff = "\n".join(unified_diff(old, new, fromfile="older_version", tofile="newer_version", lineterm=""))
    st.code(diff or "No text differences found.", language="diff")
    st.download_button("Download comparison", diff, "document_comparison.diff")
