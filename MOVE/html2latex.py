# ==============================================================================
# HTML TO LATEX ( html2latex.py )
# Universal Academic Converter (KODE/index.html -> MOVE/index.tex)
# Developers: Alex and Gemini ( License: MIT )
# Version: 1.0.0
# ==============================================================================

import re
import argparse
import subprocess
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

BABEL_MAP = {
    "es": "spanish",
    "en": "english",
    "pt": "portuguese",
    "fr": "french",
    "de": "german",
    "it": "italian",
    "nl": "dutch",
    "ca": "catalan",
    "gl": "galician",
    "eu": "basque",
    "da": "danish",
    "sv": "swedish",
    "no": "norsk",
    "fi": "finnish",
    "pl": "polish",
    "cs": "czech",
    "ro": "romanian",
    "hu": "hungarian",
    "tr": "turkish",
}

def escape_latex(text: str) -> str:
    """Escapes special LaTeX characters in plain prose outside math delimiters."""
    text = text.replace("\u21a9", "[back]")
    replacements = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text

def convert_inline_math(text: str) -> str:
    """Preserves $$...$$, \\[...\\], $...$, and \\(...\\) verbatim while escaping prose."""
    pattern = r"(\$\$.*?\$\$|\\\[.*?\\\]|(?<!\\)\$[^\n$]+?(?<!\\)\$|\\\(.+?\\\))"
    parts = re.split(pattern, text, flags=re.DOTALL)
    out = []
    for part in parts:
        if part.startswith("$$") and part.endswith("$$") and len(part) >= 4:
            out.append(f"\n\\[\n{part[2:-2].strip()}\n\\]\n")
        elif part.startswith("\\[") and part.endswith("\\]") and len(part) >= 4:
            out.append(f"\n\\[\n{part[2:-2].strip()}\n\\]\n")
        elif part.startswith("$") and part.endswith("$") and len(part) >= 2:
            out.append(part)
        elif part.startswith("\\(") and part.endswith("\\)") and len(part) >= 4:
            out.append(part)
        else:
            out.append(escape_latex(part))
    return "".join(out)

def render_inline_nodes(tag) -> str:
    """Recursively converts inline HTML5 tags inside a paragraph or cell into LaTeX."""
    chunks = []
    for child in tag.children:
        if isinstance(child, NavigableString):
            chunks.append(convert_inline_math(str(child)))
            continue

        name = child.name
        if name in ("b", "strong"):
            chunks.append(f"\\textbf{{{render_inline_nodes(child)}}}")
        elif name in ("i", "em"):
            chunks.append(f"\\textit{{{render_inline_nodes(child)}}}")
        elif name == "code":
            raw_code = escape_latex(child.get_text())
            chunks.append(f"\\texttt{{{raw_code}}}")
        elif name == "sup":
            chunks.append(f"\\textsuperscript{{{render_inline_nodes(child)}}}")
        elif name == "sub":
            chunks.append(f"\\textsubscript{{{render_inline_nodes(child)}}}")
        elif name == "a":
            href = child.get("href", "").strip()
            label = render_inline_nodes(child)
            if href.startswith("#") and len(href) > 1:
                chunks.append(f"\\hyperlink{{{href[1:]}}}{{{label}}}")
            elif href:
                safe_url = href.replace("%", r"\%").replace("#", r"\#")
                chunks.append(f"\\href{{{safe_url}}}{{{label}}}")
            else:
                chunks.append(label)
        elif name == "br":
            chunks.append(" \\\\\n")
        else:
            chunks.append(render_inline_nodes(child))

    return "".join(chunks)

def extract_zone_a(soup: BeautifulSoup) -> dict:
    """Extracts official Zone A metadata and cover values from surviving DOM nodes."""
    za = {}
    html_tag = soup.find("html")
    za["myLang"] = html_tag.get("lang", "en").strip().lower() if html_tag else "en"

    for tag in soup.find_all(id=lambda x: x and x.startswith("my")):
        ident = tag.get("id")
        if tag.name == "meta":
            za[ident] = tag.get("content", "").strip()
        elif tag.name == "link":
            za[ident] = tag.get("href", "").strip()
        elif tag.name == "a":
            za[ident] = tag.get("href", "").strip()
            za[f"{ident}_text"] = tag.get_text(" ", strip=True)
        elif tag.name != "html":
            za[ident] = render_inline_nodes(tag).strip()
            za[f"{ident}_plain"] = tag.get_text(" ", strip=True)

    return za

