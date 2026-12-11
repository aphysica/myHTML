# ==============================================================================
# HTML LITE ( html1lite.py )
# Lightweight Scientific Markup Compiler -> KODE/body.html & KODE/index.html
# Developers: Alex and Gemini ( License: MIT )
# Version: 0.1.0
# ==============================================================================

import re
import time
import shutil
import argparse
import webbrowser
from pathlib import Path

def slugify(text: str) -> str:
    clean = re.sub(r"[^\w\s-]", "", text.lower()).strip()
    return re.sub(r"[\s_]+", "-", clean) or "sec"

def protect_inline_tokens(text: str) -> tuple[str, list[str]]:
    """Replaces $$...$$, $...$, and `...` with placeholders before inline formatting."""
    tokens = []

    def store(match):
        idx = len(tokens)
        tokens.append(match.group(0))
        return f"\x00TOK{idx}\x00"

    # Protect display math, inline math, and inline code
    text = re.sub(r"\$\$.*?\$\$", store, text, flags=re.DOTALL)
    text = re.sub(r"(?<!\\)\$[^\n$]+?(?<!\\)\$", store, text)
    text = re.sub(r"`([^`\n]+)`", lambda m: store(type("M", (), {"group": lambda self, i=0: f"<code>{m.group(1)}</code>"})()), text)
    return text, tokens

def restore_inline_tokens(text: str, tokens: list[str]) -> str:
    for idx, val in enumerate(tokens):
        text = text.replace(f"\x00TOK{idx}\x00", val)
    return text

def format_inline(text: str, refs: dict, notes_map: dict, bib_map: dict) -> str:
    text, tokens = protect_inline_tokens(text)

    # Bold & Italic
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)

    # Cross-references: @eq-01, @fig-01, @tab-01, @sec-intro
    def repl_ref(m):
        target = m.group(1)
        label = refs.get(target, target)
        return f'<a href="#{target}">{label}</a>'

    text = re.sub(r"@([a-zA-Z0-9_-]+)", repl_ref, text)

    # Footnotes: [^note-01]
    def repl_note(m):
        nid = m.group(1)
        num = notes_map.get(nid, "?")
        return f'<a href="#{nid}"><sup>[{num}]</sup></a>'

    text = re.sub(r"\[\^([a-zA-Z0-9_-]+)\]", repl_note, text)

    # Citations: [@ref-01]
    def repl_cite(m):
        cid = m.group(1)
        num = bib_map.get(cid, cid)
        return f'<a href="#{cid}">[{num}]</a>'

    text = re.sub(r"\[@([a-zA-Z0-9_-]+)\]", repl_cite, text)

    # Standard links: [label](url)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)

    return restore_inline_tokens(text, tokens)

def first_pass_index(lines: list[str]) -> tuple[dict, dict, dict, dict, dict]:
    """Scans document to assign sequential numbers to equations, figures, tables, notes, and citations."""
    refs = {}
    notes_def = {}
    notes_map = {}
    bib_def = {}
    bib_map = {}

    eq_count = fig_count = tab_count = note_count = bib_count = 0
    in_code = False

    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        # Footnote definitions: [^note-01]: Text
        m_note = re.match(r"^\[\^([a-zA-Z0-9_-]+)\]:\s*(.+)$", s)
        if m_note:
            nid, content = m_note.group(1), m_note.group(2)
            if nid not in notes_map:
                note_count += 1
                notes_map[nid] = f"N{note_count:02d}"
            notes_def[nid] = content
            continue

        # Bibliography definitions: [@ref-01]: Citation text
        m_bib = re.match(r"^\[@([a-zA-Z0-9_-]+)\]:\s*(.+)$", s)
        if m_bib:
            cid, content = m_bib.group(1), m_bib.group(2)
            if cid not in bib_map:
                bib_count += 1
                bib_map[cid] = f"R{bib_count:02d}"
            bib_def[cid] = content
            continue

        # Headings with optional {#sec-id}
        m_head = re.match(r"^(={2,4})\*?\s+(.+?)(?:\s+\{#([a-zA-Z0-9_-]+)\})?$", s)
        if m_head:
            title = m_head.group(2).strip()
            sec_id = m_head.group(3) or f"sec-{slugify(title)}"
            refs[sec_id] = title
            continue

        # Display equation with {#eq-id} (supports $$...$$ and \[...\])
        m_eq = re.search(r"(?:\$\$.+?\$\$|\\\[.+?\\\])\s*\{#(eq-[a-zA-Z0-9_-]+)\}", s)
        if m_eq:
            eq_count += 1
            refs[m_eq.group(1)] = f"({eq_count})"
            continue

        # Figure with {#fig-id}
        m_fig = re.match(r"^!\[(.*?)\]\((.+?)\)\s*\{#(fig-[a-zA-Z0-9_-]+)\}$", s)
        if m_fig:
            fig_count += 1
            refs[m_fig.group(3)] = f"Figure {fig_count}"
            continue

        # Table anchor line: {#tab-id}
        m_tab = re.match(r"^\{#(tab-[a-zA-Z0-9_-]+)\}$", s)
        if m_tab:
            tab_count += 1
            refs[m_tab.group(1)] = f"Table {tab_count}"
            continue

        # Register inline citation order if not yet registered
        for cid in re.findall(r"\[@([a-zA-Z0-9_-]+)\]", s):
            if cid not in bib_map:
                bib_count += 1
                bib_map[cid] = f"R{bib_count:02d}"

    return refs, notes_map, notes_def, bib_map, bib_def

