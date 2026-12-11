# ==============================================================================
# HTML DATA ( html1data.py )
# Zone A Extractor, Validator & Injector for myHTML Suite
# Developers: Alex and Gemini ( License: MIT )
# Version: 0.2.0
# ==============================================================================

import re
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from bs4 import BeautifulSoup

# ==============================================================================
# 1. OFFICIAL IDENTIFIER STANDARD (ZONE A: HEADER & COVER)
# ==============================================================================
STANDARD_MY = {
    # Part 1: Top Metadata (<html> and <head>)
    "myLang": "Main language of the document (e.g., en, es, pt)",
    "myTitleHead": "Document title in browser tab and PDF metadata",
    "myAuthorHead": "Author name in <head> metadata and PDF properties",
    "myDescriptionHead": "Short summary for search engines and PDF subject",
    "myKeywordsHead": "Keywords in <head> metadata and PDF properties",
    "myRobotsHead": "Search engine control (binary): 00 (noindex/nofollow), 10 (index/nofollow), 01 (noindex/follow), 11 (index/follow)",
    "myCanonical": "Canonical URL of the article (avoids duplicate content)",
    "myAltDefault": "Default language URL of the article (hreflang x-default)",

    # Part 2: Visible Cover (<body> up to myNotes)
    "myTitle": "Main visible title of the document or article",
    "mySubtitle": "Visible subtitle below the main title",
    "myAuthor": "Full name of the author",
    "myAffiliation": "University, institution, or affiliation",
    "myWebsite": "Personal, lab, or project website URL",
    "myEmail": "Direct contact email address",
    "myContact": "Web contact form URL (anti-spam)",
    "myOrcid": "ORCID profile URL (e.g., https://orcid.org)",
    "myLicense": "Document license (e.g., Creative Commons Attribution 4.0)",
    "myDate": "Publication date, year, or version stamp (e.g., (2026), [2026-12], 2026-12-09)",
    "myCity": "City",
    "myCountry": "Country",
    "myDoi": "Article DOI URL or identifier (e.g., https://doi.org...)",
    "myAbstract": "Abstract or summary of the work",
    "myKeywords": "Visible keywords of the document",
    "myNotes": "Editorial notes, version, or cover remarks (end of Zone A)",
    "myOther": "Custom field defined by the template model",
}

ROBOTS_MAP = {
    "00": "noindex, nofollow",
    "10": "index, nofollow",
    "01": "noindex, follow",
    "11": "index, follow",
}

# ==============================================================================
# 2. HELPER FUNCTIONS
# ==============================================================================
def is_official_id(identifier: str) -> bool:
    if identifier in STANDARD_MY:
        return True
    if identifier.startswith("myOther_") and identifier.split("_", 1)[1].isdigit():
        return True
    if identifier.startswith("myAlt_") and len(identifier.split("_", 1)[1]) >= 2:
        return True
    return False

def get_base_description(identifier: str) -> str:
    if identifier in STANDARD_MY:
        return STANDARD_MY[identifier]
    if identifier.startswith("myOther_"):
        return STANDARD_MY["myOther"]
    if identifier.startswith("myAlt_"):
        lang_code = identifier.split("_", 1)[1]
        return f"Alternative language URL for '{lang_code}'"
    return "Custom identifier (outside official standard)"

