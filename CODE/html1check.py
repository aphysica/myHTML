# ==============================================================================
# HTML CODE ( html1check.py )
# Semantic HTML5 & Cross-Reference Auditor for myHTML Suite
# Developers: Alex and Gemini ( License: MIT )
# Version: 0.1.0
# ==============================================================================

import re
import argparse
from pathlib import Path
from bs4 import BeautifulSoup

DEPRECATED_TAGS = {"font", "center", "u", "strike", "big", "marquee"}
SVG_TAGS = {"svg", "g", "path", "line", "rect", "circle", "ellipse", "polygon", "polyline", "text", "defs", "marker"}

def check_math_balance(text: str) -> tuple[bool, bool]:
    """Returns (display_ok, inline_ok) checking $$ and $ balance outside escaped \\$."""
    cleaned = re.sub(r"\\\$", "", text)
    display_count = cleaned.count("$$")
    display_ok = (display_count % 2 == 0)

    without_display = cleaned.replace("$$", "")
    inline_count = without_display.count("$")
    inline_ok = (inline_count % 2 == 0)
    return display_ok, inline_ok

def audit_html(target_file: Path, body_only: bool = False):
    if not target_file.exists():
        print(f"\n[ERROR] File not found: '{target_file}'.\n")
        exit(1)

    raw_html = target_file.read_text(encoding="utf-8")
    soup = BeautifulSoup(raw_html, "html.parser")

    errors = []
    warnings = []

    # 1. Zone A checks (only when auditing full index.html)
    if not body_only:
        html_tag = soup.find("html")
        if not html_tag or not html_tag.get("lang", "").strip():
            errors.append("Zone A: Missing 'lang' attribute on <html> tag.")

        h1_tags = soup.find_all("h1")
        if len(h1_tags) != 1:
            errors.append(f"Zone A: Expected exactly 1 <h1> tag, found {len(h1_tags)}.")
        elif h1_tags[0].get("id") != "myTitle":
            warnings.append("Zone A: Single <h1> does not have id='myTitle'.")

        leftover_attrs = ["data-req", "data-note", "data-nota", "data-desc"]
        for attr in leftover_attrs:
            for tag in soup.find_all(attrs={attr: True}):
                errors.append(f"Zone A: Unstripped control attribute '{attr}' found on <{tag.name}>.")

    # Define Zone B scope
    if body_only:
        zone_b = soup
    else:
        article = soup.find("article")
        header = soup.find("header")
        if article and header:
            zone_b = BeautifulSoup("", "html.parser")
            for sib in header.find_next_siblings():
                zone_b.append(sib.__copy__())
        else:
            zone_b = soup.find("body") or soup

    # 2. Duplicate IDs & Internal Links (#target) across entire document
    seen_ids = set()
    for tag in soup.find_all(id=True):
        ident = tag.get("id").strip()
        if ident in seen_ids:
            errors.append(f"Duplicate ID detected: id='{ident}'.")
        seen_ids.add(ident)

    for link in soup.find_all("a", href=True):
        href = link.get("href").strip()
        if href.startswith("#") and len(href) > 1:
            target_id = href[1:]
            if target_id not in seen_ids:
                errors.append(f"Broken internal link: href='{href}' points to missing id='{target_id}'.")

    # 3. Heading hierarchy in Zone B
    last_level = 1
    for heading in zone_b.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
        level = int(heading.name[1])
        title_preview = heading.get_text(" ", strip=True)[:40]
        if level == 1:
            errors.append(f"Zone B: <h1> is reserved for Zone A cover ('{title_preview}'). Use <h2> instead.")
        elif level > last_level + 1:
            warnings.append(f"Zone B: Heading level skipped (<h{last_level}> -> <h{level}> at '{title_preview}').")
        last_level = level

    # 4. Deprecated tags & manual inline styles in Zone B
    for tag in zone_b.find_all(True):
        if tag.name in DEPRECATED_TAGS:
            warnings.append(f"Zone B: Deprecated/presentational tag <{tag.name}> used. Prefer semantic HTML5/CSS.")
        if tag.has_attr("style") and tag.name not in SVG_TAGS:
            warnings.append(f"Zone B: Manual inline 'style' attribute on <{tag.name}>. Move styling to template CSS.")

    # 5. MathJax $ and $$ balance in Zone B text blocks
    for block in zone_b.find_all(["p", "li", "blockquote", "figcaption", "td", "th", "div"]):
        # Skip containers that wrap other checked blocks to avoid duplicate reports
        if block.name == "div" and block.find(["p", "li", "div"]):
            continue
        clone = BeautifulSoup(str(block), "html.parser")
        for code_el in clone.find_all(["pre", "code", "script", "style"]):
            code_el.decompose()
        txt = clone.get_text(" ")
        if "$" in txt:
            disp_ok, inl_ok = check_math_balance(txt)
            snippet = txt.strip()[:45].replace("\n", " ")
            if not disp_ok:
                errors.append(f"MathJax: Unclosed '$$' display math block near: \"{snippet}...\"")
            if not inl_ok:
                errors.append(f"MathJax: Unclosed '$' inline math delimiter near: \"{snippet}...\"")

    # Report
    print(f"\n================ myHTML CODE AUDIT ================")
    print(f"Target   : {target_file}")
    print(f"Errors   : {len(errors)}")
    print(f"Warnings : {len(warnings)}")
    print("===================================================")

    if errors:
        print("\n[ERRORS]")
        for err in errors:
            print(f"  - {err}")

    if warnings:
        print("\n[WARNINGS]")
        for warn in warnings:
            print(f"  - {warn}")

    if not errors and not warnings:
        print("\n[OK] Document is 100% clean, semantic, and valid!\n")
    else:
        print()
        if errors:
            exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HTML CODE — Semantic & Cross-Reference Auditor (myHTML Suite)")
    parser.add_argument("-b", "--body", action="store_true", help="Audit ../KODE/body.html instead of ../KODE/index.html")
    args = parser.parse_args()

    code_folder = Path(__file__).resolve().parent
    kode_folder = code_folder.parent / "KODE"
    target = (kode_folder / "body.html") if args.body else (kode_folder / "index.html")

    audit_html(target, body_only=args.body)