def compile_lite_to_html(lite_text: str) -> str:
    lines = lite_text.splitlines()
    refs, notes_map, notes_def, bib_map, bib_def = first_pass_index(lines)

    out = [
        "<!-- ====================================================================== -->",
        "<!-- ZONE B: COMPILED FROM KODE/body.lite BY LITE/html1lite.py              -->",
        "<!-- ====================================================================== -->\n",
    ]

    in_code = False
    code_lang = ""
    code_buf = []

    in_box = False
    box_title = ""
    box_buf = []

    in_table = False
    table_id = ""
    table_rows = []

    list_type = None  # "ul" or "ol"
    p_buf = []
    fig_counter = 0

    def flush_p():
        nonlocal p_buf
        if p_buf:
            joined = " ".join(p_buf).strip()
            out.append(f"<p>{format_inline(joined, refs, notes_map, bib_map)}</p>")
            p_buf = []

    def flush_list():
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None

    def flush_table():
        nonlocal in_table, table_id, table_rows
        if not in_table:
            return
        id_attr = f' id="{table_id}"' if table_id else ""
        out.append('<div class="table-wrap">')
        out.append(f"  <table{id_attr}>")
        if table_rows:
            headers = [c.strip() for c in table_rows[0].strip("|").split("|")]
            out.append("    <thead>\n      <tr>")
            for h in headers:
                out.append(f"        <th>{format_inline(h, refs, notes_map, bib_map)}</th>")
            out.append("      </tr>\n    </thead>")
            body_start = 2 if len(table_rows) > 1 and set(table_rows[1].replace("|", "").replace("-", "").replace(":", "").strip()) == set() else 1
            if len(table_rows) > body_start:
                out.append("    <tbody>")
                for rline in table_rows[body_start:]:
                    cells = [c.strip() for c in rline.strip("|").split("|")]
                    out.append("      <tr>")
                    for c in cells:
                        out.append(f"        <td>{format_inline(c, refs, notes_map, bib_map)}</td>")
                    out.append("      </tr>")
                out.append("    </tbody>")
        out.append("  </table>\n</div>")
        in_table = False
        table_id = ""
        table_rows = []

    for line in lines:
        s = line.strip()

        # 1. Code fences ```lang
        if s.startswith("```"):
            flush_p()
            flush_list()
            flush_table()
            if not in_code:
                in_code = True
                code_lang = s[3:].strip()
                code_buf = []
            else:
                cls = f' class="language-{code_lang}"' if code_lang else ""
                escaped_code = "\n".join(code_buf).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                out.append(f"<pre><code{cls}>{escaped_code}</code></pre>")
                in_code = False
                code_lang = ""
            continue

        if in_code:
            code_buf.append(line)
            continue

        # 2. Theorem / Definition boxes ::: Theorem 1 ... :::
        if s.startswith(":::"):
            flush_p()
            flush_list()
            flush_table()
            if not in_box:
                in_box = True
                box_title = s[3:].strip() or "Theorem"
                box_buf = []
            else:
                inner = format_inline(" ".join(box_buf).strip(), refs, notes_map, bib_map)
                out.append(f'<div class="box-theorem" data-title="{box_title}">\n  {inner}\n</div>')
                in_box = False
                box_title = ""
            continue

        if in_box:
            box_buf.append(s)
            continue

        # Skip footnote and bibliography definition lines (rendered at end)
        if re.match(r"^\[\^([a-zA-Z0-9_-]+)\]:\s*", s) or re.match(r"^\[@([a-zA-Z0-9_-]+)\]:\s*", s):
            flush_p()
            flush_list()
            flush_table()
            continue

        # 3. Table anchor line {#tab-01} or pipe rows | a | b |
        m_tab_id = re.match(r"^\{#(tab-[a-zA-Z0-9_-]+)\}$", s)
        if m_tab_id:
            flush_p()
            flush_list()
            flush_table()
            in_table = True
            table_id = m_tab_id.group(1)
            continue

        if s.startswith("|") and s.endswith("|"):
            flush_p()
            flush_list()
            in_table = True
            table_rows.append(s)
            continue
        elif in_table:
            flush_table()

        # Blank line
        if not s:
            flush_p()
            flush_list()
            continue

        # 4. Headings: == Title, === Subtitle, ==* Unindexed
        m_head = re.match(r"^(={2,4})(\*?)\s+(.+?)(?:\s+\{#([a-zA-Z0-9_-]+)\})?$", s)
        if m_head:
            flush_p()
            flush_list()
            level = len(m_head.group(1))
            nop = ' class="nop"' if m_head.group(2) == "*" else ""
            title = m_head.group(3).strip()
            sec_id = m_head.group(4) or f"sec-{slugify(title)}"
            out.append(f'<h{level} id="{sec_id}"{nop}>{format_inline(title, refs, notes_map, bib_map)}</h{level}>')
            continue

        # 5. Horizontal rule ---
        if s == "---":
            flush_p()
            flush_list()
            out.append("<hr>")
            continue

        # 6. Blockquote > text
        if s.startswith("> "):
            flush_p()
            flush_list()
            quote_txt = format_inline(s[2:].strip(), refs, notes_map, bib_map)
            out.append(f"<blockquote><p>{quote_txt}</p></blockquote>")
            continue

        # 7. Display Math $$ ... $$ or \[ ... \] with optional {#eq-01}
        m_eq = re.match(r"^(\$\$.+?\$\$|\\\[.+?\\\])(?:\s*\{#(eq-[a-zA-Z0-9_-]+)\})?$", s)
        if m_eq:
            flush_p()
            flush_list()
            formula = m_eq.group(1)
            eq_id = m_eq.group(2)
            if eq_id and eq_id in refs:
                num_label = refs[eq_id]
                out.append(
                    f'<div class="eq-row" id="{eq_id}">\n'
                    f'  <div class="eq-body">{formula}</div>\n'
                    f'  <span class="eq-num">{num_label}</span>\n'
                    f'</div>'
                )
            else:
                out.append(f'<div class="math-block">{formula}</div>')
            continue

        # 8. Figure ![Caption](path.svg) {#fig-01}
        m_fig = re.match(r"^!\[(.*?)\]\((.+?)\)(?:\s*\{#(fig-[a-zA-Z0-9_-]+)\})?$", s)
        if m_fig:
            flush_p()
            flush_list()
            fig_counter += 1
            caption, src, fig_id = m_fig.group(1), m_fig.group(2), m_fig.group(3)
            id_attr = f' id="{fig_id}"' if fig_id else ""
            label = refs.get(fig_id, f"Figure {fig_counter}")
            out.append(
                f'<figure{id_attr}>\n'
                f'  <img src="{src}" alt="{caption}">\n'
                f'  <figcaption><strong>{label}:</strong> {format_inline(caption, refs, notes_map, bib_map)}</figcaption>\n'
                f'</figure>'
            )
            continue

        # 9. Unordered (- item) & Ordered (+ item) lists
        if s.startswith("- "):
            flush_p()
            if list_type != "ul":
                flush_list()
                list_type = "ul"
                out.append("<ul>")
            out.append(f"  <li>{format_inline(s[2:].strip(), refs, notes_map, bib_map)}</li>")
            continue

        if s.startswith("+ "):
            flush_p()
            if list_type != "ol":
                flush_list()
                list_type = "ol"
                out.append("<ol>")
            out.append(f"  <li>{format_inline(s[2:].strip(), refs, notes_map, bib_map)}</li>")
            continue

        # 10. Raw HTML passthrough (escape hatch for <svg>, <div class="web-only">, etc.)
        if s.startswith("<"):
            flush_p()
            flush_list()
            out.append(line)
            continue

        # Default: accumulate paragraph text
        flush_list()
        p_buf.append(s)

    flush_p()
    flush_list()
    flush_table()

    # Append auto-generated Notes section if footnotes exist
    if notes_map:
        out.append('\n<hr>\n<section id="sec-notes">\n  <h2 class="nop">Notes</h2>\n  <ol class="notes-list">')
        for nid, _ in notes_map.items():
            ntext = format_inline(notes_def.get(nid, ""), refs, notes_map, bib_map)
            out.append(f'    <li id="{nid}">{ntext}</li>')
        out.append("  </ol>\n</section>")

    # Append auto-generated Bibliography section if citations exist
    if bib_map:
        out.append('\n<section id="sec-biblio">\n  <h2 class="nop">References</h2>\n  <ol class="biblio-list">')
        for cid, _ in bib_map.items():
            btext = format_inline(bib_def.get(cid, f"Reference entry '{cid}' missing."), refs, notes_map, bib_map)
            out.append(f'    <li id="{cid}">{btext}</li>')
        out.append("  </ol>\n</section>")

    return "\n".join(out) + "\n"