def select_template(folder: Path) -> Path:
    templates = sorted(folder.glob("index_model.html"))
    if not templates:
        print("\n[ERROR] No 'index_model.html' template found in DATA/ folder.\n")
        exit(1)
    if len(templates) == 1:
        return templates[0]

    print("\n[SELECT] Available (index_model.html) templates:")
    for idx, tpl in enumerate(templates, start=1):
        print(f"   [{idx}] {tpl.name}")

    while True:
        choice = input("\nSelect template number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(templates):
            return templates[int(choice) - 1]
        print("[WARNING] Invalid option. Enter a number from the list.")

def find_personal_file(data_folder: Path) -> Path:
    personal_file = data_folder / "myData.txt"
    if not personal_file.exists():
        personal_file = data_folder.parent / "myData.txt"
    return personal_file

def parse_id_list(raw: str) -> set:
    if not raw:
        return set()
    return {item.strip() for item in raw.split(",") if item.strip()}

def read_data_file(file_path: Path) -> tuple[dict, dict]:
    """
    Returns (fields_dict, config_dict).
    Supports multiline values for 'my...' keys and single-line config keys
    (mode/modo, include_0, exclude_1, exclude_2).
    """
    if not file_path.exists():
        return {}, {}

    data = {}
    config = {}
    config_keys = {"mode", "modo", "include_0", "exclude_1", "exclude_2"}

    current_key = None
    line_buffer = list()

    for line in file_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            continue

        if "=" in line:
            possible_key = line.split("=", 1)[0].strip()
            if possible_key.startswith("my"):
                if current_key is not None:
                    data[current_key] = "\n".join(line_buffer).strip()
                key, val = line.split("=", 1)
                current_key = key.strip()
                line_buffer = [val]
                continue
            elif possible_key.lower() in config_keys:
                if current_key is not None:
                    data[current_key] = "\n".join(line_buffer).strip()
                    current_key = None
                    line_buffer = list()
                key, val = line.split("=", 1)
                config[key.strip().lower()] = val.strip()
                continue

        if current_key is not None:
            line_buffer.append(line)

    if current_key is not None:
        data[current_key] = "\n".join(line_buffer).strip()

    return data, config

def remove_element(tag):
    """Removes empty optional tags, their .my-box wrapper, and empty parent containers."""
    wrapper = tag.find_parent(class_="my-box")
    target = wrapper if wrapper else tag
    container = target.parent
    target.decompose()

    if container and container.name in ("p", "div") and not container.get_text(strip=True):
        container.decompose()

def should_autofill(identifier: str, is_required: bool, mode: int, config: dict) -> bool:
    if mode == 0:
        return identifier in parse_id_list(config.get("include_0", ""))
    elif mode == 1:
        excluded = parse_id_list(config.get("exclude_1", ""))
        return is_required and (identifier not in excluded)
    elif mode == 2:
        excluded = parse_id_list(config.get("exclude_2", ""))
        return identifier not in excluded
    return False

def build_zone_a_soup(template_file: Path, data: dict, personal_data: dict, personal_file: Path) -> tuple[BeautifulSoup, list[str], int]:
    """
    Populates Zone A tags on a fresh copy of index_model.html
    and auto-generates academic citation_* meta tags.
    """
    soup = BeautifulSoup(template_file.read_text(encoding="utf-8"), "html.parser")
    tags = soup.find_all(id=lambda x: x and x.startswith("my"))

    errors = list()
    resolved = {}
    injected_count = 0

    for tag in tags:
        identifier = tag.get("id")
        if not is_official_id(identifier):
            continue

        is_required = tag.get("data-req", "optional").strip().lower() == "required"
        value = data.get(identifier, "")

        # Resolve '!' or '!2', '!3' shortcuts from myData.txt
        if value.startswith("!"):
            suffix = value[1:].strip()
            if suffix == "" or suffix.isdigit():
                if not personal_file.exists():
                    errors.append(f"'{identifier}' uses '{value}', but 'myData.txt' was not found.")
                    continue
                personal_key = identifier if suffix == "" else f"{identifier}_{suffix}"
                if personal_key not in personal_data or not personal_data[personal_key]:
                    errors.append(f"'{identifier}' requests '{value}', but '{personal_key}' is missing or empty in 'myData.txt'.")
                    continue
                value = personal_data[personal_key]

        resolved[identifier] = value

        if is_required and not value:
            errors.append(f"Required field '{identifier}' is empty.")
            continue

        if tag.name == "html":
            if value:
                tag["lang"] = value
        elif tag.name == "meta":
            if not value:
                tag.decompose()
                continue
            if identifier == "myRobotsHead":
                if value in ROBOTS_MAP:
                    tag["content"] = ROBOTS_MAP[value]
                else:
                    errors.append(f"Invalid value '{value}' in 'myRobotsHead'. Use 00, 10, 01, or 11.")
                    continue
            else:
                tag["content"] = value
        elif tag.name == "link":
            if not value:
                tag.decompose()
                continue
            tag["href"] = value
        elif tag.name == "a":
            if value:
                final_href = f"mailto:{value}" if (identifier == "myEmail" and not value.startswith("mailto:")) else value
                tag["href"] = final_href
                if identifier == "myEmail":
                    tag.string = re.sub(r"^mailto:", "", value)
                elif identifier == "myDoi":
                    tag.string = re.sub(r"^https?://(dx\.)?doi\.org/", "", value)
                elif not tag.get_text(strip=True):
                    tag.string = value
            else:
                if tag.find_parent("body"):
                    remove_element(tag)
        else:
            tag.clear()
            if value:
                fragment = BeautifulSoup(value, "html.parser")
                tag.append(fragment)
            elif tag.find_parent("body"):
                remove_element(tag)

        if tag.attrs is not None:
            for attr in ["data-req", "data-note", "data-nota", "data-desc"]:
                if tag.has_attr(attr):
                    del tag[attr]

        if value:
            injected_count += 1

    # Auto-generate academic metadata (Google Scholar / Zotero / Mendeley)
    head_tag = soup.find("head")
    if head_tag and not errors:
        scholar_map = [
            ("citation_title", resolved.get("myTitle", "")),
            ("citation_author", resolved.get("myAuthor", "")),
            ("citation_publication_date", resolved.get("myDate", "").strip("()[] ")),
            ("citation_doi", re.sub(r"^https?://(dx\.)?doi\.org/", "", resolved.get("myDoi", ""))),
            ("citation_language", resolved.get("myLang", "")),
            ("citation_keywords", resolved.get("myKeywords", "")),
        ]
        first_script = head_tag.find(string=lambda s: s and "MathJax" in s) or head_tag.find("script")
        for meta_name, meta_val in scholar_map:
            if meta_val:
                new_meta = soup.new_tag("meta", attrs={"name": meta_name, "content": meta_val})
                if first_script:
                    first_script.insert_before(new_meta)
                    first_script.insert_before("\n")
                else:
                    head_tag.append(new_meta)
                    head_tag.append("\n")

    return soup, errors, injected_count

def format_final_html(soup: BeautifulSoup) -> str:
    raw_html = soup.decode(formatter="html5")
    clean_html = re.sub(r'\n(?:[ \t]*\n)+', '\n', raw_html)
    workspace_pad = "\n\n\n\n\n"
    clean_html = clean_html.replace("<!-- MYHTML_WORKSPACE -->", workspace_pad)
    return clean_html

# ==============================================================================
# 3. EXTRACTION MODE (-e): TEMPLATE (index_model.html) -> data.txt
# ==============================================================================
def run_extraction(data_folder: Path, no_desc: bool):
    template_file = select_template(data_folder)
    data_file = data_folder / "data.txt"

    # --- OVERWRITE PROTECTION FOR data.txt ---
    if data_file.exists():
        print(f"\n[WARNING] '{data_file.name}' already exists!")
        confirm = input("Do you want to overwrite it? (Type 'yes' to confirm): ").strip().lower()
        if confirm != "yes":
            print("\n[ABORTED] Operation cancelled. Existing 'data.txt' was NOT modified.\n")
            exit(0)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = data_folder / f"data_html1data_{timestamp}.bak"
        shutil.copy2(data_file, backup_file)
        print(f"[BACKUP] Previous version saved to '{backup_file.name}'.")
    # -----------------------------------------

    personal_file = find_personal_file(data_folder)
    personal_data, config = read_data_file(personal_file)
    raw_mode = config.get("mode") or config.get("modo") or "0"
    mode = int(raw_mode) if raw_mode in ("0", "1", "2") else 0

    soup = BeautifulSoup(template_file.read_text(encoding="utf-8"), "html.parser")
    tags = soup.find_all(id=lambda x: x and x.startswith("my"))

    req_pending = list()
    opt_pending = list()
    req_filled = list()
    opt_filled = list()
    non_official = list()
    other_without_note = list()
    nested_ids = list()
    required_count = 0
    autofilled_count = 0

    for tag in tags:
        identifier = tag.get("id")

        if not is_official_id(identifier):
            non_official.append(identifier)
            continue

        if tag.find_parent(id=lambda x: x and x.startswith("my") and x != "myLang"):
            nested_ids.append(identifier)

        req = tag.get("data-req", "optional").strip().lower()
        is_required = req == "required"
        if is_required:
            required_count += 1

        designer_note = (tag.get("data-note") or tag.get("data-nota") or "").strip()
        if (identifier == "myOther" or identifier.startswith("myOther_")) and not designer_note:
            other_without_note.append(identifier)

        description = get_base_description(identifier)
        if designer_note:
            description += f" | Note: {designer_note}"

        prefill_val = ""
        if should_autofill(identifier, is_required, mode, config):
            candidate = personal_data.get(identifier, "")
            if candidate:
                prefill_val = candidate
                autofilled_count += 1

        block = list()
        if not no_desc:
            req_label = "REQUIRED" if is_required else "OPTIONAL"
            block.append(f"# [{req_label}] {description}")

        if prefill_val:
            if "\n" in prefill_val:
                block.append(f"{identifier}=\n{prefill_val}\n")
            else:
                block.append(f"{identifier}={prefill_val}\n")
        else:
            block.append(f"{identifier}=\n")

        if is_required and not prefill_val:
            req_pending.extend(block)
        elif not is_required and not prefill_val:
            opt_pending.extend(block)
        elif is_required and prefill_val:
            req_filled.extend(block)
        else:
            opt_filled.extend(block)

    output_lines = list()
    if not no_desc:
        output_lines.extend([
            "# ==========================================================================",
            f"# MODEL: {template_file.name} | AUTO-FILL MODE: {mode}",
            "# Fill values after '='. Use '!' or '!2' to pull from myData.txt",
            "# ==========================================================================\n",
        ])

    sections = [
        ("# --- [1/4] REQUIRED FIELDS (TO FILL) ---\n", req_pending),
        ("# --- [2/4] OPTIONAL FIELDS (TO FILL) ---\n", opt_pending),
        ("# --- [3/4] REQUIRED FIELDS (AUTO-FILLED) ---\n", req_filled),
        ("# --- [4/4] OPTIONAL FIELDS (AUTO-FILLED) ---\n", opt_filled),
    ]

    for header, lines in sections:
        if lines:
            output_lines.append(header)
            output_lines.extend(lines)

    valid_count = len(tags) - len(non_official)
    data_file.write_text("\n".join(output_lines), encoding="utf-8")
    mode_txt = " (compact mode -d)" if no_desc else ""
    print(f"\n[OK] Generated '{data_file.name}'{mode_txt} [mode={mode}] ({valid_count} fields, {required_count} required, {autofilled_count} auto-filled).")

    if non_official:
        print("[WARNING] Standard warning: Non-official IDs ignored:", ", ".join(non_official))
    if other_without_note:
        print("[WARNING] Design warning: 'myOther' used without 'data-nota':", ", ".join(other_without_note))
    if nested_ids:
        print("[WARNING] Design warning: Nested 'my...' IDs detected (keep them as siblings):", ", ".join(nested_ids))
    print()

# ==============================================================================
# 4. INJECTION (-i) & UPDATE ZONE A (-u)
# ==============================================================================
def run_injection(data_folder: Path, update_only: bool = False):
    template_file = select_template(data_folder)
    data_file = data_folder / "data.txt"
    personal_file = find_personal_file(data_folder)

    kode_folder = data_folder.parent / "KODE"
    output_file = kode_folder / "index.html"

    if not data_file.exists():
        print("\n[ERROR] 'data.txt' not found. Run 'python html1data.py -e' first.\n")
        exit(1)

    if update_only and not output_file.exists():
        print("\n[ERROR] Cannot run -u: '../KODE/index.html' does not exist yet. Use '-i' first.\n")
        exit(1)

    data, _ = read_data_file(data_file)
    personal_data, _ = read_data_file(personal_file)

    soup, errors, injected_count = build_zone_a_soup(template_file, data, personal_data, personal_file)

    if errors:
        print("\n[ERROR] ERRORS DETECTED (KODE/index.html was not generated):")
        for err in errors:
            print(f"   - {err}")
        print()
        exit(1)

    # Preserve existing Zone B from KODE/index.html when running -u
    preserved_zone_b_html = None
    if update_only:
        existing_html = output_file.read_text(encoding="utf-8")
        marker = "</header>"
        if marker in existing_html:
            preserved_zone_b_html = existing_html.split(marker, 1)[1]
        else:
            print("\n[ERROR] Could not locate '</header>' boundary in existing 'KODE/index.html'.\n")
            exit(1)

    kode_folder.mkdir(parents=True, exist_ok=True)

    # --- OVERWRITE PROTECTION FOR KODE/index.html ---
    if output_file.exists():
        action_label = "update Zone A in" if update_only else "overwrite"
        print(f"\n[WARNING] '{output_file}' already exists!")
        confirm = input(f"Do you want to {action_label} it? (Type 'yes' to confirm): ").strip().lower()
        if confirm != "yes":
            print("\n[ABORTED] Operation cancelled. Existing 'KODE/index.html' was NOT modified.\n")
            exit(0)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = kode_folder / f"index_html1data_{timestamp}.bak"
        shutil.copy2(output_file, backup_file)
        print(f"[BACKUP] Previous version saved to '{backup_file.name}'.")
    # ------------------------------------------------

    final_html = format_final_html(soup)

    if update_only and preserved_zone_b_html is not None:
        header_end = final_html.find("</header>")
        if header_end != -1:
            final_html = final_html[:header_end + len("</header>")] + preserved_zone_b_html

    output_file.write_text(final_html, encoding="utf-8")
    if update_only:
        print(f"\n[OK] Updated Zone A ({injected_count} fields) in '{output_file}' (Zone B preserved).\n")
    else:
        print(f"\n[OK] Success! Injected {injected_count} fields into '{output_file}'.\n")

# ==============================================================================
# 5. VALIDATE (-c), STATUS (-s), CLEAN BACKUPS (-b) & EXPLAIN (-x)
# ==============================================================================
def run_check(data_folder: Path):
    template_file = select_template(data_folder)
    data_file = data_folder / "data.txt"
    personal_file = find_personal_file(data_folder)

    print(f"\n[CHECK] Validating '{template_file.name}' + 'data.txt' + 'myData.txt'...")

    if not data_file.exists():
        print("[ERROR] 'data.txt' not found. Run 'python html1data.py -e' first.\n")
        exit(1)

    data, _ = read_data_file(data_file)
    personal_data, _ = read_data_file(personal_file)

    _, errors, injected_count = build_zone_a_soup(template_file, data, personal_data, personal_file)

    if errors:
        print("[FAILED] Issues found:")
        for err in errors:
            print(f"   - {err}")
        print()
        exit(1)
    else:
        print(f"[OK] Everything valid! Ready to inject/update ({injected_count} active fields, 0 errors).\n")

def run_status(data_folder: Path):
    template_file = select_template(data_folder)
    data_file = data_folder / "data.txt"
    personal_file = find_personal_file(data_folder)
    kode_folder = data_folder.parent / "KODE"
    output_file = kode_folder / "index.html"

    _, config = read_data_file(personal_file)
    raw_mode = config.get("mode") or config.get("modo") or "0"

    data_baks = sorted(data_folder.glob("data_html1data_*.bak"))
    kode_baks = sorted(kode_folder.glob("index_html1data_*.bak")) if kode_folder.exists() else list()

    print("\n================ myHTML DATA STATUS ================")
    print(f"Template   : {template_file.name}")
    print(f"myData.txt : {'Found' if personal_file.exists() else 'Missing'} (auto-fill mode = {raw_mode})")

    if not data_file.exists():
        print("data.txt   : Not created yet (run: python html1data.py -e)")
    else:
        data, _ = read_data_file(data_file)
        soup = BeautifulSoup(template_file.read_text(encoding="utf-8"), "html.parser")
        tags = [t for t in soup.find_all(id=lambda x: x and x.startswith("my")) if is_official_id(t.get("id"))]

        req_total = req_done = opt_total = opt_done = 0
        for t in tags:
            ident = t.get("id")
            is_req = t.get("data-req", "optional").strip().lower() == "required"
            has_val = bool(data.get(ident, "").strip())
            if is_req:
                req_total += 1
                if has_val:
                    req_done += 1
            else:
                opt_total += 1
                if has_val:
                    opt_done += 1

        print(f"data.txt   : Found | Required: {req_done}/{req_total} | Optional: {opt_done}/{opt_total}")

    print(f"KODE/index : {'Exists' if output_file.exists() else 'Not generated yet'}")
    print(f"Backups    : {len(data_baks)} in DATA/ | {len(kode_baks)} in KODE/")
    print("====================================================\n")

def run_clean_backups(data_folder: Path):
    kode_folder = data_folder.parent / "KODE"
    targets = [
        ("DATA/", sorted(data_folder.glob("data_html1data_*.bak"))),
        ("KODE/", sorted(kode_folder.glob("index_html1data_*.bak")) if kode_folder.exists() else list()),
    ]

    total_to_delete = sum(max(0, len(baks) - 1) for _, baks in targets)
    if total_to_delete == 0:
        print("\n[CLEAN] No old backups to delete (latest backups preserved).\n")
        return

    print(f"\n[WARNING] Found {total_to_delete} old backup file(s) to delete (the latest in DATA/ and KODE/ will be kept).")
    confirm = input("Do you want to delete them? (Type 'yes' to confirm): ").strip().lower()
    if confirm != "yes":
        print("\n[ABORTED] Cleanup cancelled. No backup files were deleted.\n")
        return

    removed_total = 0
    print()
    for label, baks in targets:
        if len(baks) <= 1:
            kept = baks[0].name if baks else "none"
            print(f"[CLEAN] {label}: nothing to delete (kept latest: {kept}).")
            continue
        to_delete = baks[:-1]
        latest = baks[-1]
        for old_bak in to_delete:
            old_bak.unlink()
            removed_total += 1
        print(f"[CLEAN] {label}: removed {len(to_delete)} old backup(s), kept '{latest.name}'.")

    print(f"[OK] Cleanup finished ({removed_total} file(s) removed).\n")

def run_explain(data_folder: Path, query: str):
    template_file = select_template(data_folder)
    raw_lines = template_file.read_text(encoding="utf-8").splitlines()
    soup = BeautifulSoup("\n".join(raw_lines), "html.parser")

    if query.lower() == "all":
        print("\n================ OFFICIAL my... STANDARD ================")
        for key, desc in STANDARD_MY.items():
            print(f"  {key:<18} : {desc}")
        print("  myAlt_<lang>       : Alternative language URL (e.g., myAlt_es)")
        print("  myOther_<num>      : Custom numbered field (e.g., myOther_1)")
        print("=========================================================\n")
        return

    if not is_official_id(query):
        print(f"\n[WARNING] '{query}' is NOT part of the official myHTML standard.")
        print("Tip: Run 'python html1data.py -x all' to list all valid identifiers.\n")
        return

    desc = get_base_description(query)
    tag = soup.find(id=query)
    req_status = "Not present in current index_model.html"
    if tag:
        req = tag.get("data-req", "optional").strip().lower()
        req_status = "REQUIRED" if req == "required" else "OPTIONAL"

    pattern = re.compile(rf'\bid\s*=\s*["\']{re.escape(query)}["\']')
    line_nums = [str(i) for i, line in enumerate(raw_lines, start=1) if pattern.search(line)]
    lines_str = f"Line {', '.join(line_nums)}" if line_nums else "Not found in template"

    print(f"\n[INFO] Identifier : {query}")
    print(f"       Description: {desc}")
    print(f"       Template   : {req_status} ({lines_str})\n")

# ==============================================================================
# 6. CLI ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HTML DATA — Zone A Manager (myHTML Suite)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-e", "--extract", action="store_true", help="Extract fields from index_model.html to data.txt")
    group.add_argument("-i", "--inject", action="store_true", help="Create new ../KODE/index.html from template + data.txt")
    group.add_argument("-u", "--update", action="store_true", help="Update only Zone A in existing ../KODE/index.html (preserves Zone B)")
    group.add_argument("-c", "--check", action="store_true", help="Validate data.txt and myData.txt without writing files")
    group.add_argument("-s", "--status", action="store_true", help="Show current status of DATA/ and KODE/")
    group.add_argument("-b", "--clean-bak", action="store_true", help="Delete old .bak files, keeping the latest in DATA/ and KODE/")
    group.add_argument("-x", "--explain", nargs="+", metavar="ID", help="Show description and template line for one or more 'my...' IDs (or 'all')")
    parser.add_argument("-d", "--no-desc", action="store_true", help="Omit field descriptions when extracting (-e -d)")

    args = parser.parse_args()
    current_folder = Path(__file__).resolve().parent

    if args.extract:
        run_extraction(current_folder, args.no_desc)
    elif args.inject:
        run_injection(current_folder, update_only=False)
    elif args.update:
        run_injection(current_folder, update_only=True)
    elif args.check:
        run_check(current_folder)
    elif args.status:
        run_status(current_folder)
    elif args.clean_bak:
        run_clean_backups(current_folder)
    elif args.explain:
        for item in args.explain:
            run_explain(current_folder, item)