def build_latex_preamble_and_cover(za: dict) -> str:
    """Builds LaTeX preamble and academic cover from Zone A."""
    lang_code = za.get("myLang", "en")
    babel_lang = BABEL_MAP.get(lang_code, "english")
    doc_title = escape_latex(za.get("myTitleHead") or za.get("myTitle_plain") or "Untitled")
    doc_author = escape_latex(za.get("myAuthorHead") or za.get("myAuthor_plain") or "")
    doc_subject = escape_latex(za.get("myDescriptionHead") or "")
    doc_keywords = escape_latex(za.get("myKeywordsHead") or "")

    lines = [
        "% ==============================================================================",
        "% Generated automatically by MOVE/html2latex.py (myHTML Suite)",
        "% ==============================================================================",
        r"\documentclass[11pt,a4paper]{article}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{lmodern}",
        f"\\usepackage[{babel_lang}]{{babel}}",
        r"\frenchspacing" if lang_code != "en" else r"%\frenchspacing",
        r"\usepackage{amsmath,amssymb}",
        r"\usepackage{graphicx}",
        r"\usepackage{booktabs}",
        r"\usepackage{xcolor}",
        r"\usepackage{framed}",
        r"\usepackage[margin=2.2cm]{geometry}",
        r"\usepackage[colorlinks=true,linkcolor=blue,urlcolor=blue,citecolor=blue]{hyperref}",
        "",
        r"\definecolor{myTitleColor}{HTML}{1B5E91}",
        r"\definecolor{myMutedColor}{HTML}{555555}",
        r"\renewenvironment{leftbar}{%",
        r"  \def\FrameCommand{{\color{myTitleColor}\vrule width 2.5pt}\hspace{10pt}}%",
        r"  \MakeFramed{\advance\hsize-\width\FrameRestore}}%",
        r"{\endMakeFramed}",
        "",
        r"\hypersetup{",
        f"  pdftitle={{{doc_title}}},",
        f"  pdfauthor={{{doc_author}}},",
        f"  pdfsubject={{{doc_subject}}},",
        f"  pdfkeywords={{{doc_keywords}}}",
        r"}",
        "",
        r"\begin{document}",
        "",
        "% --- ZONE A: ACADEMIC COVER ---",
        r"\begin{flushleft}",
    ]

    if za.get("myTitle"):
        lines.append(f"  {{\\LARGE\\bfseries\\color{{myTitleColor}} {za['myTitle']}}}\\\\[4pt]")
    if za.get("mySubtitle"):
        lines.append(f"  {{\\large\\color{{myMutedColor}} {za['mySubtitle']}}}\\\\[8pt]")
    if za.get("myAuthor"):
        lines.append(f"  {{\\large\\bfseries {za['myAuthor']}}}\\\\[2pt]")
    if za.get("myAffiliation"):
        lines.append(f"  {{\\small\\color{{myMutedColor}} {za['myAffiliation']}}}\\\\[6pt]")

    links_parts = []
    if za.get("myWebsite"):
        links_parts.append(f"\\href{{{za['myWebsite']}}}{{Website}}")
    if za.get("myEmail"):
        email_clean = escape_latex(za.get("myEmail_text") or za["myEmail"].replace("mailto:", ""))
        links_parts.append(f"\\href{{{za['myEmail']}}}{{{email_clean}}}")
    if za.get("myContact"):
        links_parts.append(f"\\href{{{za['myContact']}}}{{Contact}}")
    if za.get("myOrcid"):
        links_parts.append(f"\\href{{{za['myOrcid']}}}{{ORCID}}")
    sep = r" $\cdot$ "
    if links_parts:
        lines.append(f"  {{\\small {sep.join(links_parts)}}}\\\\[3pt]")

    if za.get("myLicense"):
        lines.append(f"  {{\\small\\color{{myMutedColor}} {za['myLicense']}}}\\\\[3pt]")

    loc_parts = [za[k] for k in ("myDate", "myCity", "myCountry") if za.get(k)]
    if loc_parts:
        lines.append(f"  {{\\small\\color{{myMutedColor}} {sep.join(loc_parts)}}}\\\\[3pt]")

    if za.get("myDoi"):
        doi_label = escape_latex(za.get("myDoi_text") or za["myDoi"])
        lines.append(f"  {{\\small DOI: \\href{{{za['myDoi']}}}{{{doi_label}}}}}\\\\[4pt]")

    lines.append(r"\end{flushleft}")

    if za.get("myAbstract") or za.get("myKeywords"):
        lines.append(r"\begin{quote}\small")
        if za.get("myAbstract"):
            lines.append(f"  \\textbf{{Abstract:}} {za['myAbstract']}")
        if za.get("myAbstract") and za.get("myKeywords"):
            lines.append(r"  \par\vspace{4pt}")
        if za.get("myKeywords"):
            lines.append(f"  \\textbf{{Keywords:}} {za['myKeywords']}")
        lines.append(r"\end{quote}")

    if za.get("myNotes"):
        lines.append(f"{{\\footnotesize\\color{{myMutedColor}} {za['myNotes']}}}\\par")

    lines.append(r"\vspace{4pt}\hrule\vspace{12pt}")
    lines.append("")
    lines.append("% --- ZONE B: MAIN BODY ---")
    return "\n".join(lines)

