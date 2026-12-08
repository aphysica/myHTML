# ==============================================================================
# HTML5 to LaTeX Converter
# Usage on Google Colab: Run and upload your .html file when the button appears.
# Usage on PC: Save your web page as "index.html" in this folder and run the script.
# Developers: Alex and Gemini ( License: MIT )
# Version: 0.0.2 ( Use script with caution )
# ==============================================================================

import os
import re
import glob
import time
from bs4 import BeautifulSoup, NavigableString

# ==============================================================================
# 0. USER CONFIGURATION
# ==============================================================================
# Leave as None to use the system's local time automatically.
# Or set a manual UTC offset (e.g., -3 for Argentina, 0 for England)
TIMEZONE_OFFSET = None

# ==============================================================================
# 1. AUTOMATIC ENVIRONMENT DETECTION (COLAB vs PC) AND HTML LOADING
# ==============================================================================
try:
    from google.colab import files as colab_files
    IN_COLAB = True
except ImportError:
    IN_COLAB = False

def safe_decode_bytes(byte_data):
    for enc in ("utf-8", "cp1252", "latin1"):
        try:
            return byte_data.decode(enc)
        except UnicodeDecodeError:
            continue
    return byte_data.decode("utf-8", errors="replace")

html = ""
if IN_COLAB:
    for old_file in glob.glob("*.html") + glob.glob("*.tex"):
        try:
            os.remove(old_file)
        except:
            pass

    print("Select your HTML file using the button below:")
    uploaded = colab_files.upload()
    if not uploaded:
        raise ValueError("No file was uploaded.")
    original_name = next(iter(uploaded))
    html = safe_decode_bytes(uploaded[original_name])
    base_name, _ = os.path.splitext(os.path.basename(original_name))
    if os.path.exists(original_name):
        os.remove(original_name)
    output_dir = "."
else:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(script_dir, "index.html")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"\n[!] 'index.html' not found.\n"
            f"Save your web page as 'index.html' in this folder:\n{script_dir}"
        )
    with open(path, "rb") as f:
        html = safe_decode_bytes(f.read())
    base_name = "index"
    output_dir = script_dir

soup = BeautifulSoup(html, 'html.parser')

# Automatic HTML language detection (English by default)
html_tag = soup.find('html')
lang_attr = html_tag.get('lang', 'en') if html_tag else 'en'
active_language = lang_attr.split('-')[0].strip().lower() or "en"


# ==============================================================================
# 2. DETECT LINKED IDs FOR INTERNAL HYPERLINKS
# ==============================================================================
linked_ids = set()

for a_tag in soup.find_all('a', href=True):
  href = a_tag['href'].strip()
  if href.startswith('#') and len(href) > 1:
    linked_ids.add(href[1:])


# ==============================================================================
# 3. CLEAN HTML -> LATEX CONVERSION ENGINE (EDITORIAL + PHYSICS STYLE)
# ==============================================================================
def safe_escape_latex(text):
    s = chr(36)
    # Safe splitting of math blocks ($...$ or $$...$$)
    simple_pattern = re.compile(r'(\x24\x24.*?\x24\x24|\x24.*?\x24|\\\[.*?\\\]|\\\(.*?\\\))', flags=re.DOTALL)
    parts = re.split(simple_pattern, text)
    result = []
    
    for part in parts:
        if part.startswith((s, r'\[', r'\(')):
            result.append(part)
        else:
            part = part.replace('\u00a0', '<<NBSP>>')
            part = part.replace('\\', r'\textbackslash{}')
            part = part.replace('{', r'\{')
            part = part.replace('}', r'\}')
            part = part.replace('&', r'\&')
            part = part.replace('%', r'\%')
            part = part.replace('#', r'\#')
            part = part.replace('_', r'\_')
            part = part.replace('^', r'\textasciicircum{}')
            part = part.replace('~', r'\textasciitilde{}')
            part = part.replace('\u00b7', r'\textperiodcentered{}')
            part = part.replace('<<NBSP>>', '~')
            result.append(part)
            
    return "".join(result)

def escape_url_latex(url):
    return url.replace('#', r'\#').replace('%', r'\%')


