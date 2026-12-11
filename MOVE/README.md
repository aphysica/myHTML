# MOVE — Universal Academic Exporters (LaTeX & Typst)

This folder contains the publication export engines (**`html2typst.py`** and **`html2latex.py`**) for **myHTML Suite**. Both converters read your self-contained document (`../KODE/index.html`) and generate clean, print-ready source files (`index.typ` and `index.tex`) without requiring any manual edits.

## Quick Usage

Run either converter from inside the `MOVE/` directory after building `../KODE/index.html`:

### 1. Export to Typst (`html2typst.py`)
* **Generate `MOVE/index.typ`:**
  ```bash
  python html2typst.py
  ```
* **Generate `MOVE/index.typ` and compile directly to `MOVE/index.pdf`** *(requires `typst` CLI)*:
  ```bash
  python html2typst.py --pdf
  ```

### 2. Export to LaTeX (`html2latex.py`)
* **Generate `MOVE/index.tex` (ready for Overleaf, MiKTeX, or TeX Live):**
  ```bash
  python html2latex.py
  ```
* **Generate `MOVE/index.tex` and compile directly to `MOVE/index.pdf`** *(requires `pdflatex`)*:
  ```bash
  python html2latex.py --pdf
  ```

## How `MOVE/` Maps Your Document

| myHTML Element (`KODE/index.html`) | Typst Output (`index.typ`) | LaTeX Output (`index.tex`) |
| :--- | :--- | :--- |
| **Zone A Metadata** (`myLang`, `myTitleHead`, `myAuthorHead`, etc.) | `#set document(...)`, `#set text(lang: ...)` | `\usepackage[...]{babel}`, `\hypersetup{pdftitle=..., pdfauthor=...}` |
| **Zone A Cover** (`myTitle`, `myAuthor`, `myOrcid`, `myDoi`, `myAbstract`, `myNotes`) | Styled cover header + abstract `#block` | Styled `flushleft` cover + `quote` abstract block |
| **Sections** (`<h2>`, `<h3>`, `<h4>`, `class="nop"`) | `= Title`, `== Subtitle`, `#heading(outlined: false)` | `\section*{Title}` + `\addcontentsline` (unless `nop`) |
| **Inline & Numbered Equations** (`$...$`, `.eq-row`) | Native Typst math (`$...$`) + `#grid` equation numbering | Preserved verbatim (`$...$`, `\begin{equation*}...\tag{1}\end{equation*}`) |
| **Theorems & Definitions** (`.box-theorem`) | Accent-bordered `#block` | `\begin{leftbar} ... \end{leftbar}` |
| **Figures & Diagrams** (`<figure>`, `<img>`, `<svg>`) | `#figure(image(...))` *(auto-extracts inline `<svg>`)* | `\begin{figure}\includegraphics{...}\end{figure}` *(supports `.pdf`, `.png`, `.jpg`)* |
| **Scientific Tables** (`<table>`) | Booktabs-style `#table` with `table.hline` | `\begin{tabular}` with `\toprule`, `\midrule`, `\bottomrule` |
| **Source Code** (`<pre><code>`) | Fenced code blocks | `\begin{verbatim} ... \end{verbatim}` |
| **Notes & Bibliography** (`.notes-list`, `.biblio-list`) | Linked `[N01]`, `[R01]` items with `<id>` labels | Linked `\item[{\textbf{[N01]}}]` with `\hypertarget` |
| **Web-Only Widgets** (`.toolbar`, `.web-only`, `<details>`, `<script>`) | Automatically ignored | Automatically ignored |

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 1.0.0*

*License: MIT*
