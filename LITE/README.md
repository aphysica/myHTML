# LITE — Lightweight Scientific Markup Syntax (Zone B)

This folder provides **`HTML LITE`** (`html1lite.py`), an optional distraction-free markup compiler inspired by Markdown and Typst. It lets you write **Zone B** in plain text (`../KODE/body.lite`) without manually typing HTML tags, compiling directly into valid semantic HTML5 (`../KODE/body.html` and `../KODE/index.html`).

## Quick Usage (`html1lite.py`)

1. **Compile `../KODE/body.lite` into `../KODE/body.html` and `../KODE/index.html`:**
   ```bash
   python html1lite.py
   ```
   *(If `../KODE/body.lite` does not exist yet, it is initialized automatically from `body_model.lite`).*

2. **Compile and open in browser (`-o`):**
   ```bash
   python html1lite.py -o
   ```

3. **Live-watch mode (`-w`):**
   ```bash
   python html1lite.py -w -o
   ```
   *(Automatically recompiles whenever you save `../KODE/body.lite`).*

## Syntax Cheat Sheet (`body.lite`)

| Element | Syntax in `body.lite` | Compiled HTML5 Output |
| :--- | :--- | :--- |
| **Section / Subsection** | `== Title {#sec-id}` / `=== Subtitle` *(use `==*` for `class="nop"`)* | `<h2 id="sec-id">Title</h2>` / `<h3>Subtitle</h3>` |
| **Bold / Italic / Code** | `**bold**`, `*italic*`, `` `code` `` | `<strong>`, `<em>`, `<code>` |
| **Unordered / Ordered List** | `- Item` / `+ Step` | `<ul><li>...</li></ul>` / `<ol><li>...</li></ol>` |
| **Blockquote & Divider** | `> Quote text` and `---` | `<blockquote><p>...</p></blockquote>` and `<hr>` |
| **Inline & Display Math** | `$E = mc^2$` and `$$ F = ma $$ {#eq-01}` | Preserved intact for MathJax; numbered equations render in `.eq-row` |
| **Theorem / Definition Box** | `::: Theorem 1` ... `:::` | `<div class="box-theorem" data-title="Theorem 1">...</div>` |
| **Figure with Caption** | `![Caption text](fig1.svg) {#fig-01}` | `<figure id="fig-01"><img ...><figcaption>...</figcaption></figure>` |
| **Scientific Table** | `{#tab-01}` followed by `\| Col 1 \| Col 2 \|` rows | `<div class="table-wrap"><table id="tab-01">...</table></div>` |
| **Cross-References** | `@eq-01`, `@fig-01`, `@tab-01`, `@sec-intro` | Automatic numbered links (`<a href="#eq-01">(1)</a>`, `Figure 1`, etc.) |
| **Footnotes & Citations** | `[^note-01]` + `[^note-01]: Text` / `[@ref-01]` + `[@ref-01]: Entry` | Auto-numbered `[N01]`, `[R01]` links and end-of-document lists |
| **Raw HTML Escape Hatch** | Any block starting with `<` (e.g., `<svg>`, `<div class="web-only">`) | Passed through untouched |

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 0.1.0*

*License: MIT*