def convert_table_latex(table_node):
    rows = table_node.find_all('tr')
    if not rows:
        return ""
    
    matrix = []
    max_cols = 0
    
    for tr in rows:
        cells = tr.find_all(['th', 'td'])
        row_txt = ["".join(html_to_latex(h) for h in c.children).strip() for c in cells]
        max_cols = max(max_cols, len(row_txt))
        matrix.append(row_txt)
        
    if max_cols == 0:
        return ""
        
    alignment = "l" * max_cols
    lines = [
        "\\begin{table}[h]",
        "\\centering",
        f"\\begin{{tabular}}{{{alignment}}}",
        "\\hline"
    ]
    
    for idx, row in enumerate(matrix):
        while len(row) < max_cols:
            row.append("")
        lines.append(" & ".join(row) + " \\\\")
        if idx == 0:
            lines.append("\\hline")
            
    lines.extend([
        "\\hline",
        "\\end{tabular}",
        "\\end{table}\n"
    ])
    return "\n".join(lines)

# State control and nodes already extracted on the cover page
after_header = False
used_cover_nodes = set()

def html_to_latex(node):
    global after_header
    
    if isinstance(node, NavigableString):
        return safe_escape_latex(str(node))
    
    if id(node) in used_cover_nodes:
        return ""
    
    tag = node.name
    if tag in ['nav', 'button', 'script', 'style', 'footer']:
        return ""
    
    classes = node.get('class', [])
    if any(c.lower() in ['toolbar', 'buttons', 'controls', 'only-mobile'] for c in classes):
        return ""
    
    if tag == 'hr':
        after_header = False
        return "\n\\medskip\\par\\noindent\\rule{\\linewidth}{0.4pt}\\medskip\n\n"
    
    if tag == 'pre':
        after_header = False
        return f"\n\\begin{{verbatim}}\n{node.get_text()}\n\\end{{verbatim}}\n\n"
    
    if tag == 'table':
        after_header = False
        return "\n" + convert_table_latex(node) + "\n"
    
    latex_anchor = ""
    node_id = node.get('id')
    if node_id and node_id in linked_ids:
        latex_anchor = f"\\hypertarget{{{node_id}}}{{}}"
    
    content = "".join(html_to_latex(child) for child in node.children)
    
    if tag == "h2":
      clean_title = content.strip()
      space_below = "\\vspace{+1.20em}"

      # If it is the introduction, compensate for the extra space left by \end{center}
      if node.get("id") == "intro":
        space_above = "\n\\vspace{-0.90em}\n\n"
      elif after_header:
        space_above = ""
      else:
        space_above = "\n\\vspace{+1.20em}\n\n"

      after_header = True

      if "nop" in node.get("class", []):
        return f"{space_above}{latex_anchor}{{\\centering\\subsection*{{{clean_title}}}}}\n\n{space_below}\n\n"
      else:
        return f"{space_above}{latex_anchor}{{\\centering\\subsection*{{{clean_title}}}}}\\addcontentsline{{toc}}{{subsection}}{{{clean_title}}}\n\n{space_below}\n\n"

    if tag == "h3":
      clean_title = content.strip()
      space = "\\vspace{+1.20em}"
      space_above = "" if after_header else f"\n{space}\n\n"
      after_header = True

      if "nop" in node.get("class", []):
        # Those with class="nop" (DO NOT index)
        return f"{space_above}{latex_anchor}{{\\centering\\subsubsection*{{{clean_title}}}}}\n\n{space}\n\n"
      else:
        # Those WITHOUT class="nop" (DO index)
        return f"{space_above}{latex_anchor}{{\\centering\\subsubsection*{{{clean_title}}}}}\\addcontentsline{{toc}}{{subsubsection}}{{{clean_title}}}\n\n{space}\n\n"

    elif tag == "p":
      clean_text = content.strip()
      if not clean_text and not latex_anchor:
        return ""
      vsp = "\\vspz" if after_header else "\\vsps"
      after_header = False
      return f"{latex_anchor}{vsp} \\par \\noindent {clean_text}\n\n"
        
    elif tag in ['b', 'strong']:
        return f"{latex_anchor}\\textbf{{{content}}}"
    elif tag in ['i', 'em']:
        return f"{latex_anchor}\\textit{{{content}}}"
    elif tag == 'u':
        return f"{latex_anchor}\\underline{{{content}}}"
    elif tag == 'small':
        return f"{latex_anchor}{{\\small {content}}}"
    elif tag == 'sup':
        return f"{latex_anchor}\\textsuperscript{{{content}}}"
    elif tag == 'sub':
        return f"{latex_anchor}\\textsubscript{{{content}}}"
    elif tag == 'code':
        return f"{latex_anchor}\\texttt{{{content}}}"
    elif tag == 'blockquote':
        after_header = False
        return f"\n{latex_anchor}\\begin{{quote}}\n{content.strip()}\n\\end{{quote}}\n\n"
    elif tag == "ul":
      vsp = "\\vspz" if after_header else "\\vsps"
      after_header = False
      return f"{latex_anchor}{vsp} \\par \\noindent \\begin{{itemize}}\n{content}\\end{{itemize}}\n\n"
    elif tag == "ol":
      vsp = "\\vspz" if after_header else "\\vsps"
      after_header = False
      return f"{latex_anchor}{vsp} \\par \\noindent \\begin{{enumerate}}\n{content}\\end{{enumerate}}\n\n"
    elif tag == "li":
      is_first = node.find_previous_sibling("li") is None
      li_space = "\\vspt " if is_first else "\\vspl "
      return f"  {li_space}\\item {latex_anchor}{content.strip()}\n"
    elif tag == 'br':
        return " \\\\\n"
    elif tag == 'a':
        href = node.get('href', '').strip()
        link_text = content.strip()
        if href.startswith('#') and len(href) > 1:
            destination = href[1:]
            return f"{latex_anchor}\\hyperlink{{{destination}}}{{{link_text}}}"
        elif href.startswith('http://') or href.startswith('https://'):
            safe_url = escape_url_latex(href)
            return f"{latex_anchor}\\href{{{safe_url}}}{{{link_text}}}"
            # return f"{latex_anchor}\\href{{{safe_url}}}{{\\footnotesize\\texttt{{{link_text}}}}}"
        else:
            return f"{latex_anchor}{link_text}"
    else:
        return f"{latex_anchor}{content}"


