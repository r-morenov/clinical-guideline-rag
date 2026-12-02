"""Spike for ADR-0004: compare pypdf and PyMuPDF text extraction on one PDF.

Run without adding dependencies to the project:
    uv run --with pypdf --with pymupdf python scripts/spike_pdf_extraction.py <file.pdf>
"""

import re
import sys
import time
from collections.abc import Callable
from pathlib import Path

import pymupdf
from pypdf import PdfReader

OUT_DIR = Path("data/spike")  # inside data/, so it's git-ignored


def extract_pypdf(pdf: Path) -> list[str]:
    """Return the text of each page, using pypdf."""
    reader = PdfReader(pdf)
    return [page.extract_text() or "" for page in reader.pages]  # None becomes ""


def extract_pymupdf(pdf: Path) -> list[str]:
    """Return the text of each page, using PyMuPDF."""
    with pymupdf.open(pdf) as doc:  # "with" closes the file when done
        return [page.get_text() for page in doc]


def stats(pages: list[str]) -> dict[str, int]:
    """Count simple signs of extraction quality across all pages."""
    text = "\n".join(pages)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return {
        "pages": len(pages),
        "empty_pages": sum(1 for page in pages if not page.strip()),
        "words": len(text.split()),
        "hyphen_breaks": len(re.findall(r"\w-\n\w", text)),  # "follow-\nup"
        "ligatures": len(re.findall("[\ufb00-\ufb06]", text)),  # one-character "fi", "fl"
        "tiny_lines": sum(1 for line in lines if len(line) <= 2),  # broken vertical text
        "glued_words": len(re.findall(r"\b[A-Za-z]{25,}\b", text)),  # missing spaces
    }


def save_pages(pages: list[str], folder: Path) -> None:
    """Write page_<n>.txt files: the same format our loader already reads."""
    folder.mkdir(parents=True, exist_ok=True)
    for number, text in enumerate(pages, start=1):
        (folder / f"page_{number}.txt").write_text(text, encoding="utf-8")


EXTRACTORS: dict[str, Callable[[Path], list[str]]] = {
    "pypdf": extract_pypdf,
    "pymupdf": extract_pymupdf,
}


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/spike_pdf_extraction.py <file.pdf>")
        return 1
    pdf = Path(sys.argv[1])
    if not pdf.is_file():
        print(f"File not found: {pdf}")
        return 1

    for name, extract in EXTRACTORS.items():
        start = time.perf_counter()
        pages = extract(pdf)
        seconds = time.perf_counter() - start
        save_pages(pages, OUT_DIR / name)
        print(f"\n=== {name}: {seconds:.2f} s ===")
        for key, value in stats(pages).items():
            print(f"  {key:<14}{value:>8,}")  # left-align names, right-align numbers
    print(f"\nPage files saved under {OUT_DIR}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
