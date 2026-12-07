#!/usr/bin/env python3
"""Apply the honeystorm.com direction E subpage style (D75, PVTI_lADOD779R84BullCzhPNrxE).
Idempotent: adds the two stylesheet links and a top bar (marker-delimited) to every real page. Page content is left alone.
Skips the home page, assets, and meta-refresh redirect stubs. Run from the repo root: python3 _tools/apply-e-style.py [--check]"""
import re, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", "_tools", "assets", "node_modules"}
LINKS = '<link rel="stylesheet" href="/assets/hs.css"><link rel="stylesheet" href="/assets/sub.css">'
BOLT = '<svg height="22" viewBox="0 0 106 170" aria-hidden="true"><path d="M62 0 L8 96 H46 L30 170 L98 64 H58 Z" fill="currentColor"/></svg>'
TOP = ('<!-- HSTOP:START --><div class="hs-top"><div class="hs-bar"><a class="hs-lg" href="/">' + BOLT + 'HONEY <b>STORM</b></a>'
       '<nav class="hs-nv" aria-label="Sections"><a class="opt" href="https://platform.88eggs.com/store/honeystorm" target="_blank" rel="noopener">Shop</a>'
       '<a href="/books/">Books</a><a class="opt" href="/#watch">Watch</a><a class="opt" href="/#follow">Follow</a></nav></div></div><!-- HSTOP:END -->')

def apply(s):
    s = re.sub(r'<!-- HSTOP:START -->.*?<!-- HSTOP:END -->', '', s, flags=re.S)
    s = s.replace(LINKS, '')
    s = s.replace('</head>', LINKS + '</head>', 1)
    s = re.sub(r"(style-src )('unsafe-inline')", r"\1'self' \2", s) if "style-src 'self'" not in s else s
    s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + TOP, s, count=1)
    return s

def pages():
    for p in sorted(ROOT.rglob('*.html')):
        rel = p.relative_to(ROOT)
        if rel.parts[0] in SKIP or str(rel) == 'index.html':
            continue
        t = p.read_text()
        if 'http-equiv="refresh"' in t:
            continue
        yield p, t

def main():
    check = '--check' in sys.argv
    n = bad = 0
    for p, t in pages():
        new = apply(t)
        if new != t:
            bad += 1
            if not check:
                p.write_text(new)
        n += 1
    print(f'{n} pages, {bad} {"out of date" if check else "updated"}')
    return 1 if (check and bad) else 0

if __name__ == '__main__':
    sys.exit(main())