# ==============================================================================
# 4. PREAMBLE AND DYNAMIC COVER PAGE GENERATOR
# ==============================================================================
def build_preamble(language, metadata, cover_data):
    babel_map = {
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
        "tr": "turkish"
    }
    babel_lang = babel_map.get(language, "english")
    french_line = "\\frenchspacing" if language != "en" else "%\\frenchspacing"
    s = chr(36)
    
    # Metadata for hyperref (from <head>)
    pdf_title = metadata.get("title", cover_data.get("title", ""))
    pdf_author = metadata.get("author", cover_data.get("author", ""))
    pdf_subject = metadata.get("description", "")
    pdf_keywords = metadata.get("keywords", "")
    
    lines = [
        "\\documentclass[10pt,fleqn]{article}",
        "%\\documentclass[a4paper,10pt]{article}",
        "%\\documentclass[letterpaper,10pt]{article}",
        "",
        "%\\usepackage[dvips]{geometry}",
        "%\\geometry{papersize={162.0mm,240.0mm}}",
        "%\\geometry{totalwidth=141.0mm,totalheight=204.0mm}",
        "\\usepackage[papersize={162.0mm,240.0mm},totalwidth=141.0mm,totalheight=204.0mm]{geometry}",
        "",
        f"\\usepackage[{babel_lang}]{{babel}}",
        "\\usepackage[utf8]{inputenc}",
        "%\\usepackage[latin1]{inputenc}",
        "%\\usepackage[T1]{fontenc}",
        "%\\usepackage{ae,aecompl}",
        "%\\usepackage{mathptmx}",
        "%\\usepackage{pslatex}",
        "%\\usepackage{lmodern}",
        "\\usepackage{amsfonts}",
        "\\usepackage{amsmath}",
        "\\usepackage{amssymb}",
        "\\usepackage{textcase}",
        "%\\usepackage{graphicx}",
        "%\\usepackage{booktabs}",
        "%\\usepackage{siunitx}",
        "%\\usepackage{physics}",
        "%\\usepackage{float}",
        "%\\usepackage{bm}",
        "",
        french_line,
        "",
        "% Data 1",
        "\\usepackage{hyperref}",
        "\\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue,bookmarksopen=true}",
        "\\hypersetup{bookmarksnumbered=true,pdfstartview=FitH,pdfpagemode=UseOutlines}",
        "%\\hypersetup{bookmarksnumbered=true,pdfstartview=FitH,pdfpagemode=UseNone}",
        f"\\hypersetup{{pdftitle={{{pdf_title}}}}}",
        f"\\hypersetup{{pdfauthor={{{pdf_author}}}}}"
    ]
    
    if pdf_subject:
        lines.append(f"\\hypersetup{{pdfsubject={{{pdf_subject}}}}}")
    if pdf_keywords:
        lines.append(f"\\hypersetup{{pdfkeywords={{{pdf_keywords}}}}}")
          
    lines.extend(["", "% Data 2"])
    
    title_a = metadata.get("title") or cover_data["title"]
    title_b = cover_data["title"]
    # title_b = cover_data["title"].upper()
    
    lines.append(f"\\newcommand{{\\myTitleA}}{{{title_a}}}")
    lines.append(f"\\newcommand{{\\myTitleB}}{{\\MakeTextUppercase{{{title_b}}}}}")
    # lines.append(f"\\newcommand{{\\myTitleB}}{{\\MakeUppercase{{{title_b}}}}}")
    # lines.append(f"\\newcommand{{\\myTitleB}}{{{title_b}}}")
    
    if cover_data.get("author"):
        lines.append(f"\\newcommand{{\\myName}}{{{cover_data['author']}}}")
        
    if cover_data.get("license"):
        lines.append(f"\\newcommand{{\\myLicense}}{{{cover_data['license']}}}")
        
    if cover_data.get("orcid"):
        safe_orcid = escape_url_latex(cover_data["orcid"])
        lines.append(f"\\newcommand{{\\myOrcid}}{{{safe_orcid}}}") 
 
    if cover_data.get("year"):
        lines.append(f"\\newcommand{{\\myYear}}{{{cover_data['year']}}}")
        
    if cover_data.get("city"):      
        lines.append(f"\\newcommand{{\\myCity}}{{{cover_data['city']}}}")
        
    if cover_data.get("country"):
        lines.append(f"\\newcommand{{\\myCountry}}{{{cover_data['country']}}}")
        
    abstract_tex = cover_data.get("abstract", "")
    
    lines.append(f"\\newcommand{{\\myAbstract}}{{{abstract_tex}}}")
    
    keywords_tex = cover_data.get("keywords", "")
    
    lines.append(f"\\newcommand{{\\myKeywords}}{{{keywords_tex}}}")
    
    notes_tex = cover_data.get("notes", "")
    
    lines.extend(["", "% Data 3", f"\\newcommand{{\\myNotes}}{{", notes_tex, "}"])
    
    lines.extend([
        "",
        "% Macros",
        "\\newcommand{\\vspz}{}",
        "\\newcommand{\\vsps}{\\medskip}",
        "\\newcommand{\\vspt}{}",
        "\\newcommand{\\vspl}{}",
        "\\newcommand{\\vspa}{\\smallskip}",
        "\\newcommand{\\vspb}{\\medskip}",
        "\\newcommand{\\vspc}{\\bigskip}",
        "\\newcommand{\\vet}{\\smallskip}",
        "\\newcommand{\\vek}{\\bigskip \\medskip}",
        "",
        "\\setlength{\\arraycolsep}{1.74pt}",
        "",
        "%\\ccl Attribution 4.0 International License",
        "%\\cct Attribution 4.0 International License",
        f"%\\newcommand{{\\ccl}}{{{s}{{\\large{{\\textcircled{{\\raisebox{{+0.8pt}}{{{{\\scriptsize{{{{\\textsf{{cc}}}}}}}}}}}}}}}}{s}\\;}}",
        f"%\\newcommand{{\\cct}}{{{s}{{\\normalsize{{\\textcircled{{\\raisebox{{+1.00pt}}{{{{\\tiny{{{{\\texttt{{cc}}}}}}}}}}}}}}}}{s}\\;}}",
        "",
        f"\\newcommand{{\\med}}{{\\raise.5ex\\hbox{{{s}\\scriptstyle 1{s}}}\\kern-.15em/\\kern-.09em\\lower.25ex\\hbox{{{s}\\scriptstyle 2{s}}}}}",
        f"\\newcommand{{\\met}}{{\\raise.5ex\\hbox{{{s}\\scriptstyle 1{s}}}\\kern-.15em/\\kern-.09em\\lower.25ex\\hbox{{{s}\\scriptstyle 3{s}}}}}",
        "",
        "\\begin{document}",
        "",
        "\\enlargethispage{+0.00em}",
        "",
        f"\\section*{{}}\\addcontentsline{{toc}}{{section}}{{\\myTitleA}}",
        "",
        f"\\vspace{{-1.5em}}",
        "",
        "\\begin{center}",
        "",
        f"{{\\LARGE \\myTitleB}}"
    ])
    
    if cover_data.get("author"):
        lines.extend(["", "\\vek", "", f"{{\\large \\myName}}"])
        
    has_small_block = any(cover_data.get(k) for k in ["license", "orcid", "year", "city", "country"])
    if has_small_block:
        lines.extend(["", "\\vek", "", "\\small"])
        
        if cover_data.get("license"):
            lines.extend(["", "\\myLicense"])
            
        location_line = []
        if cover_data.get("orcid"):
            location_line.append(
              f"\\href{{\\myOrcid}}{{\\scriptsize{{ORCID}}}}"
          )
        if cover_data.get("year") or cover_data.get("city"):
            if location_line:
                location_line.append("\\S \\")
            date_place_parts = []
            if cover_data.get("year"):
                date_place_parts.append(f"(\\myYear)")
            if cover_data.get("city"):
                date_place_parts.append(f"\\myCity")
            location_line.append(" ".join(date_place_parts))
            
        if location_line:
            lines.extend(["", "\\vet", "", " ".join(location_line)])
            
        if cover_data.get("country"):
            lines.extend(["", "\\vet", "", "\\myCountry"])
            
    if abstract_tex or keywords_tex:
        lines.extend(["", "\\bigskip \\bigskip", ""])
        parbox_content = "\\myAbstract"
        if keywords_tex:
            kw_break = "\\vspace{+0.45em}\\\\" if abstract_tex else ""
            parbox_content += f"{kw_break}{{\\footnotesize \\myKeywords}}"
        lines.append(f"\\parbox{{127.00mm}}{{{parbox_content}}}")
            
    if notes_tex:
        lines.extend([
            "",
            "\\bigskip",
            "",
            "\\parbox{127.00mm}{\\myNotes}"
        ])
        
    lines.extend([
        "",
        "\\end{center}",
        "",
        "\\normalsize",
        ""
    ])
    return "\n".join(lines)


