# myHTML Suite

**An HTML-first scientific authoring and publishing toolkit.**

`myHTML` reverses the usual academic publishing pipeline. Rather than drafting in print-bound tools and struggling to adapt them for browsers, you write once in clean semantic HTML5 with MathJax—or in plain-text HTML LITE—to publish immediately on the web and export cleanly to LaTeX or Typst when a PDF is needed.

## Core Advantages

* **Interactive Web Output:** Responsive typography, light/dark reading themes, instant mobile/desktop previews, and native support for interactive media (`<svg>`, `<details>`, `<canvas>`) that static PDFs cannot offer.
* **Native MathJax & LaTeX Equations:** Formulas use standard `$...$` and `$$...$$` delimiters, passing straight into `.tex` and `.typ` exports without fragile conversions.
* **Clean Forward Compilation:** Moving from disciplined HTML5 to LaTeX or Typst is fast and deterministic, avoiding reverse-conversion errors.

## Repository Layout

The toolkit is structured around **four system modules** (`CODE`, `DATA`, `LITE`, `MOVE`) and an **authoring workspace** (`KODE`):

```text
myHTML/
├── DATA/       # Zone A metadata & cover manager (html1data.py, index_model.html, myData_model.txt)
├── KODE/       # Active workspace (body.html, body.lite, index.html, html1kode.py)
├── CODE/       # Semantic HTML5 specification & cross-reference auditor (html1check.py)
├── LITE/       # Lightweight plain-text markup compiler (html1lite.py, body_model.lite)
├── MOVE/       # Academic print exporters (html2typst.py, html2latex.py)
├── LICENSE
└── README.md
```

* **`CODE/` vs. `KODE/`:** `CODE/` stores language specifications and validation rules (read-only reference), whereas `KODE/` holds your active manuscript files (`body.lite`, `body.html`, and assembled `index.html`).
* **Optional `SAVE/` Folder:** Create `SAVE/` alongside the main directories (`DATA` → `KODE` → `MOVE` → `SAVE`) for personal snapshots and manual project archives.

## Quick Start

1. **Configure Zone A (Metadata & Cover):**
   Copy `DATA/myData_model.txt` to `DATA/myData.txt`, fill in your personal details, and run:
   ```bash
   cd ../DATA
   python html1data.py -e
   python html1data.py -i
   ```

2. **Author Zone B (Body Content):**
   Edit `KODE/body.lite` in plain text (or `KODE/body.html` directly) and assemble with live preview:
   ```bash
   cd ../LITE
   python html1lite.py -w -o
   ```

3. **Validate & Export to PDF:**
   Audit cross-references and math balance, then export to Typst or LaTeX:
   ```bash
   cd ../CODE
   python html1check.py
   cd ../MOVE
   python html2typst.py --pdf
   python html2latex.py
   ```

## Daily Workflow (DATA -> KODE -> MOVE)

Every document is split into **Zone A** (`<html>`, `<head>`, and cover tags inside `<header>`) and **Zone B** (the main body after `</header>`):

1. **DATA/:** Extracts (`-e`), validates (`-c`), injects (`-i`), or updates (`-u`) Zone A metadata without touching Zone B, auto-generating Google Scholar/Zotero `citation_*` tags.
2. **KODE/ & LITE/:** Compiles `body.lite` into semantic HTML5 (`body.html`) and merges it into `index.html` with live file watching (`-w`).
3. **CODE/:** Audits `index.html` (`html1check.py`) for heading hierarchy, broken `#id` links, and unclosed math delimiters.
4. **MOVE/:** Exports `KODE/index.html` into print-ready Typst (`index.typ`) or LaTeX (`index.tex`).

## Requirements & License

* **Python 3.8+** and **BeautifulSoup 4** (`pip install beautifulsoup4` or `apk add py3-beautifulsoup4` on Alpine Linux).
* *(Optional)* **Typst**, **TeX Live / MiKTeX**, or **Overleaf** to compile PDFs.
* Distributed under the **MIT License**.

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 1.0.0*

*License: MIT*
