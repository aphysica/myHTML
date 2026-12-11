# ==============================================================================
# HTML TO TYPST ( html2typst.py )
# Universal Academic Converter (KODE/index.html -> MOVE/index.typ)
# Developers: Alex and Gemini ( License: MIT )
# Version: 1.0.0
# ==============================================================================

import re
import argparse
import subprocess
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

def escape_typst(text: str) -> str:
    """Escapes special Typst markup characters in plain prose."""
    replacements = [
        ("\\", "\\\\"),
        ("#", "\\#"),
        ("$", "\\$"),
        ("*", "\\*"),
        ("_", "\\_"),
        ("@", "\\@"),
        ("<", "\\<"),
        (">", "\\>"),
        ("[", "\\["),
        ("]", "\\]"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text

def latex_to_typst(latex: str) -> str:
    """Translates standard LaTeX math into native offline Typst math syntax."""
    s = latex.strip()
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")

    s = re.sub(r"\\text\{([^}]*)\}", r' "\1" ', s)
    s = re.sub(r"\\mathbf\{([^{}]+)\}", r" bold(\1) ", s)
    s = re.sub(r"\\vec\{([^{}]+)\}", r" arrow(\1) ", s)
    s = re.sub(r"\\dot\{([^{}]+)\}", r" dot(\1) ", s)
    s = re.sub(r"\\ddot\{([^{}]+)\}", r" dot.double(\1) ", s)
    s = re.sub(r"\\hat\{([^{}]+)\}", r" hat(\1) ", s)
    s = re.sub(r"\\bar\{([^{}]+)\}", r" macron(\1) ", s)

    for _ in range(4):
        new_s = re.sub(r"\\d?frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
        if new_s == s:
            break
        s = new_s

    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left[", "[").replace(r"\right]", "]")
    s = s.replace(r"\left\{", "{").replace(r"\right\}", "}")
    s = s.replace(r"\left|", "|").replace(r"\right|", "|")

    s = s.replace(r"\qquad", " quad quad ").replace(r"\quad", " quad ")
    s = s.replace(r"\,", " thin ").replace(r"\;", " med ")
    s = s.replace(r"\dots", "dots.h").replace(r"\cdots", "dots.c")
    s = s.replace(r"\mapsto", "arrow.r.bar").replace(r"\to", "arrow.r")
    s = s.replace(r"\partial", " partial ").replace(r"\nabla", " nabla ")
    s = s.replace(r"\varepsilon", " epsilon.alt ").replace(r"\varphi", " phi.alt ")
    s = s.replace(r"\infty", " infinity ").replace(r"\times", " times ")
    s = s.replace(r"\cdot", " dot.op ").replace(r"\pm", " plus.minus ")
    s = s.replace(r"\leq", "<=").replace(r"\geq", ">=").replace(r"\neq", "!=")
    s = s.replace(r"\approx", " approx ").replace(r"\equiv", " equiv ")
    s = s.replace(r"\int", " integral ").replace(r"\sum", " sum ").replace(r"\prod", " product ")

    s = re.sub(r"\\sqrt\{([^{}]+)\}", r" sqrt(\1) ", s)
    s = re.sub(r"\\([a-zA-Z]+)", r" \1 ", s)
    s = re.sub(r"([_^])\{([^{}]+)\}", r"\1(\2)", s)

    known = {"pi", "mu", "nu", "xi", "in", "to", "if", "or", "ln", "lg", "Re", "Im", "Pr", "op"}
    s = re.sub(
        r"\b([a-zA-Z])([a-zA-Z])\b",
        lambda m: m.group(0) if m.group(0) in known else f"{m.group(1)} {m.group(2)}",
        s,
    )
    return re.sub(r" {2,}", " ", s).strip()

def convert_inline_math(text: str) -> str:
    """Converts $$...$$, \\[...\\], $...$, and \\(...\\) into native Typst math while escaping prose."""
    pattern = r"(\$\$.*?\$\$|\\\[.*?\\\]|(?<!\\)\$[^\n$]+?(?<!\\)\$|\\\(.+?\\\))"
    parts = re.split(pattern, text, flags=re.DOTALL)
    out = []
    for part in parts:
        if part.startswith("$$") and part.endswith("$$") and len(part) >= 4:
            typ_math = latex_to_typst(part[2:-2])
            out.append(f"\n$ {typ_math} $\n")
        elif part.startswith("\\[") and part.endswith("\\]") and len(part) >= 4:
            typ_math = latex_to_typst(part[2:-2])
            out.append(f"\n$ {typ_math} $\n")
        elif part.startswith("$") and part.endswith("$") and len(part) >= 2:
            typ_math = latex_to_typst(part[1:-1])
            out.append(f"${typ_math}$")
        elif part.startswith("\\(") and part.endswith("\\)") and len(part) >= 4:
            typ_math = latex_to_typst(part[2:-2])
            out.append(f"${typ_math}$")
        else:
            out.append(escape_typst(part))
    return "".join(out)

def render_inline_nodes(tag) -> str:
    """Recursively converts inline HTML5 tags inside a paragraph or cell into Typst."""
    chunks = []
    for child in tag.children:
        if isinstance(child, NavigableString):
            chunks.append(convert_inline_math(str(child)))
            continue

        name = child.name
        if name in ("b", "strong"):
            chunks.append(f"*{render_inline_nodes(child)}*")
        elif name in ("i", "em"):
            chunks.append(f"_{render_inline_nodes(child)}_")
        elif name == "code":
            raw_code = child.get_text().replace("`", "\\`")
            chunks.append(f"`{raw_code}`")
        elif name == "sup":
            chunks.append(f"#super[{render_inline_nodes(child)}]")
        elif name == "sub":
            chunks.append(f"#sub[{render_inline_nodes(child)}]")
        elif name == "a":
            href = child.get("href", "").strip()
            label = render_inline_nodes(child)
            if href.startswith("#") and len(href) > 1:
                chunks.append(f"#link(<{href[1:]}>)[{label}]")
            elif href:
                safe_url = href.replace('"', '\\"')
                chunks.append(f'#link("{safe_url}")[{label}]')
            else:
                chunks.append(label)
        elif name == "br":
            chunks.append(" \\\n")
        else:
            chunks.append(render_inline_nodes(child))

    return "".join(chunks)

def extract_zone_a(soup: BeautifulSoup) -> dict:
    """Extracts official Zone A metadata and cover values from surviving DOM nodes."""
    za = {}
    html_tag = soup.find("html")
    za["myLang"] = html_tag.get("lang", "en").strip() if html_tag else "en"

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

def build_typst_header(za: dict) -> str:
    """Builds Typst document setup and academic cover from Zone A."""
    lang = za.get("myLang", "en")
    doc_title = (za.get("myTitleHead") or za.get("myTitle_plain") or "Untitled").replace('"', '\\"')
    doc_author = (za.get("myAuthorHead") or za.get("myAuthor_plain") or "").replace('"', '\\"')

    lines = [
        "// =============================================================================",
        "// Generated automatically by MOVE/html2typst.py (myHTML Suite)",
        "// =============================================================================",
        f'#set document(title: "{doc_title}", author: "{doc_author}")',
        f'#set text(lang: "{lang}", size: 11pt, font: "New Computer Modern")',
        '#set page(paper: "a4", margin: (x: 2.2cm, y: 2.4cm), numbering: "1")',
        "#set par(justify: true, leading: 0.65em)",
        "#show figure.caption: it => it.body",
        "",
        "// --- ZONE A: ACADEMIC COVER ---",
        "#align(left)[",
    ]

    if za.get("myTitle"):
        lines.append(f'  #text(18pt, weight: "bold", fill: rgb("#1b5e91"))[{za["myTitle"]}] \\')
    if za.get("mySubtitle"):
        lines.append(f'  #v(0.2em)\n  #text(12pt, fill: rgb("#555555"))[{za["mySubtitle"]}] \\')
    if za.get("myAuthor"):
        lines.append(f'  #v(0.6em)\n  #text(11.5pt, weight: "bold")[{za["myAuthor"]}] \\')
    if za.get("myAffiliation"):
        lines.append(f'  #text(9.5pt, fill: rgb("#555555"))[{za["myAffiliation"]}] \\')

    links_parts = []
    if za.get("myWebsite"):
        links_parts.append(f'#link("{za["myWebsite"]}")[Website]')
    if za.get("myEmail"):
        email_clean = za.get("myEmail_text") or za["myEmail"].replace("mailto:", "")
        links_parts.append(f'#link("{za["myEmail"]}")[{escape_typst(email_clean)}]')
    if za.get("myContact"):
        links_parts.append(f'#link("{za["myContact"]}")[Contact]')
    if za.get("myOrcid"):
        links_parts.append(f'#link("{za["myOrcid"]}")[ORCID]')
    if links_parts:
        lines.append(f'  #v(0.3em)\n  #text(9pt)[{" · ".join(links_parts)}] \\')

    if za.get("myLicense"):
        lines.append(f'  #text(9pt, fill: rgb("#555555"))[{za["myLicense"]}] \\')

    loc_parts = [za[k] for k in ("myDate", "myCity", "myCountry") if za.get(k)]
    if loc_parts:
        lines.append(f'  #text(9pt, fill: rgb("#555555"))[{" · ".join(loc_parts)}] \\')

    if za.get("myDoi"):
        doi_label = escape_typst(za.get("myDoi_text") or za["myDoi"])
        lines.append(f'  #text(9pt)[DOI: #link("{za["myDoi"]}")[{doi_label}]] \\')

    lines.append("]")

    if za.get("myAbstract") or za.get("myKeywords"):
        lines.append('#block(fill: rgb("#f8f9fa"), stroke: (left: 2.5pt + rgb("#0b57d0")), inset: 10pt, width: 100%)[')
        if za.get("myAbstract"):
            lines.append(f'  #text(9.5pt)[*Abstract:* {za["myAbstract"]}]')
        if za.get("myAbstract") and za.get("myKeywords"):
            lines.append("  #parbreak()")
        if za.get("myKeywords"):
            lines.append(f'  #text(9.5pt)[*Keywords:* {za["myKeywords"]}]')
        lines.append("]")

    if za.get("myNotes"):
        lines.append(f'#text(8.8pt, fill: rgb("#555555"))[{za["myNotes"]}]')

    lines.append('#line(length: 100%, stroke: 0.5pt + rgb("#dcdcdc"))')
    lines.append("#v(0.8em)\n")
    lines.append("// --- ZONE B: MAIN BODY ---")
    return "\n".join(lines)

def extract_display_typst(raw_text: str) -> str:
    txt = raw_text.strip()
    if txt.startswith("$$") and txt.endswith("$$"):
        txt = txt[2:-2].strip()
    elif txt.startswith("\\[") and txt.endswith("\\]"):
        txt = txt[2:-2].strip()
    return latex_to_typst(txt)

def convert_zone_b_element(el, out: list[str], kode_folder: Path):
    if isinstance(el, NavigableString):
        return

    classes = el.get("class") or []
    if any(c in ("toolbar", "controls", "web-only", "no-print", "only-mobile") for c in classes):
        return
    if el.name in ("script", "style", "button", "nav", "footer", "details", "video", "audio", "canvas"):
        return

    tag_id = el.get("id", "").strip()
    label_suffix = f" <{tag_id}>" if tag_id else ""

    if el.name == "section":
        if tag_id:
            out.append(f"#metadata(none) <{tag_id}>")
        for child in el.children:
            convert_zone_b_element(child, out, kode_folder)
        return

    if el.name in ("h2", "h3", "h4"):
        level = int(el.name[1]) - 1
        title = render_inline_nodes(el).strip()
        if "nop" in classes:
            out.append(f"\n#heading(level: {level}, outlined: false)[{title}]{label_suffix}\n")
        else:
            out.append(f"\n{'=' * level} {title}{label_suffix}\n")
        return

    if el.name == "p":
        txt = render_inline_nodes(el).strip()
        if txt:
            out.append(f"{txt}{label_suffix}\n")
        return

    if el.name == "blockquote":
        inner = render_inline_nodes(el).strip()
        out.append(f'#quote(block: true)[{inner}]\n')
        return

    if el.name == "hr":
        out.append('#line(length: 100%, stroke: 0.5pt + rgb("#dcdcdc"))\n')
        return

    # Numbered equation row (.eq-row)
    if el.name == "div" and "eq-row" in classes:
        body_div = el.find(class_="eq-body")
        num_span = el.find(class_="eq-num")
        typ_str = extract_display_typst(body_div.get_text() if body_div else el.get_text())
        num_str = escape_typst(num_span.get_text(strip=True)) if num_span else ""
        out.append(
            f"#grid(columns: (1fr, auto), align: (center + horizon, right + horizon), "
            f'[$ {typ_str} $], [#text(fill: rgb("#555555"))[{num_str}]]){label_suffix}\n'
        )
        return

    # Unnumbered display math block (.math-block)
    if el.name == "div" and "math-block" in classes:
        typ_str = extract_display_typst(el.get_text())
        out.append(f"$ {typ_str} ${label_suffix}\n")
        return

    # Theorem / Definition box (.box-theorem)
    if el.name == "div" and "box-theorem" in classes:
        box_title = escape_typst(el.get("data-title", "Theorem"))
        clone = BeautifulSoup(str(el), "html.parser").find("div")
        raw_inner = clone.decode_contents()
        raw_inner = re.sub(
            r"\$\$(.+?)\$\$",
            lambda m: f"\n$ {extract_display_typst(m.group(0))} $\n",
            raw_inner,
            flags=re.DOTALL,
        )
        inner_soup = BeautifulSoup(raw_inner, "html.parser")
        inner_typst = render_inline_nodes(inner_soup).strip()
        out.append(
            f'#block(fill: rgb("#f8f9fa"), stroke: (left: 2.5pt + rgb("#1b5e91")), inset: 10pt, width: 100%)[\n'
            f'  #text(weight: "bold", fill: rgb("#1b5e91"))[{box_title}] \\\n'
            f'  {inner_typst}\n'
            f']{label_suffix}\n'
        )
        return

    # Lists (ul / ol, including notes-list and biblio-list)
    if el.name in ("ul", "ol"):
        is_notes = "notes-list" in classes
        is_bib = "biblio-list" in classes
        marker = "-" if el.name == "ul" else "+"
        for idx, li in enumerate(el.find_all("li", recursive=False), start=1):
            li_id = li.get("id", "").strip()
            li_lbl = f" <{li_id}>" if li_id else ""
            li_txt = render_inline_nodes(li).strip()
            if is_notes:
                out.append(f"*[N{idx:02d}]* {li_txt}{li_lbl} \\\n")
            elif is_bib:
                out.append(f"*[R{idx:02d}]* {li_txt}{li_lbl} \\\n")
            else:
                out.append(f"{marker} {li_txt}{li_lbl}")
        out.append("")
        return

    # Figures
    if el.name == "figure":
        img = el.find("img")
        cap = el.find("figcaption")
        cap_txt = render_inline_nodes(cap).strip() if cap else ""
        if img and img.get("src"):
            src = img.get("src").strip()
            img_path = (kode_folder / src).resolve()
            if img_path.exists():
                out.append(f'#figure(image("{img_path.as_posix()}", width: 75%), caption: [{cap_txt}]){label_suffix}\n')
            else:
                out.append(f'#figure(rect(inset: 12pt)[Image not found: `{src}`], caption: [{cap_txt}]){label_suffix}\n')
        elif el.find("svg"):
            svg_tag = el.find("svg")
            svg_name = f"_fig_{tag_id or 'inline'}.svg"
            svg_out = Path(__file__).resolve().parent / svg_name
            svg_out.write_text(str(svg_tag), encoding="utf-8")
            out.append(f'#figure(image("{svg_name}", width: 70%), caption: [{cap_txt}]){label_suffix}\n')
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
        if tbl_id:
            out.append(f"#metadata(none) <{tbl_id}>")
        first_cells = rows[0].find_all(["th", "td"])
        cols = len(first_cells)
        out.append(f"#figure(\n  table(\n    columns: {cols},\n    stroke: none,")
        out.append("    table.hline(stroke: 1.2pt),")
        for r_idx, tr in enumerate(rows):
            cells = tr.find_all(["th", "td"])
            formatted = [f"[{render_inline_nodes(c).strip()}]" for c in cells]
            out.append(f"    {', '.join(formatted)},")
            if r_idx == 0 and tr.find("th"):
                out.append("    table.hline(stroke: 0.8pt),")
        out.append("    table.hline(stroke: 1.2pt),\n  )\n)\n")
        return

    # Code blocks (<pre><code>)
    if el.name == "pre":
        code_el = el.find("code")
        raw_code = code_el.get_text() if code_el else el.get_text()
        lang = ""
        if code_el and code_el.get("class"):
            for cls in code_el.get("class"):
                if cls.startswith("language-"):
                    lang = cls.replace("language-", "")
        fence = "`" * 3
        out.append(f"{fence}{lang}\n{raw_code.rstrip()}\n{fence}\n")
        return

    # Fallback container recursion
    if el.name == "div":
        for child in el.children:
            convert_zone_b_element(child, out, kode_folder)

def run_convert(move_folder: Path, compile_pdf: bool = False):
    kode_folder = move_folder.parent / "KODE"
    index_file = kode_folder / "index.html"
    typ_file = move_folder / "index.typ"
    pdf_file = move_folder / "index.pdf"

    if not index_file.exists():
        print(f"\n[ERROR] '{index_file}' not found. Build your HTML first.\n")
        exit(1)

    soup = BeautifulSoup(index_file.read_text(encoding="utf-8"), "html.parser")
    za = extract_zone_a(soup)

    out_lines = [build_typst_header(za)]

    header = soup.find("header")
    if header:
        for sib in header.find_next_siblings():
            convert_zone_b_element(sib, out_lines, kode_folder)

    typ_file.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"\n[OK] Exported '{index_file}' -> '{typ_file}'.")

    if compile_pdf:
        print(f"[TYPST] Compiling '{typ_file.name}' -> '{pdf_file.name}'...")
        res = subprocess.run(["typst", "compile", str(typ_file), str(pdf_file)])
        if res.returncode == 0:
            print(f"[OK] Generated PDF: '{pdf_file}'.\n")
        else:
            print("[ERROR] Typst compilation failed. Ensure 'typst' is installed (e.g., apk add typst).\n")

def main():
    parser = argparse.ArgumentParser(description="HTML TO TYPST — Academic Exporter (myHTML Suite)")
    parser.add_argument("--pdf", action="store_true", help="Also compile index.typ to index.pdf using Typst CLI")
    args = parser.parse_args()

    move_folder = Path(__file__).resolve().parent
    run_convert(move_folder, compile_pdf=args.pdf)

if __name__ == "__main__":
    main()

