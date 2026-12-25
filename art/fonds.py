"""Fonds d'ecran supplementaires de GivreOS. Usage : fonds.py overlay"""
import math, random, sys, re
import cairo, numpy as np
from PIL import Image
src = open(__file__.replace('fonds.py', 'fond.py')).read()
exec(src[src.index('def bruit('):src.index('def fond(')])   # memes montagnes que le fond principal
C = lambda *v: np.array(v, np.float32)
W, H = 2560, 1440
def ciel(stops, etoiles=0, graine=1):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); g = cairo.LinearGradient(0, 0, 0, H*.85)
    for t, col in stops: g.add_color_stop_rgb(t, *[x/255 for x in col])
    c.set_source(g); c.paint(); r = random.Random(graine)
    for _ in range(etoiles):
        y = r.random()**1.5*H*.62; c.set_source_rgba(.93, .97, 1, r.uniform(.15, .9)*(1-y/(H*.7))); c.arc(r.random()*W, y, r.uniform(.4, 1.7), 0, 7); c.fill()
    return s, c
def astre(c, x, y, r, col, halo):
    k = [v/255 for v in col]; g = cairo.RadialGradient(x, y, r*.8, x, y, r*halo)
    for t, a in ((0, .55), (.15, .26), (.45, .08), (1, 0)): g.add_color_stop_rgba(t, *k, a)
    c.set_source(g); c.paint(); c.set_source_rgb(*k); c.arc(x, y, r, 0, 7); c.fill()
def aurores(c, bandes, force=.6):
    w, h = W//4, H//4; x = np.arange(w, dtype=np.float32)/w; y = np.arange(h, dtype=np.float32)[:, None]/h; A = np.zeros((h, w, 3), np.float32)
    for base, ht, col, f, ph in bandes:
        b = base+.07*np.sin(x*6.28*f+ph)+.03*np.sin(x*17*f+ph*2); ra = .55+.25*np.sin(x*95*f+6*np.sin(x*9+ph))+.2*np.sin(x*210*f+4*np.sin(x*17)); d = (b-y)/ht
        A += (np.where(d > 0, np.exp(-d*2.9)*np.clip(d*14, 0, 1), 0)*ra*np.clip(np.sin(x*3.0+.1+ph*.12), .15, 1)*force)[..., None]*C(*col)/255
    a = np.clip(A.max(2), 0, 1); k = np.zeros((h, w, 4), np.uint8)
    for i, j in ((0, 2), (1, 1), (2, 0)): k[..., i] = np.minimum(A[..., j], a)*255
    k[..., 3] = a*255; k = np.ascontiguousarray(k); st = cairo.ImageSurface.create_for_data(k, cairo.FORMAT_ARGB32, w, h, w*4)
    c.save(); c.scale(4, 4); c.set_operator(cairo.OPERATOR_SCREEN); c.set_source_surface(st); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
def monts(s, chaines, graine):
    s.flush(); img = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., 2::-1].astype(np.float32); r = np.random.default_rng(graine)
    for base, ht, nb, a, b, n in chaines: montagnes(img, base, ht, nb, C(*a), C(*b), C(*n), r)
    return img
def garder(img, nom): Image.fromarray(np.clip(img, 0, 255).round().astype(np.uint8)).save(f'{sys.argv[1]}/usr/share/backgrounds/givre/{nom}.jpg', quality=93, subsampling=0); print(nom)

