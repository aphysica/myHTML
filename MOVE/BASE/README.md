# HTML5 to LaTeX Converter

A Python tool (`html2latex.py`) to convert scientific articles written in HTML5 + MathJax (`.html`) into LaTeX (`.tex`) following clear conventions.

The idea is to invert the usual workflow: write and review comfortably in HTML (on PC or mobile, with instant preview and formulas already written in LaTeX) and generate the `.tex` file whenever needed, without rewriting the document or relying on a reverse converter.

## Option 1: Use on Google Colab (Recommended — No Installation Required)
Ideal if you don't have Python installed on your computer or if you are working from a mobile device.

1. Open [Google Colab](https://colab.research.google.com/) and create a new notebook.
2. Paste the entire code of `html2latex.py` into a cell and press the **Play** button (▶).
3. Click the **Choose Files** button that will appear below and select your `.html` file.
4. Once finished, the `.tex` file will download automatically.

## Option 2: Use on Your Computer (Windows / Linux / Mac)

### Requirements (First time only)
You need **Python 3** and the `beautifulsoup4` library. If you don't have it yet, open a terminal and run:
```bash
pip install beautifulsoup4
```

### Conversion Steps
1. Save the web page you want to convert as **`index.html`**.
2. Place that **`index.html` file in the same folder** as `html2latex.py`.
3. Run the script (`python html2latex.py`).
4. The resulting `.tex` file will appear in that same folder.

## Compiling `.tex` to PDF
Once you have your `.tex` file, you can compile it into a final PDF on your PC using free distributions like **MiKTeX** or **TeX Live** (along with editors like **TeXstudio**), or do it quickly without installing anything directly in your browser on [Overleaf](https://overleaf.com).

## Supported HTML Conventions
* **Disciplined structure:** Uses clear, semantic HTML tags (`<h1>`, `<h2>`, `<h3>`, `<p>`, `<ul>`, `<li>`, `<a>`, etc.) instead of cluttered layouts.
* **Cover and metadata:** Automatically extracts title, author, license, ORCID, year, city, country, abstract, keywords, and notes using the IDs `myTitle`, `myName`, `myLicense`, `myOrcid`, `myYear`, `myCity`, `myCountry`, `myAbstract`, `myKeywords`, and `myNotes`.
* **PDF Bookmarks:** All `<h2>` and `<h3>` headings are automatically indexed in the PDF bookmark outline, except for those containing `class="nop"`.
* **Mathematics:** Preserves LaTeX blocks (`$...$`, `$$...$$`, `\(...\)`, `\[...\]`) processed with MathJax intact.

## Licenses

* **Content and article:** Distributed under the [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) license.
* **Tools and scripts (`/tools`):** Source code distributed under the [MIT](../tools/LICENSE) license.

---

> **Notice:** The development of the tools and scripts in the `tools/` folder has moved to its own dedicated repository: **[myHTML Suite](https://github.com/aphysica/myHTML/)**. This folder is kept temporarily for reference and will be removed in the next major update of the paper.

*Use script with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 0.0.2*
