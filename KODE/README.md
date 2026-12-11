# KODE — Active Authoring Workspace (Zone B)

This folder is the active workspace where you write and preview your scientific document (**Zone B**) without touching metadata, CSS stylesheets, or cover markup (**Zone A**).

## Files in `KODE/`

* **`body_model.html` (Template):** Reference sample showcasing all supported academic HTML5 structures (numbered equations, theorems, SVG figures, booktabs tables, code blocks, notes, and bibliography).
* **`body.html` (Your Active Draft):** Your working content file. Edit this file directly—or compile into it from `body.lite` via `LITE/`.
* **`html1kode.py` (Zone B Assembler):** Merges `body.html` into `index.html` right below `</header>`, keeping **Zone A** untouched.
* **`index.html` (Final Output):** The complete, self-contained HTML5 document ready for browsers, GitHub Pages, and `MOVE/` converters.

## Quick Start Workflow

1. **Initialize Zone A (from `DATA/`):**
   ```bash
   python ../DATA/html1data.py -i
   ```
   *(Creates `KODE/index.html` with your cover and metadata).*

2. **Initialize and assemble Zone B (inside `KODE/`):**
   ```bash
   python html1kode.py -o
   ```
   *(If `body.html` does not exist yet, it is automatically created from `body_model.html`, assembled into `index.html`, and opened in your default browser).*

3. **Live-edit while writing:**
   ```bash
   python html1kode.py -w -o
   ```
   *(Watches `body.html` for changes and automatically updates `index.html` every time you save).*

4. **Update Zone A metadata later without losing your work:**
   If you update your DOI, date, or abstract in `DATA/data.txt`, run:
   ```bash
   python ../DATA/html1data.py -u
   ```
   This refreshes **Zone A** in `KODE/index.html` while preserving **Zone B** intact.

## Supported Academic Elements (`body_model.html`)

The default stylesheet in `DATA/index_model.html` provides clean, responsive formatting (light/dark mode and mobile-ready) for standard semantic HTML5:

* **Sections:** `<h2>`, `<h3>` (add `class="nop"` to exclude a heading from PDF bookmarks/TOC).
* **Numbered Equations:** `<div class="eq-row" id="eq-01"><div class="eq-body">$$ ... $$</div><span class="eq-num">(1)</span></div>`.
* **Theorems & Definitions:** `<div class="box-theorem" data-title="Theorem 1">...</div>`.
* **Figures & Diagrams:** `<figure id="fig-01"> ... <figcaption>...</figcaption></figure>`.
* **Scientific Tables:** `<div class="table-wrap"><table id="tab-01">...</table></div>` (styled with academic booktabs rules).
* **Source Code:** `<pre><code class="language-python">...</code></pre>`.
* **Interactive Web-Only Blocks:** Wrap browser-only `<details>`, `<canvas>`, or `<script>` widgets in `<div class="web-only">...</div>` so `MOVE/` converters can ignore them cleanly.
* **Notes & Bibliography:** Ordered lists (`<ol class="notes-list">` and `<ol class="biblio-list">`) with anchor IDs `#note-01` and `#ref-01`.

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 0.1.0*

*License: MIT*
