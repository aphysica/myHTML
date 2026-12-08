# DATA — Metadata & Cover Standard (Zone A)

This folder defines the official conventions and CLI tool (`html1data.py`) used to extract and inject document metadata and cover elements (**Zone A**) from template models (`index_model.html`) into your active workspace (`KODE/index.html`).

---

## Document Architecture (Zone A vs. Zone B)

Every document in **myHTML Suite** is divided into two distinct zones:

* **Zone A (Metadata & Cover):** Managed entirely by **`DATA/html1data.py`**. It spans from `<html>` and `<head>` down to the end of the visible cover inside `<body>` (whose strict boundary is `id="myNotes"`).
* **Zone B (Main Body):** Authored freely inside `KODE/index.html` (or compiled via `LITE/`). It begins immediately after `myNotes` (typically with the *Introduction* section).

---

## Quick Usage (`html1data.py`)

1. **Extract fields from a `index_model.html` template into `data.txt`:**
   ```bash
   python html1data.py -e
   ```
   *(Use `python html1data.py -e -d` to omit field descriptions for a compact file).*

2. **Fill in `data.txt`:**
   * Write your values after the `=` sign.
   * Use `!` to pull your default personal info (e.g., `myAuthor`, `myOrcid`, `myWebsite`) from `myData.txt`, or `!2`, `!3`, etc. for saved variants (`myAuthor_2`).

3. **Inject data and generate `KODE/index.html`:**
   ```bash
   python html1data.py -i
   ```

---

## Part 1: Top Metadata (`<html>` and `<head>`)

| 1. HTML Tag in Template | 2. Official ID | 3. Role in Web | 4. Role in Converters (LaTeX / Typst) |
| :--- | :--- | :--- | :--- |
| `<html lang="" id="myLang">` | `myLang` | Sets the primary page language (`en`, `es`, `pt`, etc.) for browsers and accessibility. | Configures document language (`babel` in LaTeX, `#set text(lang: ...)` in Typst). |
| `<title id="myTitleHead"></title>` | `myTitleHead` | Browser tab title (may match `<h1>` or be a shorter/alternative title). | Sets `pdftitle` / `title` in internal PDF metadata. |
| `<meta name="author" content="" id="myAuthorHead">` | `myAuthorHead` | Author name in `<head>` metadata (not visible in body). | Sets `pdfauthor` in PDF metadata (falls back to `myAuthor` if omitted). |
| `<meta name="description" content="" id="myDescriptionHead">` | `myDescriptionHead` | Short summary for search engines and link previews. | Sets `pdfsubject` in PDF metadata. |
| `<meta name="keywords" content="" id="myKeywordsHead">` | `myKeywordsHead` | Keywords for web indexing (not visible in body). | Sets `pdfkeywords` in PDF metadata. |
| `<meta name="robots" content="" id="myRobotsHead">` | `myRobotsHead` | Controls search engine indexing and link following via binary codes (`00`, `10`, `01`, `11`). | Ignored by converters (web-only). |
| `<link rel="canonical" href="" id="myCanonical">` | `myCanonical` | Official canonical URL to prevent duplicate content issues across mirrors. | Ignored by converters. |
| `<link rel="alternate" hreflang="es" href="" id="myAlt_es">` *(also `myAlt_en`, `myAltDefault`)* | `myAlt_<lang>` / `myAltDefault` | Links official translations of the same article (e.g., English and Spanish versions). | Ignored by converters. |

### Binary Codes for `myRobotsHead`
The first digit controls **Index** (`1` = yes, `0` = no) and the second digit controls **Follow** (`1` = yes, `0` = no):
* **`00`** → `noindex, nofollow`
* **`10`** → `index, nofollow`
* **`01`** → `noindex, follow`
* **`11`** → `index, follow` *(recommended default)*

---

## Part 2: Visible Cover (Inside `<body>` up to `myNotes`)

