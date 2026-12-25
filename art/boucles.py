"""Fonds animes en boucle parfaite, musiques d'ambiance, sons du module Ambiance, images de demarrage.  Usage : boucles.py overlay"""
import sys, os, math, random, subprocess, wave; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intros import *
O = sys.argv[1]; D = O+'/usr/share/givre/fonds-animes'; os.makedirs(D, exist_ok=True); T = 12; N = T*FPS; TAU = 2*math.pi
def video(nom, gen):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-tune', 'animation', '-an', f'{D}/{nom}.mp4'], stdin=subprocess.PIPE)
    for s in gen: s.flush(); p.stdin.write(s.get_data())
    p.stdin.close(); p.wait(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/{nom}.mp4', '-frames:v', '1', '-vf', 'scale=480:270', '-q:v', '3', f'{D}/{nom}.jpg']); print(nom, flush=True)
def neige_sur(img, nb=420):
    from PIL import Image
    im = np.array(Image.open(img).convert('RGB').resize((W, H), 1)); b = np.zeros((H, W, 4), np.uint8); b[..., :3] = im[..., ::-1]; fd = cairo.ImageSurface.create_for_data(b, cairo.FORMAT_RGB24, W, H, W*4)
    r = random.Random(6); fl = [(r.random()*W, r.random()*(H+60), r.choice((1, 1, 1, 2, 2, 3)), r.randint(1, 3), r.random()*6, r.random()) for _ in range(nb)]
    for n in range(N):
        t = n/N; s, c = neuf(); c.set_source_surface(fd); c.paint()
        for x, y, v, k, ph, q in fl:
            yy = (y+t*v*(H+60)) % (H+60)-30; xx = x+math.sin(TAU*t*k+ph)*22*v; R = v*(1.1+q)
            if v == 3 and q > .4: flocon(c, xx, yy, 13+q*12, 1, ph+TAU*t*(1 if q > .7 else -1)/6*6, .10, (1, 1, 1), .75)
            else: c.set_source_rgba(1, 1, 1, .35+.18*v); c.arc(xx, yy, R, 0, 7); c.fill()
        yield s
def aurore_boucle():
    from PIL import Image
    w, hh = W//6, H//6; X = np.arange(w)/w; Y = (np.arange(hh)/hh)[:, None]; it = aurore(); s0 = None
    r = random.Random(2); et = [(r.random()*W, r.random()**1.4*H*.6, r.uniform(.5, 1.8), r.random()*6, r.randint(1, 4)) for _ in range(380)]; rg = np.random.default_rng(3); ch = []
    for k, (h, col) in enumerate(((.66, (.16, .33, .46)), (.75, (.09, .21, .33)), (.86, (.045, .11, .19)), (.97, (.018, .045, .085)))):
        x = np.arange(0, W+7, 6); ch.append((h, col, x, sum(np.interp(x/pas, np.arange(200), rg.uniform(-1, 1, 200))*am for pas, am in ((260-k*30, 80), (90, 34), (30, 12), (11, 4)))))
    for n in range(N):
        a0 = TAU*n/N; s, c = neuf(); ciel(c, (.01, .02, .055), (.16, .38, .48), (.03, .10, .19))
        for x, y, q, ph, k in et: c.set_source_rgba(1, 1, 1, .35+.4*math.sin(a0*k/1+ph)**2); c.arc(x, y, q, 0, 7); c.fill()
        A = np.zeros((hh, w, 3))
        for b, ht, col, f, ph, v in ((.55, .42, (.2, 1, .68), 1, .3, 1), (.45, .36, (.25, .72, 1), 1.5, 2, -1), (.35, .28, (.72, .42, 1), 2.1, 4, 2)):
            e = b+.08*np.sin(X*6*f+ph+a0*v)+.03*np.sin(X*17*f+a0*v*2); ra = .55+.27*np.sin(X*70*f+5*np.sin(X*8+a0)+a0*2)+.18*np.sin(X*150-a0*3); d = (e-Y)/ht
            A += (np.where(d > 0, np.exp(-d*2.8)*np.clip(d*13, 0, 1), 0)*ra*.7)[..., None]*np.array(col)
        a = np.clip(A.max(2), 0, 1); k = np.zeros((hh, w, 4), np.uint8); k[..., :3] = np.minimum(A[..., ::-1], a[..., None])*255; k[..., 3] = a*255; k = np.ascontiguousarray(k)
        c.save(); c.scale(6, 6); c.set_operator(cairo.OPERATOR_SCREEN); c.set_source_surface(cairo.ImageSurface.create_for_data(k, cairo.FORMAT_ARGB32, w, hh, w*4)); c.paint(); c.restore()
        for h, col, x, y in ch:
            c.move_to(0, H); [c.line_to(xx, h*H+yy) for xx, yy in zip(x, y)]; c.line_to(W, H); c.set_source_rgb(*col); c.fill()
        yield s
video('aurore', aurore_boucle()); B = O+'/usr/share/backgrounds/givre/'
for nom, f in (('neige-de-nuit', 'givre.png'), ('neige-de-jour', 'plein-jour.jpg'), ('neige-violette', 'aurore-violette.jpg')): video(nom, neige_sur(B+f))
# --- musiques d'ambiance generatives
M = O+'/usr/share/sounds/givre/musiques'; os.makedirs(M, exist_ok=True)
GAM = dict(maj=(0, 2, 4, 7, 9), mi=(0, 3, 5, 7, 10), lyd=(0, 2, 4, 6, 7, 11))
for i, (nom, tr, g, acc, pas) in enumerate((('Premiere neige', 60, 'maj', ((0, 7, 16), (9, 16, 24), (5, 12, 21), (7, 14, 23)), 1.0), ('Lac gele', 57, 'mi', ((0, 7, 15), (8, 15, 24), (3, 10, 19), (10, 17, 26)), 1.35), ('Aurore', 62, 'lyd', ((0, 7, 16), (2, 9, 18), (7, 14, 23), (0, 11, 16)), .85), ('Refuge', 55, 'maj', ((0, 4, 7), (5, 9, 12), (-3, 4, 12), (7, 11, 14)), .75), ('Blizzard', 52, 'mi', ((0, 7, 12), (-2, 5, 14), (-4, 3, 12), (-5, 2, 11)), .55), ('Etoiles', 65, 'lyd', ((0, 7, 14), (4, 11, 18), (2, 9, 16), (7, 14, 21)), 1.6))):
    DU = 168; s = Son(DU); r = random.Random(i+1); d = 6.0; t = 0; k = 0; nn = 7
    while t < DU-9:
        for a in acc[k % 4]: s.n(hz(tr-12+a), t, d*.95, .24, r.uniform(-.4, .4), 'nappe')
        if nom == 'Blizzard': s.n(hz(tr-24+acc[k % 4][0]), t, 2.5, .3, 0, 'basse')
        t += d; k += 1
    t = 3
    while t < DU-8:
        nn = max(0, min(14, nn+r.choice((-2, -1, -1, 1, 1, 2)))); G = GAM[g]
        if r.random() < .82: s.n(hz(tr+12+G[nn % len(G)]+12*(nn//len(G))), t, r.uniform(1.6, 3), r.uniform(.10, .20), r.uniform(-.7, .7))
        t += pas*r.choice((.5, 1, 1, 1.5, 2))
    if nom in ('Blizzard', 'Refuge'): s.n(1, 0, DU*.99, .0, 0, 'vent') if False else None
    s.garder(f'/tmp/mu.wav', .34); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mu.wav', '-af', 'afade=in:d=2,afade=out:st=161:d=7', '-c:a', 'flac', '-metadata', f'title={nom}', '-metadata', 'artist=GivreOS', '-metadata', 'album=Paysages de givre', '-metadata', f'track={i+1}', f'{M}/{i+1:02d} - {nom}.flac'])
print('musiques', flush=True)
# --- boucles de sons naturels (raccord par fondu)
A = O+'/usr/share/sounds/givre/ambiance'; os.makedirs(A, exist_ok=True); L = F*24; X = F*3
def bande(rg, n, lo, hi, p=0):
    f = np.fft.rfftfreq(n, 1/F); s = np.fft.rfft(rg.normal(size=n)); g = 1/(1+(lo/np.maximum(f, 1))**4)/(1+(f/hi)**4)*np.maximum(f, 20)**-p; y = np.fft.irfft(s*g, n); return y/y.std()
def boucle(nom, f):
    ch = []
    for k in (1, 2):
        rg = np.random.default_rng(k*7+len(nom)); y = f(rg, L+X, np.arange(L+X)/F); z = y[:L].copy(); q = np.sqrt(np.linspace(0, 1, X)); z[:X] = y[:X]*q+y[L:]*q[::-1]; ch.append(z)
    x = np.stack(ch, 1); x = np.tanh(x/np.percentile(np.abs(x), 99.7)*.75)
    with wave.open('/tmp/a.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(F); w.writeframes((x*30000).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/a.wav', '-c:a', 'flac', f'{A}/{nom}.flac'])
lent = lambda rg, n, v: np.interp(np.arange(n), np.linspace(0, n, max(4, int(n/F*v))), rg.random(max(4, int(n/F*v))))
def gouttes(rg, n, dens, fa, fb, amp):
    y = np.zeros(n)
    for _ in range(int(dens*n/F)): i = rg.integers(0, n-2000); m = rg.integers(200, 1400); u = np.arange(m)/F; y[i:i+m] += np.sin(2*np.pi*rg.uniform(fa, fb)*u)*np.exp(-u*rg.uniform(150, 420))*rg.uniform(.1, 1)**2*amp
    return y
def feu(rg, n, t):
    y = bande(rg, n, 40, 420, .5)*(.5+.5*lent(rg, n, 3))
    for _ in range(int(9*n/F)): i = rg.integers(0, n-1200); m = rg.integers(60, 900); y[i:i+m] += rg.normal(size=m)*np.exp(-np.arange(m)/m*6)*rg.uniform(.3, 1)**3*13
    return y
boucle('pluie', lambda g, n, t: bande(g, n, 700, 9000)*.8+bande(g, n, 90, 500)*.35+gouttes(g, n, 70, 1200, 5200, 6)); boucle('vent', lambda g, n, t: bande(g, n, 90, 480, .4)*(.25+lent(g, n, .7))+bande(g, n, 500, 900)*.35*lent(g, n, .5)**2)
boucle('feu', feu); boucle('vagues', lambda g, n, t: bande(g, n, 120, 2600, .35)*(.12+(.5-.5*np.cos(2*np.pi*t/8))**2.2)); boucle('blizzard', lambda g, n, t: bande(g, n, 200, 1500, .3)*(.45+.75*lent(g, n, 1.4))+bande(g, n, 40, 160)*.5)
boucle('ruisseau', lambda g, n, t: bande(g, n, 350, 3200, .2)*.55*(.8+.3*lent(g, n, 5))+gouttes(g, n, 160, 380, 1500, 3)); boucle('bruit-brun', lambda g, n, t: bande(g, n, 25, 2200, 1)); boucle('grillons', lambda g, n, t: sum(np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*v*t+p) > .2)*(np.sin(2*np.pi*.31*t*k+p) > -.1)*a for f, v, p, k, a in ((4300, 27, 0, 1, .5), (4720, 31, 1, 1.4, .3), (3950, 24, 2, .8, .3)))+bande(g, n, 100, 600)*.12)
print('ambiance', flush=True)
# --- demarrage : images du cristal
P = O+'/usr/share/plymouth/themes/givre'
for i in range(48):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 260, 260); c = cairo.Context(s); p = min(1, i/40); flocon(c, 130, 130, 112, p, -.35*(1-p)**2, .055, (.70, .95, 1)); s.write_to_png(f'{P}/c{i}.png')
for i, R in enumerate((2, 3, 5)): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 12, 12); c = cairo.Context(s); c.set_source_rgba(.9, .97, 1, .75); c.arc(6, 6, R/1.6, 0, 7); c.fill(); s.write_to_png(f'{P}/n{i}.png')
# --- theme GRUB
G = O+'/usr/share/givre/grub-theme'; os.makedirs(G, exist_ok=True)
def boite9(nom, fond_, bord):
    q = 12; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 3*q, 3*q); c = cairo.Context(s)
    for x, y, a in ((9, 9, math.pi), (27, 9, 1.5*math.pi), (27, 27, 0), (9, 27, .5*math.pi)): c.arc(x, y, 8, a, a+math.pi/2)
    c.close_path(); c.set_source_rgba(*fond_); c.fill_preserve(); c.set_source_rgba(*bord); c.set_line_width(1.4); c.stroke()
    for n, i, j in (('nw', 0, 0), ('n', 1, 0), ('ne', 2, 0), ('w', 0, 1), ('c', 1, 1), ('e', 2, 1), ('sw', 0, 2), ('s', 1, 2), ('se', 2, 2)): z = cairo.ImageSurface(cairo.FORMAT_ARGB32, q, q); d = cairo.Context(z); d.set_source_surface(s, -i*q, -j*q); d.paint(); z.write_to_png(f'{G}/{nom}_{n}.png')