# ==============================================================================
# 5. METADATA (<HEAD>), COVER PAGE (<BODY>) EXTRACTION, AND CONVERSION
# ==============================================================================
metadata = {}
head_tag = soup.find('head')
if head_tag:
    title_head = head_tag.find('title')
    if title_head:
        metadata["title"] = safe_escape_latex(title_head.get_text(" ", strip=True))
    for meta_name in ["author", "description", "keywords"]:
        m_tag = head_tag.find('meta', attrs={'name': re.compile(f'^{meta_name}$', re.IGNORECASE)})
        if m_tag and m_tag.get('content'):
            metadata[meta_name] = safe_escape_latex(m_tag['content'].strip())

body_tag = soup.find('body') or soup
cover_data = {}

def extract_and_mark(id_html, latex_mode=False):
    node = body_tag.find(id=id_html)
    if not node:
        return ""
    if latex_mode:
        if len(node.find_all(recursive=False)) == 1 and node.find('small'):
            inner = node.find('small')
            value = "".join(html_to_latex(h) for h in inner.children).strip()
        else:
            value = "".join(html_to_latex(h) for h in node.children).strip()
    else:
        value = safe_escape_latex(node.get_text(" ", strip=True))
        
    used_cover_nodes.add(id(node))
    parent = node.parent
    if parent and parent.name == 'p':
        child_ids = {h.get('id') for h in parent.find_all(id=True)}
        if child_ids.issubset({'myOrcid', 'myYear', 'myCity', 'myLicense', 'myCountry'}):
            used_cover_nodes.add(id(parent))
    return value