def build_from_lite(lite_folder: Path, silent_if_unchanged: bool = False) -> Path:
    kode_folder = lite_folder.parent / "KODE"
    lite_file = kode_folder / "body.lite"
    body_file = kode_folder / "body.html"
    index_file = kode_folder / "index.html"
    model_file = lite_folder / "body_model.lite"

    kode_folder.mkdir(parents=True, exist_ok=True)

    if not lite_file.exists():
        if model_file.exists():
            shutil.copy2(model_file, lite_file)
            print(f"\n[INIT] Created '{lite_file}' from '{model_file.name}'.")
        else:
            lite_file.write_text("== Introduction\n\nWrite your article in HTML LITE here.\n", encoding="utf-8")
            print(f"\n[INIT] Created starter '{lite_file}'.")

    raw_lite = lite_file.read_text(encoding="utf-8")
    compiled_html = compile_lite_to_html(raw_lite)

    prev_body = body_file.read_text(encoding="utf-8") if body_file.exists() else ""
    if compiled_html != prev_body:
        body_file.write_text(compiled_html, encoding="utf-8")
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] [OK] Compiled 'KODE/body.lite' -> 'KODE/body.html'")

        if index_file.exists():
            idx_html = index_file.read_text(encoding="utf-8")
            h_end = "</" + "header>"
            a_end = "</" + "article>"
            if h_end in idx_html and a_end in idx_html:
                zone_a, rest = idx_html.split(h_end, 1)
                _, closing = rest.rsplit(a_end, 1)
                new_idx = f"{zone_a}{h_end}\n\n{compiled_html.strip()}\n\n    {a_end}{closing}"
                index_file.write_text(new_idx, encoding="utf-8")
                print(f"[{timestamp}] [OK] Assembled 'KODE/body.html' -> 'KODE/index.html'")
        else:
            print("[WARNING] 'KODE/index.html' not found yet. Run 'python ../DATA/html1data.py -i' to generate Zone A.")
    elif not silent_if_unchanged:
        print("[OK] 'KODE/body.html' is already up to date with 'KODE/body.lite'.")

    return index_file

