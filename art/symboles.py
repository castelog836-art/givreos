"""GTK recolore le remplissage des icones symboliques, pas leurs traits : transforme donc les traits
des symboles du pack en formes pleines. Usage : symboles.py dossier-symbolic  (pip install picosvg)"""
import sys, re
from pathlib import Path
from picosvg.svg import SVG
ok = ko = 0
for f in Path(sys.argv[1]).rglob('*.svg'):
    t = f.read_text()
    if 'stroke' not in t: continue
    t = t.replace('currentColor', '#2e3436')
    try:
        p = SVG.fromstring(t).topicosvg(inplace=False)
        d = [(s.as_path().d, s.opacity) for s in p.shapes()]
        assert d
        f.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 48 48">' + ''.join(
            f'<path fill="#2e3436"{"" if o == 1 else f" opacity=\"{o}\""} d="{x}"/>' for x, o in d) + '</svg>'); ok += 1
    except Exception as e: ko += 1; print(f.name, repr(e)[:100])
print(ok, 'convertis,', ko, 'echecs')
