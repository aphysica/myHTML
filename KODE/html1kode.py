# ==============================================================================
# HTML KODE ( html1kode.py )
# Zone B Assembler & Live Watcher for myHTML Suite
# Developers: Alex and Gemini ( License: MIT )
# Version: 0.1.0
# ==============================================================================

import sys
import time
import shutil
import argparse
import subprocess
import webbrowser
from pathlib import Path

STARTER_BODY = """<!-- ====================================================================== -->
<!-- ZONE B: MAIN BODY (Edit freely here — assembled into index.html)       -->
<!-- ====================================================================== -->

<section id="sec-intro">
  <h2>Introduction</h2>
  <p>Write your article body here using clean semantic HTML5 and MathJax ($E = mc^2$).</p>
</section>
"""

def ensure_body_file(kode_folder: Path) -> Path:
    body_file = kode_folder / "body.html"
    model_file = kode_folder / "body_model.html"

    if not body_file.exists():
        if model_file.exists():
            shutil.copy2(model_file, body_file)
            print(f"\n[INIT] Created '{body_file.name}' from '{model_file.name}'.")
        else:
            body_file.write_text(STARTER_BODY, encoding="utf-8")
            print(f"\n[INIT] Created starter '{body_file.name}' in KODE/.")
    return body_file

def assemble_index(kode_folder: Path, silent_if_unchanged: bool = False) -> Path:
    index_file = kode_folder / "index.html"
    body_file = ensure_body_file(kode_folder)

    if not index_file.exists():
        print("\n[ERROR] 'KODE/index.html' not found. Run 'python ../DATA/html1data.py -i' first.\n")
        exit(1)

    index_html = index_file.read_text(encoding="utf-8")
    body_html = body_file.read_text(encoding="utf-8").strip()

    header_end_tag = "</header>"
    article_end_tag = "</article>"

    if header_end_tag not in index_html or article_end_tag not in index_html:
        print("\n[ERROR] 'KODE/index.html' is missing '</header>' or '</article>' markers.\n")
        exit(1)

    zone_a_part, rest = index_html.split(header_end_tag, 1)
    _, closing_part = rest.rsplit(article_end_tag, 1)

    new_index_html = (
        f"{zone_a_part}{header_end_tag}\n\n"
        f"{body_html}\n\n"
        f"    {article_end_tag}{closing_part}"
    )

    if new_index_html != index_html:
        index_file.write_text(new_index_html, encoding="utf-8")
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] [OK] Assembled 'body.html' -> 'index.html'")
    elif not silent_if_unchanged:
        print("[OK] 'index.html' is already up to date with 'body.html'.")

    return index_file

def watch_body(kode_folder: Path, open_browser: bool = False):
    index_file = assemble_index(kode_folder, silent_if_unchanged=True)
    body_file = kode_folder / "body.html"

    if open_browser:
        webbrowser.open(index_file.resolve().as_uri())

    print(f"\n[WATCH] Watching '{body_file.name}' for changes... (Press Ctrl+C to stop)\n")
    last_mtime = body_file.stat().st_mtime

    try:
        while True:
            time.sleep(0.5)
            if body_file.exists():
                current_mtime = body_file.stat().st_mtime
                if current_mtime != last_mtime:
                    last_mtime = current_mtime
                    assemble_index(kode_folder, silent_if_unchanged=True)
    except KeyboardInterrupt:
        print("\n[STOP] Watcher stopped.\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HTML KODE — Zone B Assembler (myHTML Suite)")
    parser.add_argument("-w", "--watch", action="store_true", help="Watch body.html and auto-assemble index.html on save")
    parser.add_argument("-o", "--open", action="store_true", help="Open index.html in the default web browser")
    parser.add_argument("-l", "--lite", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("-c", "--check", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("-u", "--update-data", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("-s", "--status", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()

    current_folder = Path(__file__).resolve().parent
    root_folder = current_folder.parent
    if args.lite:
        cmd = [sys.executable, str(root_folder / "LITE" / "html1lite.py")]
        if args.watch: cmd.append("-w")
        if args.open: cmd.append("-o")
        subprocess.run(cmd)
        exit(0)
    if args.check:
        subprocess.run([sys.executable, str(root_folder / "CODE" / "html1check.py")])
        exit(0)
    if args.update_data:
        subprocess.run([sys.executable, str(root_folder / "DATA" / "html1data.py"), "-u"])
        exit(0)
    if args.status:
        subprocess.run([sys.executable, str(root_folder / "DATA" / "html1data.py"), "-s"])
        exit(0)
    if args.watch:
        watch_body(current_folder, open_browser=args.open)
    else:
        idx = assemble_index(current_folder)
        if args.open:
            webbrowser.open(idx.resolve().as_uri())