| 1. Recommended HTML Tag | 2. Official ID | 3. Role in Web | 4. Role in Converters (LaTeX / Typst) |
| :--- | :--- | :--- | :--- |
| `<h1 id="myTitle">` | `myTitle` | Main visible article title (single `<h1>` per document). | Maps to cover main title and top-level PDF bookmark. |
| `<p id="mySubtitle">` | `mySubtitle` | Visible subtitle beneath the main title (optional). | Placed below the main title on the PDF cover. |
| `<p id="myAuthor">` | `myAuthor` | Author's full visible name on the cover. | Maps to cover author block (and fallback for `pdfauthor`). |
| `<p id="myAffiliation">` | `myAffiliation` | University, institute, or organization. | Displayed below the author name on the PDF cover. |
| `<a id="myWebsite" href="">Website</a>` | `myWebsite` | Link to personal, lab, or project website. | Renders as an active link on the PDF cover. |
| `<a id="myEmail" href="">` | `myEmail` | Direct contact email (auto-prefixes `mailto:` in `href`). | Renders as a contact link on the PDF cover or footnote. |
| `<a id="myContact" href="">Contact</a>` | `myContact` | Link to a web contact form (prevents spam by hiding raw email). | Renders as an active link on the PDF cover or notes. |
| `<a id="myOrcid" href="">ORCID</a>` | `myOrcid` | Link to the author's ORCID profile. | Extracts URL from `href` to build the PDF ORCID link. |
| `<p id="myLicense">` | `myLicense` | Visible license notice (e.g., *Creative Commons Attribution 4.0*). | Maps to the legal/license block on the PDF cover. |
| `<span id="myYear">` | `myYear` | Publication or revision year (e.g., `2026`). | Maps to the year field on the PDF cover. |
| `<span id="myDate">` | `myDate` | Full date or update stamp (e.g., `2026-12-06`). | Included in the cover date/version block. |
| `<span id="myCity">` | `myCity` | City of origin or affiliation. | Maps to the location line on the PDF cover. |
| `<span id="myCountry">` | `myCountry` | Country of origin or affiliation. | Maps below the city on the PDF cover. |
| `<a id="myDoi" href="">` | `myDoi` | Article DOI URL (e.g., `https://doi.org...`). | Renders as an active DOI link in the cover metadata block. |
| `<p id="myAbstract">` | `myAbstract` | Article abstract/summary (supports inline `<b>`, `<i>`, `$...$`). | Maps to the highlighted abstract box on the PDF cover. |
| `<p id="myKeywords">` | `myKeywords` | Visible keywords list. | Placed immediately below the abstract on the PDF cover. |
| `<div id="myNotes">` | `myNotes` | Editorial notes, version info, or cover remarks. **Marks the end of Zone A.** | Maps to the cover notes block. Everything after belongs to **Zone B**. |
| `<span id="myOther">` *(also `myOther_1`, `myOther_2`)* | `myOther` | Official wildcard for special fields or alternative IDs required by a specific journal (requires `data-nota`). | Handled according to the specific template design. |

---

## Template Designer Rules & Technical Notes

* **Control Attributes:** Template designers use `data-req="required"` (or `"opcional"`) to enforce required fields, and `data-nota="..."` to add template-specific instructions (mandatory when using `myOther`).
* **Note 001 (Fixed UTF-8 Charset):** `<meta charset="UTF-8">` must be hardcoded in all `index_model.html` templates and is never exposed to the user.
* **Note 002 (Technical Assets):** `<meta name="viewport">`, CSS stylesheets, and scripts (such as MathJax) belong strictly to the template design and never carry `my...` IDs.
* **Note 003 (Independent Titles):** `myTitleHead` and `myTitle` (`<h1>`) are independent, allowing a concise tab/PDF title alongside a full visible cover title.
* **Note 004 (Empty `<link>` and `<meta>` Cleanup):** If an optional `<link>` or `<meta>` field (such as `myCanonical`, `myAlt_es`, or `myAuthorHead`) is left empty, `html1data.py` removes the entire tag from `KODE/index.html`.
* **Note 005 (Root Favicon):** Every template should include `<link rel="icon" href="favicon.svg">` pointing to a `favicon.svg` file in the project root to prevent browser console `404` errors.
* **Note 006 (Zone B Boundary):** `id="myNotes"` marks the end of Zone A. If omitted, Zone A ends at the last `my...` cover element before the first content `<section>` / `<h2>`.
* **Note 007 (Preserving `id="my..."`):** When generating `KODE/index.html`, `html1data.py` strips `data-req` and `data-nota` attributes but preserves all `id="my..."` attributes so export converters (`MOVE/`) can extract cover fields without duplicating them in the body.
* **Note 008 (Smart `<a>` Links):** If an `<a>` tag in the template already contains fixed label text (e.g., `<a id="myOrcid" href="">ORCID</a>`), `html1data.py` populates only `href="..."` and preserves the label. If empty, it populates both `href` and visible text.
* **Note 009 (Rich Inline Content):** Fields like `myAbstract`, `myKeywords`, and `myNotes` support lightweight inline HTML (`<b>`, `<i>`, `<p>`, `<br>`) and LaTeX math (`$...$`).
* **Note 010 (Web UI Controls):** Theme toggles, font switchers, and zoom buttons belong to the web reader UI, never carry `my...` IDs, and are ignored by export converters.
* **Note 011 (Auto-Hiding Empty Optional Elements):** Empty optional elements inside `<body>` automatically receive `style="display: none;"` so blank tags never distort template spacing.
* **Note 012 (`class="my-box"` Wrapper):** Designers should wrap optional fields that have external prefixes or separators (e.g., `<span class="my-box"> · DOI: <a id="myDoi" href=""></a></span>`) inside an element with `class="my-box"`. If the field is empty, `html1data.py` hides the entire `.my-box` container.
* **Note 013 (No Nested `my...` IDs):** Never nest one `id="my..."` element inside another `id="my..."` container (for example, do not place `myContact` or `myDoi` inside `myNotes`). Keep all `my...` tags as independent siblings so parent injection never overwrites child elements.

---

*Use scripts with caution — work-in-progress draft*

*Developed by Alex and Gemini*

*Version: 0.1.0*
