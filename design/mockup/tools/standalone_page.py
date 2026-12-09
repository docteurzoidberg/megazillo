#!/usr/bin/env python3
"""One-file version of design/mockup/ for the claude.ai artifact: three.js and the page code in one script, the
model in base64, everything inline.

Usage: python3 standalone_page.py <work dir>
  -> <work dir>/megazillo-exploded.html, to publish, and <work dir>/test.html, to serve with serve_csp.py.

An artifact applies no importmap and loads no .glb next to the page: index.html, main.js and megazillo.glb stay as
they are for an ordinary server, this page does without them. three.js is installed in the work dir, at the version
of the importmap of index.html. Taken from the Raidmaster 403 and Claudemetre pages.
"""
import base64
import re
import subprocess
import sys
from pathlib import Path

ESBUILD = "0.25.10"
PAGE = Path(__file__).resolve().parents[1]
MODEL = "megazillo.glb"
LOAD = '''{
  const s = atob(window.__model);
  const bytes = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) bytes[i] = s.charCodeAt(i);
  // An artifact refuses fetch(blob:): without createImageBitmap, three loads the model textures through <img>.
  const cib = globalThis.createImageBitmap;
  globalThis.createImageBitmap = undefined;
  const restore = () => { globalThis.createImageBitmap = cib; };
  new GLTFLoader().parse(bytes.buffer, "", (gltf) => { restore(); prepare(gltf); }, (error) => {
    restore();
    console.error(error);
    waitingState = "error";
    waiting.textContent = t("error");
  });
}
'''

work = Path(sys.argv[1]).resolve()
work.mkdir(parents=True, exist_ok=True)
html = (PAGE / "index.html").read_text(encoding="utf-8")
three = re.search(r"three@([\d.]+)/build", html).group(1)
subprocess.run(["npm", "install", "--silent", "--no-audit", "--no-fund", f"three@{three}", f"esbuild@{ESBUILD}"],
               cwd=work, check=True)

js, n = re.subn(r'new GLTFLoader\(\)\.load\(\s*"' + re.escape(MODEL) + r'",\s*prepare,.*?\n\);\n', LOAD,
                (PAGE / "main.js").read_text(encoding="utf-8"), flags=re.S)
assert n == 1, "model loading not found in main.js"
(work / "main.js").write_text(js, encoding="utf-8")
subprocess.run([str(work / "node_modules/.bin/esbuild"), "main.js", "--bundle", "--format=iife", "--minify",
                "--target=es2022", "--outfile=bundle.js", "--log-level=warning"], cwd=work, check=True)
code = (work / "bundle.js").read_text(encoding="utf-8")
assert "</script" not in code

title = re.search(r"<title>(.*?)</title>", html).group(1)
body = re.search(r'<body>(.*?)<script type="module"', html, re.S).group(1)
css = (PAGE / "style.css").read_text(encoding="utf-8")
fonts = [f for f in re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*>', html) if "style.css" not in f]
head = (f'<title>{title}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        + "\n".join(fonts) + "\n<style>\n" + css + "</style>\n")
glb = base64.b64encode((PAGE / MODEL).read_bytes()).decode()
page = head + body + '<script>window.__model="' + glb + '";</script>\n<script>' + code + "</script>\n"
(work / "megazillo-exploded.html").write_text(page, encoding="utf-8")

size = len(page.encode()) / 1e6
print(f"{work / 'megazillo-exploded.html'}: {size:.2f} MB, three {three}")
assert size < 16, "over the size limit of an artifact"

# Test page: the claude.ai one has a nonce CSP and a non-configurable window.claude
trial = page.replace("<script>", '<script nonce="t">')
(work / "test.html").write_text(
    '<!doctype html><html lang="fr"><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    '<script nonce="t">Object.defineProperty(window,"claude",{value:{},configurable:false})</script>' + trial,
    encoding="utf-8")