def watch_lite(lite_folder: Path, open_browser: bool = False):
    index_file = build_from_lite(lite_folder, silent_if_unchanged=True)
    lite_file = lite_folder.parent / "KODE" / "body.lite"

    if open_browser and index_file.exists():
        webbrowser.open(index_file.resolve().as_uri())

    print(f"\n[WATCH] Watching '{lite_file}' for changes... (Press Ctrl+C to stop)\n")
    last_mtime = lite_file.stat().st_mtime

    try:
        while True:
            time.sleep(0.5)
            if lite_file.exists():
                current_mtime = lite_file.stat().st_mtime
                if current_mtime != last_mtime:
                    last_mtime = current_mtime
                    build_from_lite(lite_folder, silent_if_unchanged=True)
    except KeyboardInterrupt:
        print("\n[STOP] Watcher stopped.\n")

def main():
    parser = argparse.ArgumentParser(description="HTML LITE — Lightweight Markup Compiler (myHTML Suite)")
    parser.add_argument("-w", "--watch", action="store_true", help="Watch KODE/body.lite and auto-compile on save")
    parser.add_argument("-o", "--open", action="store_true", help="Open KODE/index.html in the default web browser")
    args = parser.parse_args()

    current_folder = Path(__file__).resolve().parent
    if args.watch:
        watch_lite(current_folder, open_browser=args.open)
    else:
        idx = build_from_lite(current_folder)
        if args.open and idx.exists():
            webbrowser.open(idx.resolve().as_uri())

if __name__ == "__main__":
    main()