boite9('choix', (.14, .50, .72, .85), (.55, .92, 1, 1)); boite9('cadre', (.02, .06, .11, .72), (.35, .62, .78, .5)); subprocess.run(['cp', O+'/usr/share/givre/grub-fond.png', G+'/fond.png']); subprocess.run(['rsvg-convert', '-w', '110', O+'/usr/share/icons/hicolor/scalable/apps/givre.svg', '-o', G+'/logo.png'])
open(G+'/theme.txt', 'w').write('''desktop-image: "fond.png"
title-text: ""
terminal-left: "0"
terminal-top: "0"
terminal-width: "100%"
terminal-height: "100%"
terminal-border: "0"
+ image { left = 50%-55 top = 7% width = 110 height = 110 file = "logo.png" }
+ label { left = 0 top = 7%+124 width = 100% height = 24 align = "center" color = "#eaf6fb" text = "GivreOS" }
+ boot_menu { left = 14% top = 30% width = 72% height = 52% item_color = "#d6e8f2" selected_item_color = "#ffffff" item_height = 26 item_padding = 12 item_spacing = 18 selected_item_pixmap_style = "choix_*.png" menu_pixmap_style = "cadre_*.png" scrollbar = false }
+ progress_bar { id = "__timeout__" left = 30% top = 86% width = 40% height = 18 show_text = true font_size = 16 text = "Demarrage dans %d s" text_color = "#ffffff" fg_color = "#2380b8" bg_color = "#0d2133" border_color = "#3c7a9c" }
+ label { left = 0 top = 93% width = 100% height = 20 align = "center" color = "#9fc3d4" text = "Fleches pour choisir, Entree pour demarrer" }
''')
print('fini')
