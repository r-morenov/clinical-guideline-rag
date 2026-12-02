# ADR-0004: Use pypdf for PDF text extraction

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

Phase 2 extracts text page by page from public clinical guideline PDFs. Page numbers must be
kept, because every answer cites its source page. The repository is MIT-licensed.

Two candidates:

- **pypdf**: BSD-3-Clause licence, pure Python.
- **PyMuPDF**: GNU AGPL-3.0 (or a paid commercial licence from Artifex), built on the
  MuPDF C engine.

## Evidence

A spike (`scripts/spike_pdf_extraction.py`) ran both libraries on the VA/DoD CKD guideline
(2025, 198 pages), using the versions available on PyPI on 2026-12-01.

| Measure | pypdf | PyMuPDF |
|---|---|---|
| Time for all pages | 7.8 s | 0.4 s |
| Words | 76,752 | 76,751 |
| Empty pages | 0 | 0 |
| Hyphenated line breaks | 211 | 208 |
| Ligature characters | 0 | 0 |
| Glued words (25+ letters) | 1 | 1 |
| Lines of 1–2 characters | 25 | 607 |

The 607 short lines from PyMuPDF were layout, not errors: mostly bullets on their own line
(285), invisible whitespace lines (129) and table numbers.

On a recommendations table with rotated text (page 33), both libraries kept the rows in
reading order, with each recommendation next to its number, strength and category. Only the
line breaks differed, and they disappear when whitespace is normalized.

## Decision

Use **pypdf**. Text quality on our corpus was equivalent, so licence and simplicity decided.

All PDF reading will sit behind one function in the ingestion module. The rest of the code
only sees a list of page texts, so the library can be swapped by changing that function.

## Alternatives considered

- **PyMuPDF**: about 18 times faster, with richer layout and table-detection tools. Rejected
  because quality was equivalent on our guideline, and its AGPL licence would require anyone
  shipping the combined application, including as a web service, to publish their source or
  buy a commercial licence.

## Consequences

- Positive: a permissive licence compatible with MIT; a pure-Python install, simpler in
  Docker and CI.
- Negative: slower, which is acceptable for a few documents ingested once. No positional or
  table tools, so repeated headers and footers will be removed by detecting lines that repeat
  across pages, not by their position on the page.
- Shared with either library: footnote letters glued to words (for example "Strengtha"),
  repeated headers and footers, and invisible whitespace. These are handled in cleaning.

## Revisit if

- Phase 6 evaluation traces wrong answers to extraction errors.
- The Phase 7 agent needs tables as structured fields (number, strength, category).
- A new guideline in the corpus extracts poorly with pypdf.