def extract_display_latex(raw_text: str) -> str:
    txt = raw_text.strip()
    if txt.startswith("$$") and txt.endswith("$$"):
        txt = txt[2:-2].strip()
    elif txt.startswith("\\[") and txt.endswith("\\]"):
        txt = txt[2:-2].strip()
    return txt

def convert_zone_b_element(el, out: list[str], kode_folder: Path):
    if isinstance(el, NavigableString):
        return

    classes = el.get("class") or []
    if any(c in ("toolbar", "controls", "web-only", "no-print", "only-mobile") for c in classes):
        return
    if el.name in ("script", "style", "button", "nav", "footer", "details", "video", "audio", "canvas"):
        return

    tag_id = el.get("id", "").strip()
    target_anchor = f"\\hypertarget{{{tag_id}}}{{}}" if tag_id else ""

    if el.name == "section":
        if tag_id:
            out.append(f"\\hypertarget{{{tag_id}}}{{}}")
        for child in el.children:
            convert_zone_b_element(child, out, kode_folder)
        return

    if el.name in ("h2", "h3", "h4"):
        sec_map = {"h2": "section", "h3": "subsection", "h4": "subsubsection"}
        cmd = sec_map[el.name]
        title = render_inline_nodes(el).strip()
        plain_title = escape_latex(el.get_text(" ", strip=True))
        if "nop" in classes:
            out.append(f"\n{target_anchor}\\{cmd}*{{{title}}}\n")
        else:
            out.append(f"\n{target_anchor}\\{cmd}*{{{title}}}\\addcontentsline{{toc}}{{{cmd}}}{{{plain_title}}}\n")
        return

    if el.name == "p":
        txt = render_inline_nodes(el).strip()
        if txt:
            out.append(f"{target_anchor}{txt}\n")
        return

    if el.name == "blockquote":
        inner = render_inline_nodes(el).strip()
        out.append(f"\\begin{{quote}}\n{inner}\n\\end{{quote}}\n")
        return

    if el.name == "hr":
        out.append("\\vspace{6pt}\\hrule\\vspace{6pt}\n")
        return

    # Numbered equation row (.eq-row)
    if el.name == "div" and "eq-row" in classes:
        body_div = el.find(class_="eq-body")
        num_span = el.find(class_="eq-num")
        latex_str = extract_display_latex(body_div.get_text() if body_div else el.get_text())
        num_str = num_span.get_text(strip=True).strip("()") if num_span else ""
        tag_part = f"\\tag{{{num_str}}}" if num_span else ""
        out.append(
            f"{target_anchor}\\begin{{equation*}}\n"
            f"  {latex_str} {tag_part}\n"
            f"\\end{{equation*}}\n"
        )
        return

    # Unnumbered display math block (.math-block)
    if el.name == "div" and "math-block" in classes:
        latex_str = extract_display_latex(el.get_text())
        out.append(f"{target_anchor}\\[\n  {latex_str}\n\\]\n")
        return

    # Theorem / Definition box (.box-theorem)
    if el.name == "div" and "box-theorem" in classes:
        box_title = escape_latex(el.get("data-title", "Theorem"))
        inner_tex = render_inline_nodes(el).strip()
        out.append(
            f"{target_anchor}\\begin{{leftbar}}\n"
            f"  \\textbf{{\\color{{myTitleColor}} {box_title}}}\\\\[4pt]\n"
            f"  {inner_tex}\n"
            f"\\end{{leftbar}}\n"
        )
        return

    # Lists (ul / ol, including notes-list and biblio-list)
    if el.name in ("ul", "ol"):
        is_notes = "notes-list" in classes
        is_bib = "biblio-list" in classes
        env = "itemize" if (el.name == "ul" or is_notes or is_bib) else "enumerate"
        out.append(f"\\begin{{{env}}}")
        for idx, li in enumerate(el.find_all("li", recursive=False), start=1):
            li_id = li.get("id", "").strip()
            li_anchor = f"\\hypertarget{{{li_id}}}{{}}" if li_id else ""
            li_txt = render_inline_nodes(li).strip()
            if is_notes:
                out.append(f"  \\item[{{\\textbf{{[N{idx:02d}]}}}}] {li_anchor}{li_txt}")
            elif is_bib:
                out.append(f"  \\item[{{\\textbf{{[R{idx:02d}]}}}}] {li_anchor}{li_txt}")
            else:
                out.append(f"  \\item {li_anchor}{li_txt}")
        out.append(f"\\end{{{env}}}\n")
        return

    # Figures
    if el.name == "figure":
        img = el.find("img")
        cap = el.find("figcaption")
        cap_txt = render_inline_nodes(cap).strip() if cap else ""
        out.append(f"\\begin{{figure}}[htbp]\n  \\centering\n  {target_anchor}")
        if img and img.get("src"):
            src = img.get("src").strip()
            img_path = (kode_folder / src).resolve()
            if img_path.exists() and img_path.suffix.lower() in (".pdf", ".png", ".jpg", ".jpeg"):
                out.append(f"  \\includegraphics[width=0.75\\textwidth]{{{img_path.as_posix()}}}")
            else:
                out.append(f"  \\fbox{{\\parbox{{0.7\\textwidth}}{{\\centering Image file: \\texttt{{{escape_latex(src)}}}}}}}")
        elif el.find("svg"):
            out.append(r"  \fbox{\parbox{0.7\textwidth}{\centering [Inline SVG diagram --- render via browser or Typst]}}")
        if cap_txt:
            out.append(f"\n  \\par\\vspace{{6pt}}{{\\small {cap_txt}}}")
        out.append("\\end{figure}\n")
        return

    # Tables (.table-wrap or direct <table>)
    if el.name == "div" and "table-wrap" in classes:
        tbl = el.find("table")
        if tbl:
            if tag_id and not tbl.get("id"):
                tbl["id"] = tag_id
            convert_zone_b_element(tbl, out, kode_folder)
        return

    if el.name == "table":
        rows = el.find_all("tr")
        if not rows:
            return
        tbl_id = el.get("id", "").strip() or tag_id
        tbl_anchor = f"\\hypertarget{{{tbl_id}}}{{}}" if tbl_id else ""
        first_cells = rows[0].find_all(["th", "td"])
        col_spec = "l" * len(first_cells)
        out.append(f"\\begin{{table}}[htbp]\n  \\centering\n  {tbl_anchor}")
        out.append(f"  \\begin{{tabular}}{{{col_spec}}}")
        out.append(r"    \toprule")
        for r_idx, tr in enumerate(rows):
            cells = tr.find_all(["th", "td"])
            formatted = [render_inline_nodes(c).strip() for c in cells]
            out.append(f"    {' & '.join(formatted)} \\\\")
            if r_idx == 0 and tr.find("th"):
                out.append(r"    \midrule")
        out.append(r"    \bottomrule")
        out.append("  \\end{tabular}\n\\end{table}\n")
        return

    # Code blocks (<pre><code>)
    if el.name == "pre":
        code_el = el.find("code")
        raw_code = code_el.get_text() if code_el else el.get_text()
        out.append(f"\\begin{{verbatim}}\n{raw_code.rstrip()}\n\\end{{verbatim}}\n")
        return

    # Fallback container recursion
    if el.name == "div":
        for child in el.children:
            convert_zone_b_element(child, out, kode_folder)