title_node = body_tag.find(id='myTitle') or body_tag.find('h1')
if title_node:
    cover_data["title"] = safe_escape_latex(title_node.get_text(" ", strip=True))
    used_cover_nodes.add(id(title_node))
else:
    cover_data["title"] = metadata.get("title", "Document Title")

cover_data["author"] = extract_and_mark("myName") or metadata.get("author", "")
cover_data["license"] = extract_and_mark("myLicense")
cover_data["year"] = extract_and_mark("myYear")
cover_data["city"] = extract_and_mark("myCity")
cover_data["country"] = extract_and_mark("myCountry")

orcid_node = body_tag.find(id='myOrcid')
if orcid_node:
    if orcid_node.name == 'a' and orcid_node.get('href'):
        cover_data["orcid"] = orcid_node['href'].strip()
    else:
        inner_a = orcid_node.find('a', href=True)
        cover_data["orcid"] = inner_a['href'].strip() if inner_a else orcid_node.get_text(" ", strip=True)
    used_cover_nodes.add(id(orcid_node))
    if orcid_node.parent and orcid_node.parent.name == 'p':
        child_ids = {h.get('id') for h in orcid_node.parent.find_all(id=True)}
        if child_ids.issubset({'myOrcid', 'myYear', 'myCity', 'myLicense', 'myCountry'}):
            used_cover_nodes.add(id(orcid_node.parent))

