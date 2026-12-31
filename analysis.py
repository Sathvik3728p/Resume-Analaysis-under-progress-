import os
import re
import shutil
import subprocess
import tempfile

import pdfplumber
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def extract_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def _iter_blocks(doc):
    """Yield paragraphs and tables in the order they appear in the document."""
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            yield Paragraph(child, doc)
        elif child.tag.endswith("}tbl"):
            yield Table(child, doc)


def extract_docx(path):
    doc = Document(path)
    lines = []
    for block in _iter_blocks(doc):
        if isinstance(block, Paragraph):
            if block.text.strip():
                lines.append(block.text.strip())
        else:
            # Many resume templates use tables for layout.
            for row in block.rows:
                seen = set()
                cells = []
                for cell in row.cells:
                    # Merged cells repeat; skip duplicates.
                    if id(cell._tc) in seen:
                        continue
                    seen.add(id(cell._tc))
                    t = cell.text.strip()
                    if t:
                        cells.append(t)
                if cells:
                    lines.append("  ".join(cells))
    return "\n".join(lines)


def extract_doc(path):
    """Legacy .doc: convert to .docx with LibreOffice, then read it."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError(
            "Reading .doc files needs LibreOffice installed on the server. "
            "Please upload a PDF or DOCX instead."
        )

    with tempfile.TemporaryDirectory() as out_dir:
        subprocess.run(
            [soffice, "--headless", "--convert-to", "docx", "--outdir", out_dir, path],
            check=True,
            timeout=90,
            capture_output=True,
        )
        base = os.path.splitext(os.path.basename(path))[0]
        return extract_docx(os.path.join(out_dir, base + ".docx"))


def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return extract_pdf(path)
    if ext == ".docx":
        return extract_docx(path)
    if ext == ".doc":
        return extract_doc(path)
    raise ValueError(f"Unsupported file type: {ext}")
