"""Dessine le logo, les fonds et les images de demarrage de Givre Linux."""
import math, random, sys, subprocess, os
import cairo
import numpy as np
O = sys.argv[1]
random.seed(24); rng = np.random.default_rng(24)

# --- logo : celui du pack d'icones GivreOS
ic = f'{O}/usr/share/icons/hicolor/scalable/apps'
P = f'{O}/usr/share/plymouth/themes/givre'
subprocess.run(['rsvg-convert', '-w', '180', f'{ic}/givre-menu.svg', '-o', f'{P}/flocon.png'], check=True)

# --- fond d'ecran
def bruit(n, pas, r):
    k = r.uniform(-1, 1, n//pas+3)
    return np.interp(np.arange(n)/pas, np.arange(len(k)), k)
def montagnes(img, base, ht, nb, clair, ombre, brume, r):
    """Une chaine : versants eclaires a droite, ombres a gauche, brume en bas."""
    H, W = img.shape[:2]; X = np.arange(W)
    px = (np.arange(nb+2)-.5+r.uniform(-.28, .28, nb+2))*W/nb
    som = (base-ht*r.uniform(.45, 1, nb+2))*H
    pente = r.uniform(.62, .85, nb+2)[:, None]
    haut = som[:, None]+np.abs(X-px[:, None])*pente
    y = np.arange(H)
    for p in np.argsort(som):  # les plus hauts sont les plus lointains
        Y = haut[p]+(bruit(W, max(W//90, 2), r)*.009+bruit(W, max(W//330, 2), r)*.004)*H
        zig = bruit(H, H//28, r)*.5+bruit(H, H//80, r)*.22
        for x in range(W):
            y0 = int(Y[x])
            if y0 >= H: continue
            d = np.maximum(y[y0:]-som[p], 0)
            l = np.clip((x-px[p]-zig[y0:]*d)/2+.5, 0, 1)
            c = ombre+(clair-ombre)*l[:, None]
            f = np.clip((y[y0:]/H-base+ht*.45)/(ht*.75), 0, 1)[:, None]
            c = c+(brume-c)*f*.9
            k = 1-(Y[x]-y0)
            c[0] = c[0]*k+img[y0, x]*(1-k)
            img[y0:, x] = c
def fond(W, H, chemin):
    global random
    random.seed(24)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H*.8)
    for t, col in ((0, (.020, .043, .105)), (.5, (.043, .137, .247)), (1, (.27, .50, .64))): g.add_color_stop_rgb(t, *col)
    c.set_source(g); c.paint()
    for _ in range(420):
        y = random.random()**1.6*H*.62
        c.set_source_rgba(.9, .96, 1, random.uniform(.15, .85)*(1-y/(H*.7)))
        c.arc(random.random()*W, y, random.uniform(.4, 1.5)*H/1440, 0, 7); c.fill()
    # aurore, calculee au quart de la taille
    w, h = W//4, H//4
    x = np.arange(w, dtype=np.float32)/w; y = np.arange(h, dtype=np.float32)[:, None]/h
    A = np.zeros((h, w, 3), np.float32)
    for base, ht, col, f, ph in ((.50, .34, (.25, .95, .75), 1.0, .3), (.40, .30, (.25, .70, 1.0), 1.4, 2.1), (.33, .22, (.55, .45, 1.0), 1.9, 4.0)):
        bord = base + .07*np.sin(x*6.28*f+ph) + .03*np.sin(x*6.28*f*2.7+ph*2)
        rais = .55 + .25*np.sin(x*95*f+6*np.sin(x*9+ph)) + .20*np.sin(x*210*f+4*np.sin(x*17))
        env = np.clip(np.sin(x*3.14*1.05+ph*.25), 0, 1)**1.3
        d = (bord - y)/ht
        v = np.where(d > 0, np.exp(-d*3.2)*np.clip(d*14, 0, 1), 0)*rais*env*.52
        A += v[..., None]*np.array(col, np.float32)
    a = np.clip(A.max(2), 0, 1); k = np.zeros((h, w, 4), np.uint8)
    for i, j in ((0, 2), (1, 1), (2, 0)): k[..., i] = np.clip(np.minimum(A[..., j], a), 0, 1)*255
    k[..., 3] = a*255; k = np.ascontiguousarray(k)
    st = cairo.ImageSurface.create_for_data(k, cairo.FORMAT_ARGB32, w, h, w*4)
    c.save(); c.scale(W/w, H/h); c.set_operator(cairo.OPERATOR_SCREEN); c.set_source_surface(st); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
    c.set_operator(cairo.OPERATOR_OVER)
    s.flush(); m = np.ndarray((H, W, 4), np.uint8, s.get_data())
    img = m[..., 2::-1].astype(np.float32); r = np.random.default_rng(7)
    C = lambda *v: np.array(v, np.float32)
    montagnes(img, .80, .27, 5, C(150, 190, 212), C(82, 124, 154), C(62, 104, 134), r)
    montagnes(img, .92, .27, 4, C(108, 152, 180), C(44, 82, 113), C(28, 62, 90), r)
    montagnes(img, 1.06, .24, 5, C(46, 82, 110), C(14, 34, 54), C(7, 18, 32), r)
    m[..., :3] = img[..., ::-1].round(); s.mark_dirty()
    s.write_to_png(chemin)
fond(2560, 1440, f'{O}/usr/share/backgrounds/givre/givre.png')
fond(1024, 768, f'{O}/usr/share/givre/grub-fond.png')
for n, w, col in (('barre-fond', 320, (.12, .22, .33)), ('barre', 320, (.55, .85, 1))):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, 6); c = cairo.Context(s); c.set_source_rgb(*col)
    c.arc(3, 3, 3, 1.57, 4.71); c.arc(w-3, 3, 3, 4.71, 7.85); c.fill(); s.write_to_png(f'{P}/{n}.png')
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 8, 256); c = cairo.Context(s); g = cairo.LinearGradient(0, 0, 0, 256)
g.add_color_stop_rgb(0, .02, .05, .11); g.add_color_stop_rgb(1, .05, .15, .26); c.set_source(g); c.paint(); s.write_to_png(f'{P}/ciel.png')
