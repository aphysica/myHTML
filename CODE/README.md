# CODE — Semantic HTML5 Standard & Auditor (Zone B)

This folder defines the semantic HTML5 subset, cross-reference conventions, and quality auditor (**`html1check.py`**) for **Zone B** (the main body of a document in **myHTML Suite**).

Following these lightweight conventions ensures that every article is clean, mobile-friendly, W3C-valid, accessible, and 100% compatible with automated converters in **`MOVE/`** (LaTeX / Typst).

## Quick Usage (`html1check.py`)

Run the auditor before publishing to GitHub Pages or exporting to PDF:

* **Audit the full assembled document (`../KODE/index.html`):**
  ```bash
  python html1check.py
  ```
* **Audit only your active body draft (`../KODE/body.html`):**
  ```bash
  python html1check.py -b
  ```

### What `html1check.py` Verifies
1. **Zone A Integrity:** Confirms `<html lang="...">`, a single `<h1>` (`id="myTitle"`), and zero leftover control attributes (`data-req`, `data-nota`, etc.).
2. **Heading Hierarchy:** Ensures `<h1>` is never repeated in Zone B and no heading levels are skipped (e.g., jumping from `<h2>` to `<h4>`).
3. **Internal Cross-References & Duplicate IDs:** Checks that every `href="#target"` points to an existing `id="target"` and alerts on duplicate IDs.
4. **Clean Markup:** Warns if deprecated tags (`<font>`, `<center>`, `<u>`) or manual inline `style="..."` attributes appear in Zone B.
5. **MathJax Delimiter Balance:** Verifies that all display (`$$...$$`) and inline (`$...$`) math delimiters are properly closed.

## The 4 Golden Rules of `CODE/`

1. **Bounded Semantic Subset:** Use standard semantic HTML5 tags instead of nested `<div>` soup.
2. **Deterministic Anchor Prefixes:** Use clear ID prefixes for cross-references so both humans and `MOVE/` converters recognize them immediately:
   * Sections: `id="sec-..."`
   * Equations: `id="eq-01"`
   * Figures: `id="fig-01"`
   * Tables: `id="tab-01"`
   * Notes: `id="note-01"`
   * Bibliography entries: `id="ref-01"`
3. **Strict Separation of Web UI vs. Content:** Any interactive browser-only widget (such as `<details>`, `<canvas>`, or interactive scripts) must be wrapped inside `<div class="web-only">...</div>` so PDF converters ignore it cleanly.
4. **Zero Manual Inline Styles:** Never use `style="margin-top: 20px"` or `<br><br>` spacers in Zone B; all layout and typography come from the template stylesheet (`DATA/index_model.html`).

## Official Zone B Semantic Subset

| Category | Allowed HTML5 Tags & Classes | Role in Web & Converters (`MOVE/`) |
| :--- | :--- | :--- |
| **Sections** | `<section>`, `<h2>`, `<h3>`, `<h4>` *(add `class="nop"` to omit from TOC)* | Document outline and bookmarks. |
| **Text & Quotes** | `<p>`, `<br>`, `<strong>` / `<b>`, `<em>` / `<i>`, `<blockquote>`, `<hr>` | Body prose, intra-paragraph line breaks, emphasis, and block quotations. |
| **Lists** | `<ul>`, `<ol>`, `<li>` | Unordered and ordered lists. |
| **Inline Helpers** | `<a>`, `<sup>`, `<sub>`, `<span>`, `<code>` | Cross-references, superscripts/subscripts, and inline code. |
| **Equations** | `$...$` and `<div class="eq-row" id="eq-01"><div class="eq-body">$$...$$</div><span class="eq-num">(1)</span></div>` | MathJax rendering in browser; passed directly to LaTeX / Typst (`mitex`). |
| **Theorems** | `<div class="box-theorem" data-title="Theorem 1">...</div>` | Styled academic theorem/definition box; maps to theorem environments in PDF. |
| **Figures** | `<figure id="fig-01">`, `<img>`, `<svg>`, `<figcaption>` | Centered visual figures with semantic captions. |
| **Tables** | `<div class="table-wrap"><table id="tab-01">`, `<thead>`, `<tbody>`, `<tr>`, `<th>`, `<td>` | Booktabs-style scientific data tables. |
| **Code Blocks** | `<pre><code class="language-python">...</code></pre>` | Monospace source code blocks. |
| **Notes & Biblio** | `<ol class="notes-list">`, `<ol class="biblio-list">` | Endnotes (`#note-01`) and bibliography (`#ref-01`). |
| **Interactive Web** | `<div class="web-only">` *(wrapping `<video>`, `<audio>`, `<canvas>`, `<details>`, `<script>`)* | Active in web browsers; skipped by static PDF converters. |

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 0.1.0*

*License: MIT*
