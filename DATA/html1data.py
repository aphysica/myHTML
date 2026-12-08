# ==============================================================================
# HTML DATA ( html1data.py )
# Zone A Extractor & Injector for myHTML Suite
# Developers: Alex and Gemini ( License: MIT )
# Version: 0.1.0 ( Use script with caution )
# ==============================================================================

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
    "myYear": "Publication or revision year",
    "myDate": "Full document date (e.g., 2026-12-06)",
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

def read_data_file(file_path: Path) -> dict:
    if not file_path.exists():
        return {}
    data = {}
    current_key = None
    line_buffer = []

    for line in file_path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("#"):
            continue
        if "=" in line and line.split("=", 1)[0].strip().startswith("my"):
            if current_key is not None:
                data[current_key] = "\n".join(line_buffer).strip()
            key, val = line.split("=", 1)
            current_key = key.strip()
            line_buffer = [val]
        elif current_key is not None:
            line_buffer.append(line)

    if current_key is not None:
        data[current_key] = "\n".join(line_buffer).strip()
    return data

def hide_element(tag):
    wrapper = tag.find_parent(class_="my-box")
    target = wrapper if wrapper else tag
    current_style = target.get("style", "").strip()
    separator = "; " if current_style and not current_style.endswith(";") else ""
    target["style"] = f"{current_style}{separator}display: none;"

# ==============================================================================
# 3. EXTRACTION MODE (-e): TEMPLATE (index_model.html) -> data.txt
# ==============================================================================
def run_extraction(data_folder: Path, no_desc: bool):
    template_file = select_template(data_folder)
    data_file = data_folder / "data.txt"

    soup = BeautifulSoup(template_file.read_text(encoding="utf-8"), "html.parser")
    tags = soup.find_all(id=lambda x: x and x.startswith("my"))

    required_lines, optional_lines = [], []
    non_official, other_without_note, nested_ids = [], [], []
    required_count = 0

    for tag in tags:
        identifier = tag.get("id")

        if not is_official_id(identifier):
            non_official.append(identifier)
            continue

        if tag.find_parent(id=lambda x: x and x.startswith("my") and x != "myLang"):
            nested_ids.append(identifier)

        req = tag.get("data-req", "opcional").strip().lower()
        designer_note = (tag.get("data-note") or tag.get("data-nota") or "").strip()

        if (identifier == "myOther" or identifier.startswith("myOther_")) and not designer_note:
            other_without_note.append(identifier)

        description = get_base_description(identifier)
        if designer_note:
            description += f" | Note: {designer_note}"

        block = []
        if not no_desc:
            req_label = "REQUIRED" if req in ("required") else "OPTIONAL"
            block.append(f"# [{req_label}] {description}")
        block.append(f"{identifier}=\n")

        if req in ("required"):
            required_lines.extend(block)
            required_count += 1
        else:
            optional_lines.extend(block)

    output_lines = []
    if not no_desc:
        output_lines.extend([
            "# ==========================================================================",
            f"# MODEL: {template_file.name}",
            "# Fill values after '='. Use '!' or '!2' to pull from myData.txt",
            "# ==========================================================================\n",
        ])

    if required_lines:
        if not no_desc:
            output_lines.append("# --- REQUIRED FIELDS ---\n")
        output_lines.extend(required_lines)

    if optional_lines:
        if not no_desc:
            output_lines.append("# --- OPTIONAL FIELDS ---\n")
        output_lines.extend(optional_lines)

    valid_count = len(tags) - len(non_official)
    data_file.write_text("\n".join(output_lines), encoding="utf-8")
    mode_txt = " (compact mode -d)" if no_desc else ""
    print(f"\n[OK] Generated '{data_file.name}'{mode_txt} from '{template_file.name}' ({valid_count} fields, {required_count} required).")

    if non_official:
        print("[WARNING] Standard warning: Non-official IDs ignored:", ", ".join(non_official))
    if other_without_note:
        print("[WARNING] Design warning: 'myOther' used without 'data-nota':", ", ".join(other_without_note))
    if nested_ids:
        print("[WARNING] Design warning: Nested 'my...' IDs detected (keep them as siblings):", ", ".join(nested_ids))
    print()

# ==============================================================================
# 4. INJECTION MODE (-i): data.txt + myData.txt -> ../KODE/index.html
# ==============================================================================
def run_injection(data_folder: Path):
    template_file = select_template(data_folder)
    data_file = data_folder / "data.txt"

    personal_file = data_folder / "myData.txt"
    if not personal_file.exists():
        personal_file = data_folder.parent / "myData.txt"

    kode_folder = data_folder.parent / "KODE"
    output_file = kode_folder / "index.html"

    if not data_file.exists():
        print("\n[ERROR] 'data.txt' not found. Run 'python html1data.py -e' first.\n")
        exit(1)

    data = read_data_file(data_file)
    personal_data = read_data_file(personal_file)

    soup = BeautifulSoup(template_file.read_text(encoding="utf-8"), "html.parser")
    tags = soup.find_all(id=lambda x: x and x.startswith("my"))

    errors = []
    injected_count = 0

    for tag in tags:
        identifier = tag.get("id")
        if not is_official_id(identifier):
            continue

        is_required = tag.get("data-req", "opcional").strip().lower() in ("required")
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
                if not tag.get_text(strip=True):
                    tag.string = value
            else:
                if tag.has_attr("href"):
                    del tag["href"]
                if tag.find_parent("body"):
                    hide_element(tag)
        else:
            tag.clear()
            if value:
                fragment = BeautifulSoup(value, "html.parser")
                tag.append(fragment)
            elif tag.find_parent("body"):
                hide_element(tag)

        for attr in ["data-req", "data-note", "data-nota", "data-desc"]:
            if tag.has_attr(attr):
                del tag[attr]

        if value:
            injected_count += 1

    if errors:
        print("\n[ERROR] ERRORS DETECTED (KODE/index.html was not generated):")
        for err in errors:
            print(f"   - {err}")
        print()
        exit(1)

    kode_folder.mkdir(parents=True, exist_ok=True)

    # --- OVERWRITE PROTECTION ---
    if output_file.exists():
        print(f"\n[WARNING] '{output_file}' already exists!")
        confirm = input("Do you want to overwrite it? (Type 'yes' to confirm): ").strip().lower()
        if confirm != "yes":
            print("\n[ABORTED] Operation cancelled. Existing 'KODE/index.html' was NOT modified.\n")
            exit(0)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = kode_folder / f"index_html1data_{timestamp}.bak"
        shutil.copy2(output_file, backup_file)
        print(f"\n[BACKUP] Previous version saved to '{backup_file}'.")
    # ----------------------------

    output_file.write_text(soup.decode(formatter="html5"), encoding="utf-8")
    print(f"\n[OK] Success! Injected {injected_count} fields into '{output_file}'.\n")

# ==============================================================================
# 5. CLI ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HTML DATA — Zone A Extractor & Injector (myHTML Suite)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-e", "--extract", action="store_true", help="Extract fields from index_model.html to data.txt")
    group.add_argument("-i", "--inject", action="store_true", help="Inject data.txt + myData.txt into ../KODE/index.html")
    parser.add_argument("-d", "--no-desc", action="store_true", help="Omit field descriptions when extracting (-e -d)")

    args = parser.parse_args()
    current_folder = Path(__file__).resolve().parent

    if args.extract:
        run_extraction(current_folder, args.no_desc)
    elif args.inject:
        run_injection(current_folder)

