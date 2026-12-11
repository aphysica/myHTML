# DATA — Metadata & Cover Standard (Zone A)

This folder defines the official conventions, template models (`index_model.html`, `myData_model.txt`), and CLI manager (`html1data.py`) used to extract, validate, and inject document metadata and cover elements (**Zone A**) into your active workspace (`../KODE/index.html`).

## Document Architecture (Zone A vs. Zone B)

Every document in **myHTML Suite** is divided into two distinct zones:

* **Zone A (Metadata & Cover):** Managed entirely by **`DATA/html1data.py`**. It spans from `<html>` and `<head>` down to the end of the visible cover inside `<header>` (whose strict content boundary is `id="myNotes"`).
* **Zone B (Main Body):** Authored freely in `../KODE/body.html` (or compiled via `LITE/`) and assembled into `../KODE/index.html`. It begins immediately after `</header>`.

## Quick Start Workflow

1. **Set up your personal profile (once):**
   Copy `myData_model.txt` to `myData.txt` inside `DATA/` and fill in your reusable author details and preferred auto-fill `mode` (`0`, `1`, or `2`).

2. **Extract fields from `index_model.html` into `data.txt`:**
   ```bash
   python html1data.py -e
   ```
   *(Add `-d` for compact output without field descriptions: `python html1data.py -e -d`).*
   `data.txt` is automatically sorted into **4 priority blocks** from top to bottom:
   * `[1/4] REQUIRED FIELDS (TO FILL)`
   * `[2/4] OPTIONAL FIELDS (TO FILL)`
   * `[3/4] REQUIRED FIELDS (AUTO-FILLED)`
   * `[4/4] OPTIONAL FIELDS (AUTO-FILLED)`

3. **Complete `data.txt`:**
   * Fill in the pending values after `=`.
   * Use `!` to pull your default value from `myData.txt`, or `!2`, `!3`, etc. for saved variants (such as `myLang_2 = es` or `myLicense_2`).

4. **Generate `../KODE/index.html`:**
   ```bash
   python html1data.py -i
   ```
   *(All empty optional tags and empty parent containers are cleanly removed from the DOM—no hidden `display: none` clutter).*

## Auto-Fill Modes (`myData.txt`)

Inside `myData.txt`, you can control what `html1data.py -e` pre-fills automatically:

* **`mode = 0` (Manual):** Leaves all fields blank unless explicitly listed in `include_0 = ...`.
* **`mode = 1` (Required only):** Auto-fills only `required` fields defined in `myData.txt`, except those listed in `exclude_1 = ...`.
* **`mode = 2` (All fields):** Auto-fills both `required` and `optional` fields defined in `myData.txt`, except those listed in `exclude_2 = ...`.

## CLI Reference (`html1data.py`)

| Command | Action | Safety |
| :--- | :--- | :--- |
| `python html1data.py -e` | Extract fields from `index_model.html` into `data.txt` (add `-d` for compact mode). | Prompts `yes` and creates `.bak` if `data.txt` exists. |
| `python html1data.py -i` | Create a new `../KODE/index.html` from `index_model.html` + `data.txt`. | Prompts `yes` and creates `.bak` if `index.html` exists. |
| `python html1data.py -u` | Update **only Zone A** in an existing `../KODE/index.html`, preserving **Zone B** intact. | Prompts `yes` and creates `.bak` before updating. |
| `python html1data.py -c` | Validate `data.txt` and `myData.txt` in dry-run mode without writing files. | Read-only. |
| `python html1data.py -s` | Display current status of `DATA/` and `KODE/` (mode, filled fields, backups). | Read-only. |
| `python html1data.py -b` | Delete old `.bak` files while **always keeping the latest backup** in `DATA/` and `KODE/`. | Prompts `yes` before deleting. |
| `python html1data.py -x <ID...>` | Show official description, requirement status, and template line number for one or more `my...` IDs (or `-x all`). | Read-only. |

## Part 1: Top Metadata (`<html>` and `<head>`)

| HTML Tag in Template | Official ID | Role in Web | Role in Converters (LaTeX / Typst) |
| :--- | :--- | :--- | :--- |
| `<html lang="" id="myLang">` | `myLang` | Sets primary page language (`en`, `es`, `pt`, etc.). | Configures document language (`babel` / `#set text(lang: ...)`). |
| `<title id="myTitleHead"></title>` | `myTitleHead` | Browser tab title. | Sets PDF `pdftitle` / document title metadata. |
| `<meta name="author" content="" id="myAuthorHead">` | `myAuthorHead` | Author name in `<head>` metadata. | Sets PDF `pdfauthor` (falls back to `myAuthor`). |
| `<meta name="description" content="" id="myDescriptionHead">` | `myDescriptionHead` | Short summary for search engines and previews. | Sets PDF `pdfsubject`. |
| `<meta name="keywords" content="" id="myKeywordsHead">` | `myKeywordsHead` | Keywords for web indexing. | Sets PDF `pdfkeywords`. |
| `<meta name="robots" content="" id="myRobotsHead">` | `myRobotsHead` | Search engine crawling control (`00`, `10`, `01`, `11`). | Ignored by converters (web-only). |
| `<link rel="canonical" href="" id="myCanonical">` | `myCanonical` | Canonical URL to prevent duplicate content issues. | Ignored by converters. |
| `<link rel="alternate" hreflang="es" href="" id="myAlt_es">` | `myAlt_<lang>` / `myAltDefault` | Links official translations (`hreflang="x-default"` for default). | Ignored by converters. |

