"""Cree le theme de fenetres GivreOS a partir de Greybird-dark (GPL-2+), aux couleurs du pack d'icones :
gris -> bleu marine, bleu -> bleu glace. Usage : theme.py dossier-Greybird-dark dossier-sortie"""
import colorsys, re, shutil, sys, os
from pathlib import Path
import numpy as np
from PIL import Image
S, D = Path(sys.argv[1]), Path(sys.argv[2])
# variantes : decalage de teinte en degres, facteur de saturation des accents
NOM = D.name; DEC, SAT = (float(sys.argv[3])/360, float(sys.argv[4])) if len(sys.argv) > 4 else (0, 1); CLAIR = NOM.endswith('Clair')
def teinte(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r/255, g/255, b/255); l0 = l
    if max(r, g, b)-min(r, g, b) <= 14:                       # gris
        if CLAIR: h, s = 203/360, .30 if l < .97 else .5
        elif l < .42: h, s, l = 209/360, .46*min(1, SAT+.1), l*.64
        elif l < .80: h, s = 205/360, .22
        elif l < .999: h, s = 195/360, .40
    elif 200/360 < h < 225/360:                               # accent bleu
        h, s, l = 203/360, .74*SAT, min(l*1.09, .9)
    if s and (max(r, g, b)-min(r, g, b) <= 14 or 195/360 < h < 230/360) and l0 < .999: h = (h+DEC) % 1
    return tuple(round(c*255) for c in colorsys.hls_to_rgb(h, l, s))
hexa = lambda m: '#%02x%02x%02x' % teinte(*(int(m[1][i:i+2], 16) for i in (0, 2, 4)))
def rgba(m):
    r, g, b = (int(x) for x in m[2].split(',')[:3])
    if r == g == b and r in (0, 255): return m[0]
    return m[1] + '%d, %d, %d' % teinte(r, g, b)
for d in ('gtk-2.0', 'gtk-3.0', 'xfwm4'):
    for f in (S/d).rglob('*'):
        if f.is_dir() or f.suffix == '.gresource': continue
        o = D/f.relative_to(S); o.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix == '.png':
            a = np.array(Image.open(f).convert('RGBA')); c, i = np.unique(a[..., :3].reshape(-1, 3), axis=0, return_inverse=True)
            a[..., :3] = np.array([teinte(*map(int, x)) for x in c], np.uint8)[i.ravel()].reshape(a.shape[0], a.shape[1], 3)
            Image.fromarray(a).save(o)
        elif f.suffix in ('.css', '.svg', '.xpm', '.rc') or f.name in ('gtkrc', 'themerc'):
            t = f.read_text(encoding='utf-8', errors='surrogateescape')
            t = re.sub(r'#([0-9a-fA-F]{6})(?![0-9a-fA-F])', hexa, t)
            if f.suffix == '.css': t = re.sub(r'(?<=: )#222(?=;)', '#0f1d2e', t)
            if f.suffix == '.css': t = re.sub(r'(rgba?\()(\d+, *\d+, *\d+)', rgba, t)
            o.write_text(t, encoding='utf-8', errors='surrogateescape')
        else: shutil.copyfile(f, o)
(D/'index.theme').write_text('[Desktop Entry]\nType=X-GNOME-Metatheme\nName='+NOM+'\nComment=Theme glace, derive de Greybird\n\n[X-GNOME-Metatheme]\nGtkTheme='+NOM+'\nMetacityTheme='+NOM+'\nIconTheme=GivreOS\nCursorTheme=GivreOS-Cursors\n')
(D/'LICENCE.txt').write_text("Derive du theme Greybird de l'equipe Shimmer Project (GPL-2+ et CC-BY-SA-3.0).\nSource : https://github.com/shimmerproject/Greybird - couleurs modifiees par art/theme.py\n")
css = '''
/* --- GivreOS --- */
button:checked, notebook > header > tabs > tab:checked { border-color: #3f9fd0; }
entry:focus, spinbutton:focus { border-color: #7bdcf7; box-shadow: inset 0 0 0 1px alpha(#7bdcf7, 0.55); }
progressbar > trough > progress, scale > trough > highlight { background-image: linear-gradient(to right, #3a9dd8, #81ecfc); border-color: #2a78ad; }
switch:checked { background-image: none; background-color: #2f8fc8; }
link, *:link { color: #81ecfc; }
.xfce4-panel button:checked { box-shadow: inset 0 -2px #7bdcf7; }
#whiskermenu-window { border: 1px solid #2c5f8c; }
'''
def tourner(m):
    r, g, b = (int(m[1][i:i+2], 16)/255 for i in (0, 2, 4)); h, l, v = colorsys.rgb_to_hls(r, g, b)
    if CLAIR: l = min(l, .42)
    return '#%02x%02x%02x' % tuple(round(c*255) for c in colorsys.hls_to_rgb((h+DEC) % 1, l, v*SAT))
css = re.sub(r'#([0-9a-f]{6})', tourner, css)
for n in ('gtk.css', 'gtk-dark.css'):
    if not (D/'gtk-3.0'/n).exists(): continue
    with open(D/'gtk-3.0'/n, 'a') as f: f.write(css)