cover_data["abstract"] = extract_and_mark("myAbstract", latex_mode=True)
cover_data["keywords"] = extract_and_mark("myKeywords", latex_mode=True)

notes_node = body_tag.find(id="myNotes")
if notes_node:
    note_parts = []
    for child in notes_node.children:
        if isinstance(child, NavigableString):
            continue
        converted = html_to_latex(child).strip()
        if converted:
            note_parts.append(converted)
    cover_data["notes"] = "\n".join(note_parts) if note_parts else ""

    used_cover_nodes.add(id(notes_node))
    for desc in notes_node.descendants:
        used_cover_nodes.add(id(desc))
else:
    cover_data["notes"] = ""

after_header = False
latex_body = html_to_latex(body_tag)
latex_body = re.sub(r'\n{3,}', '\n\n', latex_body).strip()

preamble = build_preamble(active_language, metadata, cover_data)
final_code = f"{preamble}\n{latex_body}\n\n\\end{{document}}\n"

if TIMEZONE_OFFSET is None:
    now = time.localtime()
else:
    now = time.gmtime(time.time() + (TIMEZONE_OFFSET * 3600))
# Calculate elapsed seconds in the current day (0 to 86399)
day_seconds = now.tm_hour * 3600 + now.tm_min * 60 + now.tm_sec
# Format as YYMMDD-SSSSSS (e.g., '261204-046740')
time_id = f"{time.strftime('%y%m%d', now)}-{day_seconds:06d}"
output_name = f"{base_name}-{time_id}.tex"

# import random
# random_id = random.randint(100000, 999999)
# output_name = f"{base_name}-{random_id}.tex"
# output_name = f"{base_name}.tex"

if output_dir == ".":
    full_output_path = output_name
else:
    full_output_path = os.path.join(output_dir, output_name)

with open(full_output_path, "w", encoding="utf-8") as f:
    f.write(final_code)

print(f"Conversion successful! [Detected language: {active_language} | Encoding: UTF-8]")
print(f"File saved as: {full_output_path}")

if IN_COLAB:
    print("Starting automatic download...")
    time.sleep(0.5)
    colab_files.download(full_output_path)

