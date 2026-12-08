# myHTML Suite

**An HTML-first workflow and toolkit for scientific writing.**

`myHTML` is both a publishing philosophy and a lightweight suite of tools designed to invert the traditional academic workflow. Instead of writing in rigid print-oriented formats (like LaTeX or Word) and struggling to adapt them to the web, `myHTML` establishes **semantic HTML5 + MathJax** as the single native source of truth—delivering an interactive, responsive web publication out of the box, while exporting cleanly to **LaTeX** and **Typst** when a PDF is required.

---

## Why HTML-First?

* **Live & Interactive by Nature:** Modern scientific communication benefits from responsive layouts, dark/light reading modes, instant browser previews (on PC or mobile), and native support for interactive media, audio, video, and web discussions—things static PDFs cannot offer.
* **MathJax Ready:** Equations are already written in standard LaTeX syntax (`$...$` and `$$...$$`). When exporting to `.tex` or `.typ`, mathematical blocks pass through intact without fragile translation layers.
* **No Reverse-Conversion Nightmares:** Converting complex LaTeX macros into clean HTML is notoriously error-prone. Going from disciplined, semantic HTML5 to LaTeX or Typst is predictable, fast, and reliable.

---

## Repository Architecture

The repository is organized around **four core pillars** (`CODE`, `DATA`, `LITE`, `MOVE`) and an active user workspace (`KODE`):

```text
myHTML/
├── CODE/       # HTML5 standard, semantic conventions, cross-references & .bib rules
├── DATA/       # Zone A tools: templates (index_model.html), myData.txt & html1data.py
├── LITE/       # Lightweight markup syntax (in roadmap) for distraction-free writing
├── MOVE/       # Export engines: converters from HTML to LaTeX (.tex) and Typst (.typ)
├── KODE/       # Active workspace (created automatically) holding your live index.html
├── LICENSE
└── README.md
```

### Understanding `CODE` vs. `KODE`
* **`CODE/`** contains the **rules, specifications, and reference standards** of the language (how to structure HTML5, validate markup, and handle citations). You do not edit your articles here.
* **`KODE/`** is your **personal active workspace**. It keeps your working files isolated from the system tools and holds your single live source file (`index.html`).

### Note: Optional `SAVE/` Backup Folder
* **`SAVE/`** is an optional personal folder (following the same 4-letter convention and alphabetical workflow: `DATA` → `KODE` → `MOVE` → `SAVE`) that you can create in your workspace—outside `CODE/` and `KODE/`—to store vital assets, snapshots, and manual backups of your project.

### Extensible Architecture (The `my...` Ecosystem)
* Although this repository implements the workflow for HTML5 (**myHTML Suite**), the underlying four-pillar architecture (`CODE`, `DATA`, `LITE`, `MOVE`), workspace layout (`KODE`, `SAVE`), and `my...` identifier standard are designed as a universal, language-agnostic framework. The exact same methodology and structure apply directly to future sister suites such as **myLaTeX Suite** (*myTeX Suite*), **myTypst Suite** (*myTyp Suite*), and other publishing formats.

---

## Quick Start

Try the Zone A workflow in under 30 seconds:

```bash
# 1. Clone the repository and enter the DATA folder
git clone https://github.com/aphysica/myHTML
cd myHTML/DATA

# 2. Extract default fields from index_model.html into data.txt
python html1data.py -e

# 3. Inject data.txt into a live W3C-valid KODE/index.html
python html1data.py -i
```

*(Note: If `KODE/index.html` already exists, `html1data.py -i` will prompt for confirmation before overwriting and automatically save a timestamped backup `index_html1data_YYYYMMDD_HHMMSS.bak`).*

---

## Workflow (`DATA` → `KODE` → `MOVE`)

Every document is divided into two clear zones: **Zone A** (metadata, `<head>`, and cover elements identified by `id="my..."`) and **Zone B** (the main body of the article).

The folder names follow the exact alphabetical order of your daily workflow:

1. **`DATA/` — Prepare Metadata & Cover (Zone A)**
   * Run `python html1data.py -e` to extract the required and optional `my...` fields from a template model (`index_model.html`) into `data.txt`.
   * Fill in your article details in `data.txt` (using shortcuts like `!` or `!2` to pull reusable personal info such as your author name, ORCID, or license from `myData.txt`).
   * Run `python html1data.py -i` to validate all required fields and generate your ready-to-edit `KODE/index.html`.

2. **`KODE/` — Write the Body (Zone B)**
   * Open `KODE/index.html` and write your sections, paragraphs, lists, and MathJax equations following the clean semantic conventions documented in `CODE/` (or using `LITE/` once released).
   * Preview your work directly in any web browser.

3. **`MOVE/` — Export to Print Formats**
   * Run the conversion scripts in `MOVE/` (such as `html2latex.py` or `html2typst.py`) against `KODE/index.html` to generate clean `.tex` or `.typ` source files ready to compile into PDF.

---

## Requirements

* **Python 3.8+**
* **BeautifulSoup 4** (`pip install beautifulsoup4` or `apk add py3-beautifulsoup4` on Alpine Linux)
* *(Optional)* A local TeX distribution (**TeX Live**, **MiKTeX**), **Typst**, or **Overleaf** to compile exported files into PDF.

---

## Project Status & License

* **Status:** Active early development (`DATA` module operational; `CODE` standards and `MOVE` universal converters in progress).
* **License:** Source code and tools are distributed under the [MIT License](LICENSE).

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 0.1.0*