def run_convert(move_folder: Path, compile_pdf: bool = False):
    kode_folder = move_folder.parent / "KODE"
    index_file = kode_folder / "index.html"
    tex_file = move_folder / "index.tex"
    pdf_file = move_folder / "index.pdf"

    if not index_file.exists():
        print(f"\n[ERROR] '{index_file}' not found. Build your HTML first.\n")
        exit(1)

    soup = BeautifulSoup(index_file.read_text(encoding="utf-8"), "html.parser")
    za = extract_zone_a(soup)

    out_lines = [build_latex_preamble_and_cover(za)]

    header = soup.find("header")
    if header:
        for sib in header.find_next_siblings():
            convert_zone_b_element(sib, out_lines, kode_folder)

    out_lines.append(r"\end{document}")

    tex_file.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"\n[OK] Exported '{index_file}' -> '{tex_file}'.")

    if compile_pdf:
        print(f"[LATEX] Compiling '{tex_file.name}' -> '{pdf_file.name}'...")
        res = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-output-directory", str(move_folder), str(tex_file)])
        if res.returncode == 0:
            print(f"[OK] Generated PDF: '{pdf_file}'.\n")
        else:
            print("[ERROR] pdflatex compilation failed. Check index.log in MOVE/.\n")

def main():
    parser = argparse.ArgumentParser(description="HTML TO LATEX — Academic Exporter (myHTML Suite)")
    parser.add_argument("--pdf", action="store_true", help="Also compile index.tex to index.pdf using pdflatex")
    args = parser.parse_args()

    move_folder = Path(__file__).resolve().parent
    run_convert(move_folder, compile_pdf=args.pdf)

if __name__ == "__main__":
    main()