### Binary Codes for `myRobotsHead`
* **`00`** → `noindex, nofollow`
* **`10`** → `index, nofollow`
* **`01`** → `noindex, follow`
* **`11`** → `index, follow` *(recommended default)*

### Automatic Academic Metadata (Google Scholar / Zotero / Mendeley)
During `-i` and `-u`, `html1data.py` automatically generates Highwire Press `<meta name="citation_...">` tags inside `<head>` (`citation_title`, `citation_author`, `citation_publication_date`, `citation_doi`, `citation_language`, and `citation_keywords`) from your resolved Zone A values—no extra fields required.

## Part 2: Visible Cover (`<body>` up to `myNotes`)

| Recommended HTML Tag | Official ID | Role in Web | Role in Converters (LaTeX / Typst) |
| :--- | :--- | :--- | :--- |
| `<h1 id="myTitle">` | `myTitle` | Main visible article title (single `<h1>` per document). | Maps to cover main title and top-level PDF bookmark. |
| `<p id="mySubtitle">` | `mySubtitle` | Visible subtitle beneath the main title. | Placed below the main title on the PDF cover. |
| `<p id="myAuthor">` | `myAuthor` | Author's full visible name on the cover. | Maps to cover author block. |
| `<p id="myAffiliation">` | `myAffiliation` | University, institute, or organization. | Displayed below the author name on the PDF cover. |
| `<a id="myWebsite" href="">Website</a>` | `myWebsite` | Link to personal, lab, or project website. | Renders as an active link on the PDF cover. |
| `<a id="myEmail" href="">` | `myEmail` | Direct contact email (auto-prefixes `mailto:` in `href`). | Renders as a contact link on the PDF cover. |
| `<a id="myContact" href="">Contact</a>` | `myContact` | Link to a web contact form (anti-spam). | Renders as an active link on the PDF cover. |
| `<a id="myOrcid" href="">ORCID</a>` | `myOrcid` | Link to the author's ORCID profile. | Extracts URL from `href` to build the PDF ORCID link. |
| `<p id="myLicense">` | `myLicense` | Visible license notice (e.g., *CC BY 4.0*). | Maps to the license block on the PDF cover. |
| `<span id="myDate">` | `myDate` | Free-format year, date, or revision stamp (e.g., `(2026)`, `[2026-12]`, `2026-12-09`). | Included in the cover date/version block. |
| `<span id="myCity">` | `myCity` | City of origin or affiliation. | Maps to the location line on the PDF cover. |
| `<span id="myCountry">` | `myCountry` | Country of origin or affiliation. | Maps to the location line on the PDF cover. |
| `<a id="myDoi" href="">` | `myDoi` | Article DOI URL or identifier. | Renders as an active DOI link on the PDF cover. |
| `<span id="myAbstract">` | `myAbstract` | Article abstract/summary (supports inline `<b>`, `<i>`, `$...$`). | Maps to the abstract block on the PDF cover. |
| `<span id="myKeywords">` | `myKeywords` | Visible keywords list. | Placed immediately below the abstract on the PDF cover. |
| `<div id="myNotes">` | `myNotes` | Editorial notes, version info, or cover remarks. **Marks the end of Zone A.** | Maps to the cover notes block. Everything after belongs to **Zone B**. |
| `<span id="myOther">` *(or `myOther_1`)* | `myOther` | Official wildcard for custom template fields (requires `data-nota`). | Handled according to template design. |

## Template Designer Rules & Technical Notes

* **Control Attributes:** Template designers use `data-req="required"` (or `"optional"`) to enforce required fields, and `data-nota="..."` to document custom `myOther` fields. All `data-*` control attributes are stripped automatically when generating `KODE/index.html`.
* **Preserving `id="my..."`:** `html1data.py` preserves all surviving `id="my..."` attributes in `KODE/index.html` so export converters (`MOVE/`) can extract cover fields reliably without duplicating them in the body.
* **Smart `<a>` Links:** Fixed-label links (`Website`, `Contact`, `ORCID`) keep their label while updating `href`, whereas dynamic links (`myEmail`, `myDoi`) and empty `<a>` tags update both `href` and visible text.
* **No Nested `my...` IDs:** Never nest one `id="my..."` element inside another `id="my..."` container (keep them as independent siblings so parent injection never overwrites child elements).
* **Clean DOM Removal:** Empty optional fields—along with their `.my-box` wrappers and any parent `<p>` or `<div>` container left empty—are completely removed from the HTML output. CSS handles inline separators (`·`) dynamically between surviving items.
* **Fixed Technical Assets:** `<meta charset="UTF-8">`, `<meta name="viewport">`, optional `<link rel="icon" href="favicon.svg">`, CSS stylesheets, and MathJax scripts belong strictly to the template design and never carry `my...` IDs.

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 0.2.0*

*License: MIT*