s, c = ciel(((0, (58, 74, 130)), (.45, (190, 130, 160)), (.75, (255, 178, 140)), (1, (255, 222, 170)))); astre(c, W*.66, H*.55, 74, (255, 244, 214), 9)
garder(monts(s, ((.80, .27, 5, (255, 196, 176), (168, 118, 150), (226, 164, 158)), (.93, .27, 4, (222, 150, 152), (106, 78, 122), (150, 102, 132)), (1.06, .23, 5, (122, 82, 118), (44, 38, 74), (30, 26, 56))), 11), 'aube')
s, c = ciel(((0, (46, 120, 196)), (.6, (138, 200, 236)), (1, (226, 243, 250)))); astre(c, W*.2, H*.2, 58, (255, 255, 246), 10)
garder(monts(s, ((.80, .30, 5, (255, 255, 255), (150, 190, 220), (206, 230, 244)), (.93, .28, 4, (246, 252, 255), (96, 148, 190), (150, 194, 222)), (1.07, .24, 5, (150, 196, 222), (38, 84, 124), (24, 60, 96))), 5), 'plein-jour')
s, c = ciel(((0, (12, 8, 34)), (.5, (44, 26, 84)), (1, (128, 84, 150))), 520, 3); aurores(c, ((.52, .40, (255, 90, 200), 1.0, .6), (.42, .34, (150, 90, 255), 1.3, 2.4), (.34, .26, (80, 170, 255), 1.8, 4.2)), .7)
garder(monts(s, ((.80, .26, 5, (186, 150, 214), (96, 72, 146), (84, 58, 128)), (.93, .27, 4, (130, 98, 176), (52, 38, 98), (36, 26, 74)), (1.06, .24, 5, (62, 46, 104), (20, 15, 46), (11, 8, 30))), 21), 'aurore-violette')
s, c = ciel(((0, (3, 14, 20)), (.5, (6, 44, 50)), (1, (40, 116, 108))), 480, 4); aurores(c, ((.56, .46, (60, 255, 150), .9, 1.2), (.44, .36, (120, 255, 190), 1.4, 3.0), (.32, .24, (60, 200, 255), 1.8, 5.0)), .72)
garder(monts(s, ((.80, .27, 6, (130, 190, 182), (54, 110, 112), (40, 88, 90)), (.93, .26, 4, (80, 136, 134), (24, 66, 70), (14, 46, 50)), (1.06, .24, 5, (32, 70, 72), (8, 28, 32), (4, 16, 19))), 33), 'aurore-verte')
s, c = ciel(((0, (5, 10, 24)), (.6, (22, 40, 72)), (1, (74, 104, 142))), 620, 6); astre(c, W*.70, H*.27, 118, (226, 236, 246), 6)
r = random.Random(8)
for _ in range(16):
    a, d, q = r.random()*6.3, r.random()**.5*92, r.uniform(7, 26); c.set_source_rgba(.62, .70, .80, .20); c.arc(W*.70+math.cos(a)*d*.8, H*.27+math.sin(a)*d*.8, q, 0, 7); c.fill()
garder(monts(s, ((.80, .26, 5, (138, 164, 192), (52, 76, 108), (44, 66, 98)), (.93, .27, 4, (86, 112, 146), (28, 45, 72), (18, 32, 55)), (1.06, .24, 5, (38, 56, 82), (11, 20, 36), (6, 12, 24))), 44), 'pleine-lune')
s, c = ciel(((0, (28, 22, 58)), (.4, (112, 52, 92)), (.7, (226, 98, 84)), (1, (255, 184, 104))), 120, 9); astre(c, W*.36, H*.62, 96, (255, 220, 150), 7)
img = monts(s, ((.70, .20, 6, (214, 106, 106), (118, 54, 88), (190, 92, 96)),), 52); q = int(H*.70)      # lac : reflet ondule
yy = np.arange(q, H); t = (yy-q)/(H-q); sy = np.clip(q-(yy-q)*.92+np.sin(yy*.33/(1+t*3))*5*t, 0, q-1).astype(int); eau = img[sy]
for i, y in enumerate(yy): img[y] = np.roll(eau[i], int(np.sin(y*.21/(1+t[i]*2))*13*t[i]), 0)*(.80-.38*t[i])+C(22, 16, 48)*(.20+.38*t[i])
garder(img, 'lac-du-soir')
s, c = ciel(((0, (15, 44, 82)), (1, (7, 18, 36)))); r = random.Random(17)       # flocons geometriques
def flocon(x, y, t, a, rot):
    c.save(); c.translate(x, y); c.rotate(rot); c.set_source_rgba(.62, .91, 1, a); c.set_line_width(max(1.4, t*.055)); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(6):
        c.move_to(0, 0); c.line_to(0, -t)
        for d, l in ((.36, .2), (.6, .3), (.83, .17)):
            for k in (-1, 1): c.move_to(0, -t*d); c.line_to(k*t*l*.83, -t*d-t*l*.56)
        c.rotate(math.pi/3)
    c.stroke(); c.restore()
for t, a, n in ((26, .20, 120), (60, .16, 46), (130, .13, 16), (300, .10, 5)):
    for _ in range(n): flocon(r.random()*W, r.random()*H, t*r.uniform(.7, 1.3), a*r.uniform(.6, 1.3), r.random())
s.flush(); garder(np.ndarray((H, W, 4), np.uint8, s.get_data())[..., 2::-1].astype(np.float32), 'flocons')
