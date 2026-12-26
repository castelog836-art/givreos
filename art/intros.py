"""Intros animees de GivreOS (video + musique synthetisee). Usage : intros.py dossier-sortie [nom...]"""
import cairo, math, random, subprocess, sys, wave, os
import numpy as np
W, H, FPS, F = 1920, 1080, 30, 44100
ICE = (.55, .91, .98)
lis = lambda x: max(0, min(1, x))**2*(3-2*max(0, min(1, x)))
def sortie(x): return 1-(1-max(0, min(1, x)))**3
def neuf():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); return s, cairo.Context(s)
def ciel(c, a, b, m=None):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *a)
    if m: g.add_color_stop_rgb(.55, *m)
    g.add_color_stop_rgb(1, *b); c.set_source(g); c.paint()
def halo(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for t, k in ((0, 1), (.3, .42), (.65, .1), (1, 0)): g.add_color_stop_rgba(t, *col, a*k)
    c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()
def flocon(c, x, y, r, p, rot=0, ep=.055, col=ICE, a=1):
    """Cristal a six branches ; p de 0 a 1 = croissance."""
    c.save(); c.translate(x, y); c.rotate(rot); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(r*ep); c.set_source_rgba(*col, a)
    for _ in range(6):
        l = r*sortie(p*1.5); c.move_to(0, 0); c.line_to(0, -l)
        for d, k in ((.34, .20), (.58, .32), (.82, .18)):
            q = sortie((p-.25-d*.45)*3.2)
            if q > 0:
                for s in (-1, 1): c.move_to(0, -r*d); c.line_to(s*r*k*.86*q, -r*d-r*k*.52*q)
        c.rotate(math.pi/3)
    c.stroke(); c.restore()
def titre(c, t, y, taille, a, esp=0, col=(1, 1, 1), gras=True, dx=0):
    c.select_font_face('Inter', 0, 1 if gras else 0); c.set_font_size(taille)
    ls = [c.text_extents(x).x_advance+esp for x in t]; x = (W-sum(ls)+esp)/2+dx
    for i, k in enumerate(t):
        q = lis(a*(1+len(t)*.09)-i*.09); c.set_source_rgba(*col, q); c.move_to(x, y+(1-q)*taille*.22); c.show_text(k); x += ls[i]
def fin(c, t, T, d=.8, e=.7):
    k = max(1-lis(t/e), lis((t-T+d)/d))
    if k > 0: c.set_source_rgba(.012, .03, .06, k); c.paint()
# --- 1. Cristal : un flocon grandit dans la nuit puis eclate en neige
def cristal(T=9):
    r = random.Random(4); nei = [(r.random()*W, r.random()*H, r.uniform(.25, 1), r.random()*6) for _ in range(330)]; ecl = [(r.random()*6.283, r.uniform(250, 1700), r.uniform(1.5, 6)) for _ in range(420)]; fd = None
    for n in range(int(T*FPS)):
        t = n/FPS; s, c = neuf()
        if fd is None:
            f0, g = neuf(); ciel(g, (.012, .03, .07), (.05, .17, .29)); fd = f0
        c.set_source_surface(fd); c.paint(); p = lis((t-.4)/2.6); b = max(0, t-3.3); cy = H*.43; z = 1+.05*math.sin(t*1.4)
        halo(c, W/2, cy, 760, (.25, .62, .95), .34*p*(1+1.5*math.exp(-b*5) if b else 1))
        for x, y, q, ph in nei: a = lis((t-1)/3); yy = (y+t*q*85) % H; c.set_source_rgba(.9, .97, 1, a*q*.62); c.arc((x+math.sin(t*.9+ph)*26*q) % W, yy, 1+q*2.6, 0, 7); c.fill()
        flocon(c, W/2, cy-lis((t-3.5)/1.2)*70, 250*z*(1-.36*lis((t-3.5)/1.2)), p, t*.13, .05, (.75, .96, 1))
        if 0 < b < 3:
            for a, v, k in ecl: d = v*(1-math.exp(-b*1.7)); q = max(0, 1-b/2.6); c.set_source_rgba(.8, .97, 1, q); c.arc(W/2+math.cos(a)*d, cy+math.sin(a)*d+b*b*42, k*q+.4, 0, 7); c.fill()
            if b < .5: c.set_source_rgba(.85, .97, 1, .75*(1-b/.5)); c.paint()
        titre(c, 'GivreOS', H*.79, 150, (t-3.8)/1.3, 4); titre(c, 'ton ordinateur, tout en glace', H*.87, 38, (t-5)/1.1, 1, ICE, False); fin(c, t, T); yield s
# --- 2. Aurore : survol des montagnes sous une aurore boreale
def aurore(T=10):
    rg = np.random.default_rng(3); r = random.Random(2); et = [(r.random()*W, r.random()**1.4*H*.6, r.uniform(.5, 1.8), r.random()*6) for _ in range(380)]; ch = []
    for k, (h, col) in enumerate(((.60, (.16, .33, .46)), (.71, (.09, .21, .33)), (.84, (.045, .11, .19)), (.96, (.018, .045, .085)))):
        x = np.arange(0, W*2, 6); y = sum(np.interp(x/pas, np.arange(200), rg.uniform(-1, 1, 200))*am for pas, am in ((260-k*30, 95), (90, 38), (30, 13), (11, 4))); ch.append((h, col, x, y))
    w, hh = W//6, H//6; X = np.arange(w)/w; Y = (np.arange(hh)/hh)[:, None]
    for n in range(int(T*FPS)):
        t = n/FPS; s, c = neuf(); ciel(c, (.01, .02, .055), (.16, .38, .48), (.03, .10, .19))
        for x, y, q, ph in et: c.set_source_rgba(1, 1, 1, .35+.4*math.sin(t*2+ph)**2); c.arc(x, y, q, 0, 7); c.fill()
        A = np.zeros((hh, w, 3)); fo = lis((t-.3)/2.5)
        for b, ht, col, f, ph, v in ((.52, .40, (.2, 1, .68), 1, .3, .5), (.42, .34, (.25, .72, 1), 1.5, 2, -.4), (.33, .26, (.72, .42, 1), 2.1, 4, .7)):
            e = b+.08*np.sin(X*6*f+ph+t*v)+.03*np.sin(X*17*f+t*v*1.7); ra = .55+.27*np.sin(X*70*f+5*np.sin(X*8+t*.6)+t*1.1)+.18*np.sin(X*150-t*1.6); d = (e-Y)/ht
            A += (np.where(d > 0, np.exp(-d*2.8)*np.clip(d*13, 0, 1), 0)*ra*fo*.72)[..., None]*np.array(col)
        a = np.clip(A.max(2), 0, 1); k = np.zeros((hh, w, 4), np.uint8); k[..., :3] = np.minimum(A[..., ::-1], a[..., None])*255; k[..., 3] = a*255; k = np.ascontiguousarray(k)
        c.save(); c.scale(6, 6); c.set_operator(cairo.OPERATOR_SCREEN); c.set_source_surface(cairo.ImageSurface.create_for_data(k, cairo.FORMAT_ARGB32, w, hh, w*4)); c.paint(); c.restore()
        for i, (h, col, x, y) in enumerate(ch):
            o = t*(14+i*30); c.move_to(0, H)
            for xx, yy in zip(x-o, y):
                if -20 < xx < W+20: c.line_to(xx, h*H+yy+(1-sortie(t/3))*(120+i*70))
            c.line_to(W+20, H); c.set_source_rgb(*col); c.fill()
        titre(c, 'GivreOS', H*.44, 176, (t-3)/1.8, 26); titre(c, 'la nuit la plus claire', H*.52, 40, (t-4.6)/1.2, 3, (.62, 1, .86), False); fin(c, t, T, 1, 1); yield s
# --- 3. Retro : console 8 bits, le flocon se construit en pixels
def retro(T=8):
    G = ['......#......', '..#...#...#..', '.###..#..###.', '..##.###.##..', '....#.#.#....', '..#..###..#..', '#############', '..#..###..#..', '....#.#.#....', '..##.###.##..', '.###..#..###.', '..#...#...#..', '......#......']
    pts = [(x, y) for y, l in enumerate(G) for x, k in enumerate(l) if k == '#']; r = random.Random(5); r.shuffle(pts); q = 36; ng = [(r.randrange(W//12), r.randrange(H//12), r.randint(1, 3)) for _ in range(150)]
    L = {'G': '0111010000101111000101110', 'I': '1111100100001000010011111', 'V': '1000110001100010101000100', 'R': '1111010001111101001010001', 'E': '1111110000111101000011111', 'O': '0111010001100011000101110', 'S': '0111110000011100000111110'}
    for n in range(int(T*FPS)):
        t = n/FPS; s, c = neuf(); c.set_antialias(cairo.ANTIALIAS_NONE); c.set_source_rgb(.04, .06, .18); c.paint(); u = int(t*12)
        for x, y, v in ng: c.set_source_rgb(*((.35, .5, .8) if v < 3 else (.9, .95, 1))); c.rectangle((x+u*v//6) % (W//12)*12, (y+u*v//2) % (H//12)*12, 12 if v == 3 else 6, 12 if v == 3 else 6); c.fill()
        for i, (x, y) in enumerate(pts):
            d = t-.3-i*.028
            if d > 0:
                e = min(1, d*4); yy = -200+(H*.40+(y-6.5)*q+200)*e; c.set_source_rgb(*((1, 1, 1) if d < .32 else ((.45, .9, 1) if (x+y+u//3) % 5 else (.75, .98, 1)))); c.rectangle(int(W/2+(x-6.5)*q), int(yy), q-3, q-3); c.fill()
        z = 18; m = 'GIVREOS'; x0 = W/2-len(m)*6*z/2+z/2
        for i, k in enumerate(m):
            d = t-3.2-i*.16
            if d > 0:
                for j, b in enumerate(L[k]):
                    if b == '1':
                        yy = H*.75+(j//5)*z-abs(math.sin(min(d, .5)*2*math.pi))*50*(d < .5)
                        for o, col in ((6, (.1, .25, .6)), (0, (1, 1, 1) if d < .15 else ((1, .83, .35), (1, .6, .45), (.5, .95, 1), (.65, .6, 1))[(i+(u//4 if t > 5 else 0)) % 4])): c.set_source_rgb(*col); c.rectangle(int(x0+(i*6+j % 5)*z+o), int(yy+o), z, z); c.fill()
        c.set_source_rgba(0, 0, 0, .20)
        for y in range(0, H, 6): c.rectangle(0, y, W, 2)
        c.fill(); c.set_antialias(cairo.ANTIALIAS_DEFAULT); fin(c, t, T, .5, .2); yield s
# --- 4. Vitesse : traversee d'un tunnel de flocons
def vitesse(T=8):
    r = random.Random(8); fl = [(r.uniform(-1, 1)*1.9, r.uniform(-1, 1)*1.2, r.random(), r.uniform(.5, 1.6), r.random()*6, r.choice((ICE, (1, 1, 1), (.62, .72, 1), (.5, 1, .85)))) for _ in range(520)]
    for n in range(int(T*FPS)):
        t = n/FPS; s, c = neuf(); ciel(c, (.02, .03, .10), (.02, .05, .13), (.05, .10, .25)); v = 1+4.2*lis(t/2.6)-4.6*lis((t-3.5)/.8); pos = (t if t < 0 else .35*t+1.75*max(0, min(t, 3.9)-.6)**1.35*.55); br = lis((t-3.6)/.5); halo(c, W/2, H/2, 900, (.3, .55, 1), .30+.45*br*math.exp(-max(0, t-3.9)*1.6))
        for x, y, z0, k, ph, col in sorted(fl, key=lambda f: -((f[2]-pos*.45) % 1)):
            z = (z0-pos*.45) % 1; d = .06+z*2.2; X, Y = W/2+x*W*.16/d, H/2+y*H*.26/d
            if -200 < X < W+200 and -200 < Y < H+200 and (abs(x) > .1 or abs(y) > .1):
                a = lis((1-z)*3)*(1-.75*br); R = 10*k/d
                if v > 2.2 and not br: d2 = d+.05*v/4; c.set_source_rgba(*col, a*.45); c.set_line_width(max(1, R*.12)); c.move_to(X, Y); c.line_to(W/2+x*W*.16/d2, H/2+y*H*.26/d2); c.stroke()
                flocon(c, X, Y, min(R, 190), 1, ph+t*.8, .08, col, a)
        f = t-3.9
        if 0 < f < .7: c.set_source_rgba(1, 1, 1, (1-f/.7)**2); c.paint()
        if f > 0:
            z = 1+.7*math.exp(-f*5); c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-W/2, -H/2); flocon(c, W/2, H*.38, 170, 1, .2*math.exp(-f*2)*8, .055, (.8, .97, 1)); titre(c, 'GIVREOS', H*.72, 190, 2 if f > .02 else 0, 22); c.restore()
        fin(c, t, T, .7, .3); yield s
# --- 5. Chalet : une fenetre s'allume, la fumee monte, neige douce
def chalet(T=10):
    r = random.Random(12); nei = [(r.random()*W, r.random()*H, r.uniform(.3, 1), r.random()*6) for _ in range(420)]; sa = [(r.uniform(-60, W+60), r.uniform(.7, 1.6)) for _ in range(34)]
    for n in range(int(T*FPS)):
        t = n/FPS; s, c = neuf(); ciel(c, (.03, .045, .13), (.24, .26, .46), (.09, .12, .27)); halo(c, W*.90, H*.15, 330, (.95, .95, 1), .5); c.set_source_rgb(.96, .96, .92); c.arc(W*.90, H*.15, 62, 0, 7); c.fill()
        for base, am, col in ((.66, 90, (.20, .23, .40)), (.76, 60, (.42, .48, .66))): c.move_to(0, H); [c.line_to(x, base*H+am*math.sin(x*.0031+base*9)+am*.4*math.sin(x*.0083)) for x in range(0, W+20, 20)]; c.line_to(W, H); c.set_source_rgb(*col); c.fill()
        for x, k in sorted(sa, key=lambda q: q[1]):
            if abs(x-W*.36) < 270: continue
            y = H*.80+k*55
            for j in range(4): l = (62-j*13)*k; yy = y-j*40*k; c.set_source_rgb(.05+.02*j, .15+.02*j, .22+.03*j); c.move_to(x-l, yy); c.line_to(x+l, yy); c.line_to(x, yy-72*k); c.fill(); c.set_source_rgba(.9, .95, 1, .85); c.move_to(x, yy-72*k); c.line_to(x-l*.5, yy-34*k); c.line_to(x+l*.15, yy-42*k); c.fill()
        x, y, on = W*.36, H*.84, lis((t-1.8)/.4)*(1-.12*math.sin(t*13)*math.sin(t*7)); c.set_source_rgb(.88, .93, 1); c.move_to(0, H); [c.line_to(q, H*.86+26*math.sin(q*.004+1)) for q in range(0, W+20, 20)]; c.line_to(W, H); c.fill()
        halo(c, x, y-70, 560, (1, .68, .28), .5*on); c.set_source_rgb(.27, .16, .13); c.rectangle(x-150, y-150, 300, 165); c.fill(); c.set_source_rgba(0, 0, 0, .18)
        for j in range(6): c.rectangle(x-150, y-150+j*28, 300, 3)
        c.fill(); c.set_source_rgb(.33, .22, .20); c.rectangle(x+70, y-285, 40, 90); c.fill(); c.set_source_rgb(.93, .96, 1); c.move_to(x-205, y-140); c.line_to(x, y-272); c.line_to(x+205, y-140); c.line_to(x+180, y-122); c.line_to(x, y-236); c.line_to(x-180, y-122); c.fill(); c.rectangle(x+64, y-292, 52, 12); c.fill()
        for wx in (-100, 40): c.set_source_rgb(.12+.88*on, .14+.62*on, .22+.18*on); c.rectangle(x+wx, y-105, 62, 62); c.fill(); c.set_source_rgb(.2, .12, .1); c.rectangle(x+wx+28, y-105, 6, 62); c.rectangle(x+wx, y-77, 62, 6); c.fill()
        for j in range(16): a = (t*.32+j/16) % 1; c.set_source_rgba(.85, .88, 1, .30*(1-a)*lis((t-2)/1.5)); c.arc(x+90+a*130+20*math.sin(a*7+t), y-300-a*300, 12+a*50, 0, 7); c.fill()
        for a, b, q, ph in nei: c.set_source_rgba(1, 1, 1, .25+q*.6); c.arc((a+math.sin(t*.8+ph)*34) % W, (b+t*q*105) % H, 1+q*3.4, 0, 7); c.fill()
        titre(c, 'GivreOS', H*.40, 150, (t-3.4)/1.5, 4, (1, 1, 1), True, W*.16); titre(c, 'bien au chaud', H*.48, 42, (t-4.8)/1.1, 1, (1, .80, .48), False, W*.16); fin(c, t, T, 1, .9); yield s
# --- 6. Espace : une planete de glace et ses anneaux passent devant les etoiles
def espace(T=10):
    r = random.Random(21); et = [(r.random()*W*1.3, r.random()*H, r.uniform(.3, 1), r.random()*6) for _ in range(620)]; an = [(r.random()*6.283, r.uniform(1.42, 2.25), r.uniform(1, 3.4), r.uniform(.35, 1)) for _ in range(1500)]
    ba = [(r.uniform(-1, 1), r.uniform(.03, .10), r.uniform(-.10, .16)) for _ in range(26)]
    for n in range(int(T*FPS)):
        t = n/FPS; s, c = neuf(); ciel(c, (.008, .012, .04), (.03, .04, .12), (.02, .025, .08)); halo(c, W*.18, H*.3, 900, (.35, .22, .8), .16); halo(c, W*.85, H*.8, 800, (.1, .55, .7), .14)
        for x, y, q, ph in et: c.set_source_rgba(.85, .93, 1, q*(.5+.5*math.sin(t*2+ph)**2)); c.arc((x-t*q*26) % (W*1.3)-60, y, .5+q*1.7, 0, 7); c.fill()
        k = sortie(t/3.4); R = 250+30*lis((t-1)/7); X = W/2+(1-k)*900; Y = H*.40+(1-k)*330; inc = -.32
        def anneau(devant):
            c.save(); c.translate(X, Y); c.rotate(inc)
            for a, d, q, l in an:
                w = a+t*.55/d**1.5; dy = math.sin(w)
                if (dy > 0) == devant: c.set_source_rgba(.62*l+.2, .85*l+.1, 1, .75*l); c.arc(math.cos(w)*d*R, dy*d*R*.24, q, 0, 7); c.fill()
            c.restore()
        anneau(False); halo(c, X, Y, R*1.75, (.3, .75, 1), .42)
        c.save(); c.arc(X, Y, R, 0, 7); c.clip(); g = cairo.LinearGradient(X-R, Y-R, X+R, Y+R); [g.add_color_stop_rgb(q, *col) for q, col in ((0, (.88, .98, 1)), (.45, (.38, .74, .92)), (1, (.03, .09, .22)))]; c.set_source(g); c.paint(); c.translate(X, Y); c.rotate(inc)
        for y, h, l in ba: c.set_source_rgba(*((1, 1, 1) if l > 0 else (0, .1, .3)), abs(l)*1.3); c.save(); c.translate(0, y*R); c.scale(R*1.1, h*R); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
        c.restore(); g = cairo.RadialGradient(X-R*.45, Y-R*.45, R*.5, X-R*.2, Y-R*.2, R*1.35); g.add_color_stop_rgba(0, 0, 0, .05, 0); g.add_color_stop_rgba(1, 0, 0, .05, .82); c.set_source(g); c.arc(X, Y, R+.5, 0, 7); c.fill(); anneau(True)
        q = t-3.1
        if 0 < q < 1.2: x = W*(1.05-q); y = H*(.06+q*.22); g = cairo.LinearGradient(x, y, x+330, y-100); g.add_color_stop_rgba(0, 1, 1, 1, .95); g.add_color_stop_rgba(1, .5, .8, 1, 0); c.set_source(g); c.set_line_width(4); c.move_to(x, y); c.line_to(x+330, y-72); c.stroke()
        titre(c, 'GivreOS', H*.84, 150, (t-4)/1.6, 26); titre(c, 'une galaxie dans ton ordinateur', H*.91, 38, (t-5.4)/1.2, 2, (.72, .82, 1), False); fin(c, t, T, 1, 1); yield s
# --- 7. Ocean : on remonte des profondeurs sous la banquise jusqu'a la lumiere
def ocean(T=10):
    r = random.Random(33); bu = [(r.random()*W, r.random()*H*1.2, r.uniform(1.5, 9), r.random()*6, r.uniform(.5, 1.4)) for _ in range(190)]; po = [(r.uniform(-900, 0), r.uniform(-150, 150), r.uniform(.6, 1.2), r.random()*6) for _ in range(46)]; ice = [(x, r.uniform(20, 150)) for x in range(-40, W+120, 74)]; me = [(W*.17, H*.74, 1), (W*.84, H*.62, .72), (W*.70, H*.95, .5)]
    for n in range(int(T*FPS)):
        t = n/FPS; s, c = neuf(); m = lis(t/5); ciel(c, (.02+.22*m, .10+.50*m, .20+.52*m), (.005, .03, .08+.06*m), (.01+.03*m, .07+.17*m, .15+.22*m))
        for i in range(9):
            x = W*(i+.5)/9+90*math.sin(t*.35+i*2); l = 60+40*math.sin(i*3+t*.5); g = cairo.LinearGradient(0, 0, 0, H*.95); g.add_color_stop_rgba(0, .7, 1, 1, .20*m); g.add_color_stop_rgba(1, .7, 1, 1, 0); c.set_source(g); c.move_to(x-l*.4, 0); c.line_to(x+l*.4, 0); c.line_to(x+l*2-220, H); c.line_to(x-l*2-220, H); c.fill()
        h = -190+190*m; c.move_to(-50, -10); c.line_to(-50, h+60)
        for x, d in ice: c.line_to(x, h+d+40); c.line_to(x+37, h+d*.35+30)
        c.line_to(W+150, -10); g = cairo.LinearGradient(0, 0, 0, 200); g.add_color_stop_rgb(0, .93, .99, 1); g.add_color_stop_rgb(1, .45, .82, .93); c.set_source(g); c.fill()
        for x, y, k, ph in po:
            X = x+(t-1.2)*330; Y = H*.34+y+26*math.sin(t*2+ph); q = 17*k; b = math.sin(t*11+ph)*.4
            if -60 < X < W+60: c.set_source_rgba(.80, .96, 1, .85); c.save(); c.translate(X, Y); c.scale(q, q*.42); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill(); c.move_to(X-q*.8, Y); c.line_to(X-q*1.7, Y-q*.5+b*q); c.line_to(X-q*1.7, Y+q*.5+b*q); c.fill()
        for x, y, k in me:
            Y = y-t*32*k+22*math.sin(t*1.3+x); p = .5+.5*math.sin(t*2.4+x); w = 105*k*(1-.16*p); hh = 92*k*(1+.14*p); halo(c, x, Y, 260*k, (.55, .55, 1), .34); c.set_line_width(4*k); c.set_line_cap(cairo.LINE_CAP_ROUND)
            for j in range(7):
                c.move_to(x+(j-3)*w*.27, Y); c.set_source_rgba(.75, .78, 1, .5); [c.line_to(x+(j-3)*w*.27+math.sin(t*2.6+j+z*.55)*z*3.2*k, Y+z*22*k) for z in range(1, 12)]; c.stroke()
            g = cairo.LinearGradient(0, Y-hh, 0, Y); g.add_color_stop_rgba(0, .92, .93, 1, .9); g.add_color_stop_rgba(1, .52, .55, 1, .45); c.set_source(g); c.save(); c.translate(x, Y); c.scale(w, hh); c.arc(0, 0, 1, math.pi, 0); c.restore(); c.close_path(); c.fill()
        for x, y, q, ph, v in bu: yy = (y-t*v*120) % (H*1.2)-60; xx = x+math.sin(t*2+ph)*14; c.set_source_rgba(.85, .98, 1, .28); c.arc(xx, yy, q, 0, 7); c.fill(); c.set_source_rgba(1, 1, 1, .7); c.arc(xx-q*.3, yy-q*.3, q*.24, 0, 7); c.fill()
        titre(c, 'GivreOS', H*.60, 170, (t-3.6)/1.6, 10); titre(c, 'sous la glace, tout un monde', H*.68, 40, (t-5)/1.2, 2, (.72, 1, .95), False); fin(c, t, T, 1, 1); yield s
# --- musique
class Son:
    def __init__(s, T): s.x = np.zeros((int(T*F)+F*3, 2)); s.T = T
    def n(s, f, t, d, v=.3, pan=0, k='cristal'):
        m = int(F*min(d*1.6+.2, 9)); u = np.arange(m)/F
        if k == 'cristal': y = sum(a*np.sin(2*np.pi*f*h*u)*np.exp(-u*q) for h, a, q in ((1, 1, 0), (2.76, .3, 5), (5.4, .13, 12)))*np.exp(-u*4/d)*np.clip(u*250, 0, 1)
        elif k == 'nappe': y = sum(np.sin(2*np.pi*f*(1+e)*u+e*900)+.35*np.sin(4*np.pi*f*(1+e)*u) for e in (-.004, 0, .0037))/4*np.clip(u/(d*.4), 0, 1)*np.clip((d*1.5-u)/(d*.6), 0, 1)
        elif k == 'carre': y = np.sign(np.sin(2*np.pi*f*u))*.35*(u < d)*np.exp(-u*3/d*.6)
        elif k == 'basse': y = np.tanh(2.2*np.sin(2*np.pi*f*u))*np.exp(-u*2.2/d)*np.clip(u*90, 0, 1)
        elif k == 'boum': y = np.sin(2*np.pi*(f*u+f*1.6*(1-np.exp(-u*16))/16*3))*np.exp(-u*3.4/d)*np.clip(u*500, 0, 1)
        elif k == 'souffle': y = np.convolve(np.random.default_rng(int(f)).normal(size=m), np.ones(24)/24, 'same')*2.2*np.clip(u/(d*.85), 0, 1)**2*np.clip((d-u)*14, 0, 1)
        elif k == 'vent': z = np.random.default_rng(5).normal(size=m); y = np.convolve(z, np.hanning(190)/60, 'same')*(.6+.4*np.sin(u*1.3))*np.clip(u, 0, 1)*np.clip((d-u), 0, 1)
        i = int(t*F); m = min(m, len(s.x)-i); s.x[i:i+m, 0] += y[:m]*v*(1-pan); s.x[i:i+m, 1] += y[:m]*v*(1+pan)
    def garder(s, p, rev=.3):
        x = s.x
        for r, g in ((.089, 1), (.137, .8), (.211, .6), (.331, .4)): k = int(r*F); y = np.zeros_like(x); y[k:] = x[:-k, ::-1]*g*rev; x = x+y
        x = x[:int(s.T*F)]; x = np.tanh(x/np.abs(x).max()*1.15)*.72; x[-int(F*.8):] *= np.linspace(1, 0, int(F*.8))[:, None]
        with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(F); w.writeframes((x*32767).astype('<i2').tobytes())
hz = lambda m: 440*2**((m-69)/12)
def musique(nom, T, p):
    s = Son(T)
    if nom == 'cristal':
        for m in (48, 55, 64): s.n(hz(m), .2, 3.4, .22, 0, 'nappe')
        for i, m in enumerate((72, 76, 79, 83, 84, 88, 91)): s.n(hz(m), .5+i*.36, 1.6, .22, (-1)**i*.5)
        s.n(3, 1.7, 1.6, .22, 0, 'souffle'); s.n(41, 3.3, 2.2, .9, 0, 'boum')
        for m in (45, 52, 60, 64, 71): s.n(hz(m), 3.3, 4.2, .20, 0, 'nappe')
        for i, m in enumerate((96, 91, 88, 84, 83, 79, 84, 91)): s.n(hz(m), 3.35+i*.27, 2.2, .24, (-1)**i*.6)
    elif nom == 'aurore':
        for t, a in ((0, (45, 52, 60)), (2.4, (41, 57, 64)), (4.8, (48, 55, 67)), (7.2, (43, 59, 62, 71))): [s.n(hz(m), t, 3.2, .27, 0, 'nappe') for m in a]
        s.n(1, 0, T, .30, 0, 'vent'); [s.n(hz(m), 2.8+i*.6, 2.4, .20, (-1)**i*.7) for i, m in enumerate((76, 81, 84, 83, 79, 84, 88, 91, 95))]
    elif nom == 'retro':
        for i, m in enumerate((60, 64, 67, 72, 67, 72, 76, 79)*2): s.n(hz(m), .3+i*.17, .15, .24, .2, 'carre')
        for i, m in enumerate((72, 74, 76, 79, 76, 79, 84)): s.n(hz(m), 3.2+i*.16, .15, .32, -.1, 'carre')
        for i, m in enumerate((36, 43, 41, 43, 36, 43, 48, 36)): s.n(hz(m), .3+i*.68, .5, .42, 0, 'basse')
        [s.n(hz(m), 5.1, 1.7, .20, 0, 'carre') for m in (72, 76, 79, 84)]
    elif nom == 'vitesse':
        for i in range(24): s.n(hz((33, 33, 45, 33, 36, 48)[i % 6]), i*.16, .22, .42, 0, 'basse')
        for i in range(12): s.n(48, i*.32, .25, .6, 0, 'boum'); s.n(hz(69+[0, 3, 7, 10, 12, 15][i % 6]), .16+i*.32, .3, .16, (-1)**i*.6)
        s.n(7, 1.6, 2.3, .42, 0, 'souffle'); s.n(36, 3.9, 2.8, 1.3, 0, 'boum'); [s.n(hz(m), 3.9, 3.4, .28, 0, 'nappe') for m in (45, 52, 57, 64, 69)]; [s.n(hz(m), 3.95+i*.12, 2.2, .24, 0) for i, m in enumerate((81, 88, 93))]
    elif nom == 'espace':
        for t, a in ((0, (33, 45, 52, 59)), (3, (41, 48, 57, 64)), (6, (36, 48, 55, 64, 71))): [s.n(hz(m), t, 3.8, .24, 0, 'nappe') for m in a]
        s.n(9, 2.2, 1.0, .2, .4, 'souffle'); s.n(36, 3.9, 2.8, .9, 0, 'boum'); [s.n(hz(m), .8+i*.42, 2.6, .20, (-1)**i*.8) for i, m in enumerate((69, 76, 83, 81, 88, 83, 76, 84, 91, 88, 95, 91, 84, 88, 96))]
    elif nom == 'ocean':
        s.n(1, 0, T, .22, 0, 'vent')
        for t, a in ((0, (38, 50, 57)), (2.5, (43, 50, 59)), (5, (45, 52, 61)), (7, (38, 54, 57, 62))): [s.n(hz(m), t, 3.3, .26, 0, 'nappe') for m in a]
        [s.n(hz(m), 1+i*.5, 2.8, .22, (-1)**i*.6) for i, m in enumerate((74, 78, 81, 79, 83, 86, 85, 81, 88, 90, 86, 93, 90))]; [s.n(hz(97+i*2 % 9), .5+i*.83, .25, .09, (-1)**i*.9) for i in range(10)]
    else:
        s.n(1, 0, T, .24, 0, 'vent'); mel = ((0, 67), (.55, 72), (1.1, 76), (2.0, 74), (2.55, 72), (3.3, 69), (4.1, 72), (4.65, 76), (5.2, 79), (6.1, 77), (6.65, 76), (7.3, 72))
        [s.n(hz(m+12), .7+t, 1.7, .25, .2) for t, m in mel]; [[s.n(hz(m), .7+t, 2.3, .20, 0, 'nappe') for m in a] for t, a in ((0, (48, 55, 64)), (2, (45, 52, 60)), (4, (41, 57, 65)), (6, (43, 55, 59)), (7.4, (48, 55, 64)))]
    s.garder(p)
TOUT = dict(cristal=cristal, aurore=aurore, retro=retro, vitesse=vitesse, chalet=chalet, espace=espace, ocean=ocean)
if __name__ == '__main__':
    D = sys.argv[1]; os.makedirs(D, exist_ok=True)
    for nom in sys.argv[2:] or TOUT:
        T = TOUT[nom].__defaults__[0]; musique(nom, T, f'/tmp/{nom}.wav')
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'/tmp/{nom}.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-tune', 'animation', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', f'{D}/{nom}.mp4'], stdin=subprocess.PIPE)
        for i, s in enumerate(TOUT[nom]()): s.flush(); p.stdin.write(s.get_data())
        p.stdin.close(); p.wait(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(T*.72), '-i', f'{D}/{nom}.mp4', '-frames:v', '1', '-vf', 'scale=480:270', '-q:v', '3', f'{D}/{nom}.jpg']); print(nom, os.path.getsize(f'{D}/{nom}.mp4')//1024, 'Kio', flush=True)
