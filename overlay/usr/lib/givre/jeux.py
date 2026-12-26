#!/usr/bin/python3
"""Jeux de glace : jeux.py [hockey|casse|memoire|serpent|quatre|labyrinthe|avalanche]"""
import json, math, os, random, sys; sys.path.insert(0, '/usr/lib/givre')
import gi; gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib
import reglages as R
REC = os.path.expanduser('~/.config/givre/jeux.json')
def records(**k):
    try: d = json.load(open(REC))
    except Exception: d = {}
    if k: d.update(k); os.makedirs(os.path.dirname(REC), exist_ok=True); json.dump(d, open(REC, 'w'))
    return d
def ecrit(c, t, x, y, z, col=(.92, .97, 1), centre=True, gras=1): c.select_font_face('Inter', 0, gras); c.set_font_size(z); c.set_source_rgb(*col); e = c.text_extents(t); c.move_to(x-e.width/2-e.x_bearing if centre else x, y); c.show_text(t); c.new_path()
def rond(c, x, y, w, h, r):
    for a, b, k in ((x+w-r, y+r, -1), (x+w-r, y+h-r, 0), (x+r, y+h-r, 1), (x+r, y+r, 2)): c.arc(a, b, r, k*math.pi/2, (k+1)*math.pi/2)
    c.close_path()
def cristal(c, x, y, r, rot=0, col=(.55, .91, .98), p=6):
    c.save(); c.translate(x, y); c.rotate(rot); c.set_line_width(r*.13); c.set_line_cap(1); c.set_source_rgb(*col)
    for _ in range(p): c.move_to(0, 0); c.line_to(0, -r); c.move_to(-r*.26, -r*.86); c.line_to(0, -r*.55); c.line_to(r*.26, -r*.86); c.rotate(2*math.pi/p)
    c.stroke(); c.restore()
class Jeu(Gtk.Window):
    W, H, NOM = 900, 640, ''
    def __init__(s):
        super().__init__(title=s.NOM, default_width=s.W, default_height=s.H, icon_name='applications-games'); s.a = Gtk.DrawingArea(can_focus=True); s.add(s.a); M = Gdk.EventMask; s.a.add_events(M.POINTER_MOTION_MASK | M.BUTTON_PRESS_MASK); s.t = set(); s.m = [s.W/2, s.H/2]; s.k = (1, 0, 0)
        s.a.connect('draw', s._d); s.connect('key-press-event', s._k); s.connect('key-release-event', lambda _, e: s.t.discard(Gdk.keyval_name(Gdk.keyval_to_lower(e.keyval)))); s.a.connect('motion-notify-event', lambda _, e: s._m(e)); s.a.connect('button-press-event', lambda _, e: (s._m(e), s.clic(*s.m))); s.connect('focus-out-event', lambda *_: s.t.clear() and False); s.connect('destroy', Gtk.main_quit)
        s.debut(); s.last = GLib.get_monotonic_time(); GLib.timeout_add(16, s._p); s.show_all()
    def _m(s, e): k, x, y = s.k; s.m = [(e.x-x)/k, (e.y-y)/k]
    def _k(s, _, e): n = Gdk.keyval_name(Gdk.keyval_to_lower(e.keyval)); s.t.add(n); s.touche(n)
    def _p(s): n = GLib.get_monotonic_time(); dt = min((n-s.last)/1e6, .04); s.last = n; s.pas(dt); s.a.queue_draw(); return True
    def _d(s, w, c): L, H = w.get_allocated_width(), w.get_allocated_height(); k = min(L/s.W, H/s.H); s.k = (k, (L-s.W*k)/2, (H-s.H*k)/2); c.set_source_rgb(.025, .06, .11); c.paint(); c.translate(*s.k[1:]); c.scale(k, k); c.rectangle(0, 0, s.W, s.H); c.clip(); s.dessin(c)
    def touche(s, n): pass
    def clic(s, x, y): pass
    def voile(s, c, t, *l):
        c.set_source_rgba(.02, .06, .12, .80); c.paint(); ecrit(c, t, s.W/2, s.H*.40, 52, (.55, .91, .98)); [ecrit(c, x, s.W/2, s.H*.49+i*34, 20) for i, x in enumerate(l)]
class Hockey(Jeu):
    NOM = 'Hockey sur glace'
    def debut(s): s.mode = 0; s.score = [0, 0]; s.fini = ''; s.place(random.choice((-1, 1)))
    def place(s, sens): s.p = [s.W/2, s.H/2]; s.v = [0, 0]; s.att = .8; s.sens = sens; s.j = [[130, s.H/2, 0, 0], [s.W-130, s.H/2, 0, 0]]
    def touche(s, n):
        if s.mode == 0 or s.fini:
            if n in ('1', 'ampersand', 'plus', 'kp_1'): s.mode = 1
            elif n in ('2', 'eacute', 'quotedbl', 'kp_2'): s.mode = 2
            elif n in ('space', 'return') and s.fini: pass
            else: return
            s.score = [0, 0]; s.fini = ''; s.place(1)
        elif n == 'escape': s.mode = 0
    def clic(s, x, y):
        if s.mode == 0 or s.fini: s.touche('1' if x < s.W/2 else '2')
    def pas(s, dt):
        if s.mode == 0 or s.fini: return
        def bouge(i, vx, vy, vmax):
            j = s.j[i]; n = math.hypot(vx, vy); q = min(1, vmax/n) if n else 0; x, y = j[0], j[1]; g = (46, s.W/2-40) if i == 0 else (s.W/2+40, s.W-46); j[0] = max(g[0], min(g[1], x+vx*q*dt)); j[1] = max(56, min(s.H-56, y+vy*q*dt)); j[2:] = [(j[0]-x)/dt, (j[1]-y)/dt] if dt else [0, 0]
        T = s.t; k = lambda a, b: (a in T)-(b in T)
        if s.mode == 1:
            dx, dy = k('right', 'left') or k('d', 'a') or k('d', 'q'), k('down', 'up') or k('s', 'w') or k('s', 'z')
            if dx or dy: bouge(0, dx*700, dy*700, 700); s.sour = list(s.m)
            elif s.m != getattr(s, 'sour', None): bouge(0, (s.m[0]-s.j[0][0])*14, (s.m[1]-s.j[0][1])*14, 1250)
            else: bouge(0, 0, 0, 1)
            j = s.j[1]; dif = 330+35*min(6, s.score[0]); av = s.p[0] > s.W/2-30
            cx, cy = (s.p[0]+(16 if s.p[0] < j[0] else 90), s.p[1]+s.v[1]*.08) if av else (s.W-120, s.H/2+(s.p[1]-s.H/2)*.5); bouge(1, (cx-j[0])*7, (cy-j[1])*7, dif)
        else: bouge(0, (k('d', 'a') or k('d', 'q'))*680, (k('s', 'w') or k('s', 'z'))*680, 680); bouge(1, k('right', 'left')*680, k('down', 'up')*680, 680)
        if s.att > 0:
            s.att -= dt
            if s.att <= 0: s.v = [s.sens*250, random.uniform(-160, 160)]
            return
        for _ in range(4):
            s.p[0] += s.v[0]*dt/4; s.p[1] += s.v[1]*dt/4; but = abs(s.p[1]-s.H/2) < 92
            if s.p[1] < 40 or s.p[1] > s.H-40: s.p[1] = max(40, min(s.H-40, s.p[1])); s.v[1] *= -.94
            if (s.p[0] < 40 or s.p[0] > s.W-40) and not but: s.p[0] = max(40, min(s.W-40, s.p[0])); s.v[0] *= -.94
            for j in s.j:
                dx, dy = s.p[0]-j[0], s.p[1]-j[1]; d = math.hypot(dx, dy) or 1
                if d < 58:
                    nx, ny = dx/d, dy/d; s.p = [j[0]+nx*58.5, j[1]+ny*58.5]; r = (s.v[0]-j[2])*nx+(s.v[1]-j[3])*ny
                    if r < 0:
                        s.v[0] -= 1.85*r*nx; s.v[1] -= 1.85*r*ny; n = math.hypot(*s.v)
                        if n > 1150: s.v = [q*1150/n for q in s.v]
                        if r < -130: R.jouer('flocon')
        s.v = [q*(1-.16*dt) for q in s.v]
        if s.p[0] < 8 or s.p[0] > s.W-8:
            g = 1 if s.p[0] < 8 else 0; s.score[g] += 1; R.jouer('complete'); s.place(-1 if g else 1)
            if s.score[g] >= 7: s.fini = ('Tu as gagné !' if g == 0 else "L'ordinateur gagne") if s.mode == 1 else f'Joueur {g+1} gagne !'
    def dessin(s, c):
        c.set_source_rgb(.90, .96, .99); rond(c, 18, 18, s.W-36, s.H-36, 60); c.fill_preserve(); c.set_source_rgb(.20, .45, .66); c.set_line_width(8); c.stroke(); c.set_source_rgba(.6, .78, .9, .35); c.set_line_width(1.5)
        for i in range(24): a = i*97 % s.W; b = i*173 % s.H; c.move_to(a, b); c.curve_to(a+50, b+20, a+90, b-14, a+150, b+12); c.stroke()
        c.set_source_rgb(.85, .27, .35); c.set_line_width(5); c.move_to(s.W/2, 22); c.line_to(s.W/2, s.H-22); c.stroke(); c.set_source_rgb(.2, .5, .8); c.arc(s.W/2, s.H/2, 86, 0, 7); c.stroke()
        for x in (10, s.W-22): c.set_source_rgb(.85, .27, .35); c.rectangle(x, s.H/2-92, 12, 184); c.fill()
        cristal(c, s.W/2, s.H/2, 48, 0, (.72, .87, .96)); ecrit(c, str(s.score[0]), s.W/2-70, 76, 44, (.16, .42, .66)); ecrit(c, str(s.score[1]), s.W/2+70, 76, 44, (.78, .22, .32))
        for j, col in zip(s.j, ((.15, .50, .78), (.85, .27, .38))): c.set_source_rgba(.1, .2, .35, .22); c.arc(j[0]+4, j[1]+7, 40, 0, 7); c.fill(); c.set_source_rgb(*col); c.arc(j[0], j[1], 38, 0, 7); c.fill(); c.set_source_rgba(1, 1, 1, .35); c.arc(j[0], j[1], 24, 0, 7); c.fill(); c.set_source_rgb(*col); c.arc(j[0], j[1], 15, 0, 7); c.fill()
        c.set_source_rgb(.06, .10, .16); c.arc(*s.p, 20, 0, 7); c.fill(); c.set_source_rgb(.25, .32, .42); c.arc(*s.p, 13, 0, 7); c.stroke()
        if s.fini: s.voile(c, s.fini, f'{s.score[0]} à {s.score[1]}', '1 : contre l\'ordinateur     2 : à deux')
        elif s.mode == 0: s.voile(c, s.NOM, '1 : contre l\'ordinateur (souris ou flèches)', '2 : à deux (WASD ou ZQSD, et flèches)', 'Premier à 7 buts')
class Casse(Jeu):
    NOM = 'Casse-glace'; W, H = 800, 700
    def debut(s): s.etat = 'titre'; s.neuf()
    def neuf(s): s.niv, s.pts, s.vies = 1, 0, 3; s.niveau()
    def niveau(s):
        r = random.Random(s.niv*31); s.br = {}
        for y in range(min(9, 4+s.niv)):
            for x in range(6):
                if r.random() < .84: d = 1+(r.random() < .10*s.niv)+(r.random() < .05*s.niv); s.br[(x, y)] = s.br[(11-x, y)] = d
        s.bonus, s.ecl, s.large = [], [], 0; s.sert()
    def sert(s): s.x = s.W/2; s.ba = [[s.W/2, s.H-74, 0, 0]]; s.colle = True
    def lance(s):
        if s.etat != 'jeu':
            if s.etat == 'fin': s.neuf()
            s.etat = 'jeu'
        elif s.colle: s.colle = False; v = 400+s.niv*22; a = random.uniform(-.5, .5); s.ba[0][2:] = [v*math.sin(a), -v*math.cos(a)]
    def touche(s, n):
        if n in ('space', 'return', 'up'): s.lance()
    def clic(s, x, y): s.lance()
    def pas(s, dt):
        if s.etat != 'jeu': return
        d = ('right' in s.t or 'd' in s.t)-('left' in s.t or 'a' in s.t or 'q' in s.t); s.large = max(0, s.large-dt); L = 92 if s.large else 62
        if d: s.x += d*760*dt; s.sour = s.m[0]
        elif s.m[0] != getattr(s, 'sour', s.W/2): s.x = s.m[0]
        s.x = max(L, min(s.W-L, s.x))
        if s.colle: s.ba[0][0] = s.x
        for b in s.ba[:]:
            if s.colle: break
            for _ in range(4):
                b[0] += b[2]*dt/4; b[1] += b[3]*dt/4
                if b[0] < 11 or b[0] > s.W-11: b[0] = max(11, min(s.W-11, b[0])); b[2] *= -1
                if b[1] < 61: b[1] = 61; b[3] = abs(b[3])
                if b[3] > 0 and s.H-68 < b[1] < s.H-44 and abs(b[0]-s.x) < L+9: v = min(760, math.hypot(b[2], b[3])*1.012); a = (b[0]-s.x)/L*1.05; b[2], b[3] = v*math.sin(a), -v*math.cos(a); b[1] = s.H-69
                gx, gy = int((b[0]-22)//63), int((b[1]-90)//30)
                for k in ((gx, gy), (gx+1, gy), (gx-1, gy), (gx, gy+1), (gx, gy-1)):
                    if k not in s.br: continue
                    x0, y0 = 22+k[0]*63+2, 90+k[1]*30+2; px, py = max(x0, min(x0+59, b[0])), max(y0, min(y0+26, b[1]))
                    if math.hypot(b[0]-px, b[1]-py) < 10:
                        if px in (x0, x0+59) and not (py in (y0, y0+26) and abs(b[3]) > abs(b[2])): b[2] = abs(b[2])*(-1 if px == x0 else 1)
                        else: b[3] = abs(b[3])*(-1 if py == y0 else 1)
                        s.br[k] -= 1; s.pts += 10; R.jouer('flocon') if s.br[k] <= 0 else None
                        if s.br[k] <= 0:
                            del s.br[k]; s.ecl += [[px, py, random.uniform(-160, 160), random.uniform(-200, 60), .7] for _ in range(9)]
                            if random.random() < .12: s.bonus.append([px, py, random.choice(('large', 'balles', 'vie'))])
                        break
            if b[1] > s.H+20: s.ba.remove(b)
        for e in s.ecl: e[0] += e[2]*dt; e[1] += e[3]*dt; e[3] += 500*dt; e[4] -= dt
        s.ecl = [e for e in s.ecl if e[4] > 0]
        for b in s.bonus[:]:
            b[1] += 170*dt
            if s.H-72 < b[1] < s.H-36 and abs(b[0]-s.x) < L+14:
                s.bonus.remove(b); R.jouer('complete'); s.pts += 50
                if b[2] == 'large': s.large = 14
                elif b[2] == 'vie': s.vies = min(5, s.vies+1)
                elif s.ba and not s.colle: x, y, vx, vy = s.ba[0]; s.ba += [[x, y, vx*.8+q, -abs(vy)] for q in (-140, 140)]
            elif b[1] > s.H+20: s.bonus.remove(b)
        if not s.br: s.niv += 1; s.pts += 200; R.jouer('complete'); s.niveau()
        elif not s.ba:
            s.vies -= 1; R.jouer('dialog-error')
            if s.vies: s.sert()
            else: s.etat = 'fin'; s.rec = max(s.pts, records().get('casse', 0)); records(casse=s.rec); s.sert()
    def dessin(s, c):
        import cairo
        g = cairo.LinearGradient(0, 0, 0, s.H); g.add_color_stop_rgb(0, .03, .08, .17); g.add_color_stop_rgb(1, .07, .20, .32); c.set_source(g); c.paint()
        for (x, y), d in s.br.items():
            q = (.18+.05*y, .60-.03*y, .86-.02*y) if d == 1 else (.52, .72, .92) if d == 2 else (.86, .94, 1); c.set_source_rgb(*q); rond(c, 24+x*63, 92+y*30, 59, 26, 5); c.fill(); c.set_source_rgba(1, 1, 1, .32); rond(c, 28+x*63, 95+y*30, 51, 6, 3); c.fill()
        for x, y, _, _, a in s.ecl: c.set_source_rgba(.8, .97, 1, a); c.rectangle(x, y, 5, 5); c.fill()
        for x, y, k in s.bonus: c.set_source_rgb(*{'large': (.3, .8, .6), 'balles': (.95, .7, .3), 'vie': (.95, .35, .45)}[k]); c.arc(x, y, 14, 0, 7); c.fill(); ecrit(c, {'large': '↔', 'balles': '3', 'vie': '♥'}[k], x, y+6, 17, (1, 1, 1))
        L = 92 if s.large else 62; c.set_source_rgb(.55, .91, .98); rond(c, s.x-L, s.H-60, 2*L, 16, 8); c.fill()
        for b in s.ba: c.set_source_rgba(.6, .95, 1, .22); c.arc(b[0], b[1], 17, 0, 7); c.fill(); c.set_source_rgb(1, 1, 1); c.arc(b[0], b[1], 9, 0, 7); c.fill()
        c.set_source_rgba(.01, .04, .08, .7); c.rectangle(0, 0, s.W, 50); c.fill(); ecrit(c, f'{s.pts} points', 20, 33, 20, centre=False); ecrit(c, f'Niveau {s.niv}', s.W/2, 33, 20); ecrit(c, '♥ '*s.vies, s.W-150, 33, 20, (1, .45, .55), False)
        if s.etat == 'titre': s.voile(c, s.NOM, 'Souris ou flèches pour bouger', 'Clic ou espace pour lancer la balle', f"Record : {records().get('casse', 0)}")
        elif s.etat == 'fin': s.voile(c, 'Perdu !', f'{s.pts} points, niveau {s.niv}', f'Record : {s.rec}', 'Clic ou espace pour rejouer')
class Memoire(Jeu):
    NOM = 'Mémoire de glace'; W, H = 820, 660
    def debut(s): s.c = [i for i in range(12)]*2; random.shuffle(s.c); s.vu, s.ok, s.coups, s.att, s.tps, s.an = [], set(), 0, 0, 0, [0]*24; s.go = False
    def touche(s, n):
        if len(s.ok) == 24 and n in ('space', 'return'): s.debut()
    def clic(s, x, y):
        if len(s.ok) == 24: return s.debut()
        i, j = int((x-26)//128), int((y-70)//142)
        if s.att or not (0 <= i < 6 and 0 <= j < 4): return
        k = j*6+i
        if k in s.ok or k in s.vu: return
        s.go = True; s.vu.append(k); R.jouer('flocon')
        if len(s.vu) == 2:
            s.coups += 1
            if s.c[s.vu[0]] == s.c[s.vu[1]]:
                s.ok |= set(s.vu); s.vu = []; R.jouer('complete')
                if len(s.ok) == 24: s.rec = min(s.coups, records().get('memoire', 999)); records(memoire=s.rec)
            else: s.att = .9
    def pas(s, dt):
        if s.go and len(s.ok) < 24: s.tps += dt
        if s.att: s.att = max(0, s.att-dt); s.vu = s.vu if s.att else []
        for i in range(24): o = i in s.ok or i in s.vu; s.an[i] += (o-s.an[i])*min(1, dt*13)
    def dessin(s, c):
        c.set_source_rgb(.04, .11, .19); c.paint(); ecrit(c, f'{s.coups} coups', 28, 44, 22, centre=False); ecrit(c, f'{int(s.tps)//60}:{int(s.tps)%60:02d}', s.W/2, 44, 22); ecrit(c, f'{len(s.ok)//2} paires sur 12', s.W-200, 44, 22, centre=False)
        P = ((.55, .91, .98), (1, .82, .48), (1, .5, .58), (.6, .95, .7), (.78, .66, 1), (1, .68, .4))
        for k in range(24):
            x, y = 26+k % 6*128+60, 70+k//6*142+66; a = s.an[k]; z = abs(math.cos(a*math.pi)); f = a > .5; c.save(); c.translate(x, y); c.scale(max(.03, z), 1); c.set_source_rgb(*((.90, .96, 1) if f else (.13, .38, .57))); rond(c, -56, -62, 112, 124, 14); c.fill(); m = s.c[k]
            if f:
                col = [q*.72 for q in P[m % 6]]; c.set_source_rgb(*col)
                if m < 6: cristal(c, 0, 0, 38, .2*m, col, 3+m)
                elif m == 6: c.arc(0, 18, 24, 0, 7); c.fill(); c.arc(0, -18, 16, 0, 7); c.fill()
                elif m == 7: [(c.move_to(-34+j*6, 24-j*22), c.line_to(34-j*6, 24-j*22), c.line_to(0, -10-j*20), c.fill()) for j in range(3)]
                elif m == 8: c.move_to(-42, 34); c.line_to(-8, -34); c.line_to(8, -6); c.line_to(18, -20); c.line_to(42, 34); c.fill()
                elif m == 9: c.arc(0, 0, 32, 0, 7); c.fill(); c.set_source_rgb(.90, .96, 1); c.arc(15, -9, 27, 0, 7); c.fill()
                elif m == 10: c.move_to(0, 36); c.curve_to(-66, -10, -28, -52, 0, -18); c.curve_to(28, -52, 66, -10, 0, 36); c.fill()
                else: [(c.move_to if j == 0 else c.line_to)(math.sin(j*math.pi/5)*(38 if j % 2 == 0 else 16), -math.cos(j*math.pi/5)*(38 if j % 2 == 0 else 16)) for j in range(10)]; c.fill()
            else: cristal(c, 0, 0, 30, 0, (.32, .62, .80))
            c.restore()
        if len(s.ok) == 24: s.voile(c, 'Bravo !', f'{s.coups} coups en {int(s.tps)//60}:{int(s.tps)%60:02d}', f'Record : {s.rec} coups', 'Clic pour rejouer')
class Serpent(Jeu):
    NOM = 'Serpent de glace'; W, H = 800, 640; N, M = 25, 18
    def debut(s): s.etat = 'titre'; s.neuf()
    def neuf(s): s.c = [(6-i, 9) for i in range(4)]; s.d = (1, 0); s.file = []; s.pts = 0; s.t0 = 0; s.or_ = None; s.pousse = 0; s.fruit = s.libre()
    def libre(s): L = [(x, y) for x in range(s.N) for y in range(s.M) if (x, y) not in s.c and (x, y) != getattr(s, 'fruit', None)]; return random.choice(L) if L else None
    def touche(s, n):
        d = {'up': (0, -1), 'w': (0, -1), 'z': (0, -1), 'down': (0, 1), 's': (0, 1), 'left': (-1, 0), 'a': (-1, 0), 'q': (-1, 0), 'right': (1, 0), 'd': (1, 0)}.get(n)
        if s.etat != 'jeu':
            if n in ('space', 'return'): s.clic(0, 0)
            elif n != 'p' or s.etat != 'pause': return
            else: s.etat = 'jeu'
        elif n == 'p': s.etat = 'pause'
        elif d and len(s.file) < 3:
            a = s.file[-1] if s.file else s.d
            if d[0] != -a[0] or d[1] != -a[1]: s.file.append(d)
    def clic(s, x, y):
        if s.etat == 'fin': s.neuf()
        s.etat = 'jeu'
    def pas(s, dt):
        if s.etat != 'jeu': return
        s.t0 += dt; v = max(.065, .15-.003*(s.pts//10))
        if s.or_: s.or_[1] -= dt; s.or_ = s.or_ if s.or_[1] > 0 else None
        if s.t0 < v: return
        s.t0 = 0; s.d = s.file.pop(0) if s.file else s.d; t = (s.c[0][0]+s.d[0], s.c[0][1]+s.d[1]); corps = s.c if s.pousse else s.c[:-1]
        if not (0 <= t[0] < s.N and 0 <= t[1] < s.M) or t in corps: s.etat = 'fin'; R.jouer('dialog-error'); s.rec = max(s.pts, records().get('serpent', 0)); records(serpent=s.rec); return
        s.c.insert(0, t)
        if t == s.fruit:
            s.pts += 10; s.pousse += 2; R.jouer('flocon'); s.fruit = s.libre()
            if s.pts % 50 == 0 and s.libre(): s.or_ = [s.libre(), 6]
        elif s.or_ and t == s.or_[0]: s.pts += 50; s.or_ = None; R.jouer('complete')
        if s.pousse: s.pousse -= 1
        else: s.c.pop()
    def dessin(s, c):
        c.set_source_rgb(.04, .11, .19); c.paint(); ecrit(c, f'{s.pts} points', 26, 42, 22, centre=False); ecrit(c, 'P : pause', s.W-120, 42, 16, (.6, .75, .85), False, 0); k = 30; ox, oy = 25, 70
        for x in range(s.N):
            for y in range(s.M): c.set_source_rgb(*((.10, .22, .33) if (x+y) % 2 else (.12, .25, .37))); c.rectangle(ox+x*k, oy+y*k, k, k); c.fill()
        n = len(s.c)
        for i, (x, y) in reversed(list(enumerate(s.c))): a = 1-.55*i/n; c.set_source_rgb(.30*a+.05, .78*a, .95*a); rond(c, ox+x*k+1.5, oy+y*k+1.5, k-3, k-3, 9); c.fill()
        x, y = s.c[0]; c.set_source_rgb(.02, .08, .14); dx, dy = s.d
        for q in (-1, 1): c.arc(ox+x*k+15+dx*5+dy*6*q, oy+y*k+15+dy*5+dx*6*q, 3, 0, 7); c.fill()
        if s.fruit: cristal(c, ox+s.fruit[0]*k+15, oy+s.fruit[1]*k+15, 13, 0, (1, 1, 1))
        if s.or_: cristal(c, ox+s.or_[0][0]*k+15, oy+s.or_[0][1]*k+15, 12+2*math.sin(s.or_[1]*8), s.or_[1], (1, .82, .35))
        if s.etat == 'titre': s.voile(c, s.NOM, 'Flèches pour diriger le serpent', 'Flocon : 10 points. Flocon doré : 50 points', 'Espace pour commencer', f"Record : {records().get('serpent', 0)}")
        elif s.etat == 'pause': s.voile(c, 'Pause', 'P pour reprendre')
        elif s.etat == 'fin': s.voile(c, 'Perdu !', f'{s.pts} points', f'Record : {s.rec}', 'Espace pour rejouer')
LIGNES = [[(x+i*dx, y+i*dy) for i in range(4)] for x in range(7) for y in range(6) for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)) if 0 <= x+3*dx < 7 and 0 <= y+3*dy < 6]
class Quatre(Jeu):
    NOM = 'Quatre glaçons'; W, H = 760, 700
    def debut(s): s.mode = 0; s.vic = [0, 0]; s.neuf()
    def neuf(s): s.g = {}; s.tour = 1; s.fin = None; s.anim = None; s.col = 3; s.att = 0; s.ligne = []
    def haut(s, x): return next((y for y in range(5, -1, -1) if (x, y) not in s.g), None)
    def gagne(s, g, j): return next((l for l in LIGNES if all(g.get(p) == j for p in l)), None)
    def note(s, g):
        t = 0
        for l in LIGNES:
            v = [g.get(p, 0) for p in l]; a, b = v.count(2), v.count(1)
            if a and b: continue
            if a == 4: return 100000
            if b == 4: return -100000
            t += (0, 1, 6, 30)[a]-(0, 1, 6, 34)[b]
        return t+sum((g.get((3, y), 0) == 2)-(g.get((3, y), 0) == 1) for y in range(6))*3
    def cherche(s, g, p, a, b, j):
        n = s.note(g)
        if p == 0 or abs(n) > 50000 or len(g) == 42: return n*(1+p*.01), None
        m = None
        for x in (3, 2, 4, 1, 5, 0, 6):
            y = next((y for y in range(5, -1, -1) if (x, y) not in g), None)
            if y is None: continue
            g[(x, y)] = j; v, _ = s.cherche(g, p-1, a, b, 3-j); del g[(x, y)]
            if m is None or (v > m[0] if j == 2 else v < m[0]): m = (v, x)
            if j == 2: a = max(a, v)
            else: b = min(b, v)
            if a >= b: break
        return m
    def joue(s, x):
        y = s.haut(x)
        if y is not None: s.anim = [x, y, -1.0, 0, s.tour]
    def touche(s, n):
        if s.mode == 0 or s.fin:
            if n in ('1', 'ampersand', 'plus', 'kp_1'): s.mode = 1; s.neuf()
            elif n in ('2', 'eacute', 'quotedbl', 'kp_2'): s.mode = 2; s.neuf()
        elif n == 'escape': s.mode = 0
        elif n == 'left': s.col = max(0, s.col-1); s.sour = list(s.m)
        elif n == 'right': s.col = min(6, s.col+1); s.sour = list(s.m)
        elif n in ('space', 'return', 'down') and not s.anim and (s.mode == 2 or s.tour == 1): s.joue(s.col)
    def clic(s, x, y):
        if s.mode == 0 or s.fin: s.touche('1' if x < s.W/2 else '2')
        elif not s.anim and (s.mode == 2 or s.tour == 1): s.joue(max(0, min(6, int((x-30)//100))))
    def pas(s, dt):
        if s.m != getattr(s, 'sour', None): s.col = max(0, min(6, int((s.m[0]-30)//100))); s.sour = list(s.m)
        if s.anim:
            a = s.anim; a[3] += 55*dt; a[2] += a[3]*dt
            if a[2] >= a[1]:
                s.g[(a[0], a[1])] = a[4]; s.anim = None; R.jouer('flocon'); l = s.gagne(s.g, a[4])
                if l: s.ligne = l; s.vic[a[4]-1] += 1; s.fin = ('Tu as gagné !' if a[4] == 1 else "L'ordinateur gagne") if s.mode == 1 else f'Joueur {a[4]} gagne !'; R.jouer('complete' if s.mode == 2 or a[4] == 1 else 'dialog-error'); s.att = 1.4
                elif len(s.g) == 42: s.fin = 'Égalité'; s.att = 1
                else: s.tour = 3-s.tour; s.att = .35
        elif s.att > 0: s.att -= dt
        elif s.mode == 1 and s.tour == 2 and not s.fin: s.joue(s.cherche(s.g, 4, -1e9, 1e9, 2)[1])
    def dessin(s, c):
        COL = {1: (.45, .88, .98), 2: (1, .62, .38)}; c.set_source_rgb(.04, .10, .18); c.paint(); ecrit(c, f'{s.vic[0]} à {s.vic[1]}', s.W/2, 40, 24)
        def jeton(x, y, j, a=1): c.set_source_rgba(*COL[j], a); c.arc(80+x*100, 145+y*92, 37, 0, 7); c.fill(); c.set_source_rgba(1, 1, 1, .35*a); c.set_line_width(4); c.arc(80+x*100, 145+y*92, 27, 0, 7); c.stroke()
        if s.mode and not s.fin and not s.anim and (s.mode == 2 or s.tour == 1): c.set_source_rgb(*COL[s.tour]); x = 80+s.col*100; c.move_to(x-15, 64); c.line_to(x+15, 64); c.line_to(x, 84); c.fill()
        c.set_source_rgb(.10, .30, .48); rond(c, 28, 94, 704, 566, 22); c.fill()
        for x in range(7):
            for y in range(6): c.set_source_rgb(.04, .12, .21); c.arc(80+x*100, 145+y*92, 38, 0, 7); c.fill()
        for (x, y), j in s.g.items(): jeton(x, y, j)
        if s.anim: jeton(s.anim[0], s.anim[2], s.anim[4])
        for x, y in s.ligne: c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.arc(80+x*100, 145+y*92, 38, 0, 7); c.stroke()
        if s.fin and s.att <= 0: s.voile(c, s.fin, "1 : contre l'ordinateur     2 : à deux")
        elif s.mode == 0: s.voile(c, s.NOM, 'Aligne quatre glaçons avant ton adversaire', "1 : contre l'ordinateur     2 : à deux", 'Souris, ou flèches et espace')
class Labyrinthe(Jeu):
    NOM = 'Labyrinthe de glace'; W, H = 860, 700
    def debut(s): s.etat = 'titre'; s.niv = 1; s.creer()
    def creer(s):
        s.n = min(9+2*s.niv, 25); s.m_ = min(7+2*((s.niv+1)//2), 19); s.o = {(x, y): set() for x in range(s.n) for y in range(s.m_)}; p = [(0, 0)]; vu = {(0, 0)}
        while p:
            x, y = p[-1]; v = [(x+a, y+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x+a, y+b) in s.o and (x+a, y+b) not in vu]
            if v: q = random.choice(v); s.o[(x, y)].add(q); s.o[q].add((x, y)); vu.add(q); p.append(q)
            else: p.pop()
        s.p = (0, 0); s.f = [0., 0.]; s.fin = (s.n-1, s.m_-1); s.tps = 18+s.n*s.m_*.22; s.rest = s.tps; s.trace = {(0, 0)}; L = [c for c in s.o if c not in (s.p, s.fin)]; s.gem = set(random.sample(L, 3+s.niv//2)); s.pris = 0; s.rep = 0
    def touche(s, n):
        if n in ('space', 'return') and s.etat != 'jeu':
            if s.etat == 'gagne': s.niv += 1; s.creer()
            elif s.etat == 'perdu': s.niv = 1; s.creer()
            s.etat = 'jeu'
        elif n == 'p' and s.etat in ('jeu', 'pause'): s.etat = 'pause' if s.etat == 'jeu' else 'jeu'
        elif s.etat == 'jeu': s.va(n)
    def clic(s, x, y): s.etat != 'jeu' and s.touche('space')
    def va(s, n):
        d = {'up': (0, -1), 'w': (0, -1), 'z': (0, -1), 'down': (0, 1), 's': (0, 1), 'left': (-1, 0), 'a': (-1, 0), 'q': (-1, 0), 'right': (1, 0), 'd': (1, 0)}.get(n)
        if not d: return
        q = (s.p[0]+d[0], s.p[1]+d[1]); s.rep = .13
        if q in s.o[s.p]:
            s.p = q; s.trace.add(q)
            if q in s.gem: s.gem.discard(q); s.pris += 1; s.rest = min(s.tps, s.rest+6); R.jouer('flocon')
            if q == s.fin:
                s.etat = 'gagne'; R.jouer('complete')
                if s.niv > records().get('labyrinthe', 0): records(labyrinthe=s.niv)
    def pas(s, dt):
        for i in (0, 1): s.f[i] += (s.p[i]-s.f[i])*min(1, dt*18)
        if s.etat != 'jeu': return
        s.rest -= dt; s.rep -= dt
        if s.rest <= 0: s.etat = 'perdu'; R.jouer('dialog-error'); return
        if s.rep <= 0:
            for n in ('up', 'down', 'left', 'right', 'z', 'w', 's', 'q', 'a', 'd'):
                if n in s.t: s.va(n); break
    def dessin(s, c):
        c.set_source_rgb(.04, .11, .19); c.paint(); k = min((s.W-50)/s.n, (s.H-110)/s.m_); ox, oy = (s.W-k*s.n)/2, 72+(s.H-92-k*s.m_)/2; ecrit(c, f'Niveau {s.niv}', 30, 42, 22, centre=False); c.set_source_rgb(.12, .25, .37); rond(c, 210, 24, 440, 18, 9); c.fill(); r = max(0, s.rest/s.tps); c.set_source_rgb(*((.40, .85, .97) if r > .3 else (1, .5, .4))); rond(c, 210, 24, max(18, 440*r), 18, 9); c.fill(); ecrit(c, f'{s.pris} cristaux', s.W-150, 42, 20, centre=False)
        c.set_source_rgb(.10, .23, .35); c.rectangle(ox, oy, k*s.n, k*s.m_); c.fill(); c.set_source_rgba(.45, .88, .98, .13)
        for x, y in s.trace: c.rectangle(ox+x*k, oy+y*k, k, k)
        c.fill(); X, Y = s.fin; c.set_source_rgba(.45, 1, .75, .35); c.rectangle(ox+X*k, oy+Y*k, k, k); c.fill(); cristal(c, ox+(X+.5)*k, oy+(Y+.5)*k, k*.34, 0, (.55, 1, .8))
        for x, y in s.gem: cristal(c, ox+(x+.5)*k, oy+(y+.5)*k, k*.26, .3, (1, .85, .4), 4)
        c.set_source_rgb(.72, .94, 1); c.set_line_width(max(2.5, k*.09)); c.set_line_cap(1)
        for (x, y), v in s.o.items():
            if (x+1, y) not in v: c.move_to(ox+(x+1)*k, oy+y*k); c.line_to(ox+(x+1)*k, oy+(y+1)*k)
            if (x, y+1) not in v: c.move_to(ox+x*k, oy+(y+1)*k); c.line_to(ox+(x+1)*k, oy+(y+1)*k)
        c.move_to(ox, oy+k*s.m_); c.line_to(ox, oy); c.line_to(ox+k*s.n, oy); c.stroke(); x, y = ox+(s.f[0]+.5)*k, oy+(s.f[1]+.5)*k; c.set_source_rgb(1, .62, .38); c.arc(x, y, k*.30, 0, 7); c.fill(); c.set_source_rgba(1, 1, 1, .5); c.arc(x-k*.09, y-k*.09, k*.09, 0, 7); c.fill()
        if s.etat == 'titre': s.voile(c, s.NOM, 'Flèches pour avancer. Rejoins le cristal vert.', 'Les cristaux dorés rendent du temps', 'Espace pour commencer', f"Record : niveau {records().get('labyrinthe', 0)}")
        elif s.etat == 'pause': s.voile(c, 'Pause', 'P pour reprendre')
        elif s.etat == 'gagne': s.voile(c, 'Sorti !', f'{s.rest:.0f} secondes en réserve', 'Espace pour le niveau suivant')
        elif s.etat == 'perdu': s.voile(c, 'Gelé !', f'Tu as atteint le niveau {s.niv}', 'Espace pour rejouer')
class Avalanche(Jeu):
    NOM = 'Avalanche'; W, H = 720, 760
    def debut(s): s.etat = 'titre'; s.neuf()
    def neuf(s): s.x = s.W/2; s.vx = 0; s.y = 0; s.vy = 0; s.b = []; s.t0 = 0; s.pr = 0; s.pts = 0; s.vies = 3; s.inv = 0; s.ecl = []; s.dx = 1
    def touche(s, n):
        if n in ('space', 'return', 'up', 'z', 'w'):
            if s.etat == 'jeu':
                if s.y == 0: s.vy = 620
            elif n in ('space', 'return'): s.etat == 'fin' and s.neuf(); s.etat = 'jeu'
        elif n == 'p' and s.etat in ('jeu', 'pause'): s.etat = 'pause' if s.etat == 'jeu' else 'jeu'
    def clic(s, x, y): s.touche('space')
    def pas(s, dt):
        for e in s.ecl: e[0] += e[2]*dt; e[1] += e[3]*dt; e[3] += 900*dt; e[4] -= dt
        s.ecl = [e for e in s.ecl if e[4] > 0]
        if s.etat != 'jeu': return
        T = s.t; d = bool(T & {'right', 'd'})-bool(T & {'left', 'a', 'q'}); s.vx += (d*430-s.vx)*min(1, dt*9); s.x = max(30, min(s.W-30, s.x+s.vx*dt)); s.dx = d or s.dx
        if s.y > 0 or s.vy > 0: s.y += s.vy*dt; s.vy -= 1700*dt
        if s.y <= 0: s.y = 0; s.vy = 0
        s.t0 += dt; s.pr -= dt; s.inv = max(0, s.inv-dt); s.pts += dt*10
        if s.pr <= 0: s.pr = max(.17, .75-s.t0*.009)*random.uniform(.7, 1.3); g = random.random(); s.b.append([s.x if g < .15 else random.uniform(30, s.W-30), -50, 0 if g > .84 else random.uniform(20, 42), random.uniform(190, 280)+min(260, s.t0*4), random.random()*6, random.uniform(-2, 2)])
        gar = []; sol = s.H-86
        for o in s.b:
            o[1] += o[3]*dt; o[4] += o[5]*dt; r = o[2] or 16; dist = math.hypot(o[0]-s.x, o[1]-(sol-30-s.y))
            if dist < r+22:
                if o[2] == 0: s.pts += 50; R.jouer('flocon'); continue
                if not s.inv:
                    s.vies -= 1; s.inv = 1.8; R.jouer('dialog-error'); s.eclat(o)
                    if s.vies <= 0: s.etat = 'fin'; s.rec = max(int(s.pts), records().get('avalanche', 0)); records(avalanche=s.rec)
                    continue
            if o[1] > sol-r*.5: s.eclat(o); continue
            gar.append(o)
        s.b = gar
    def eclat(s, o): s.ecl += [[o[0], o[1], random.uniform(-190, 190), random.uniform(-330, -60), random.uniform(.3, .7)] for _ in range(4 if o[2] == 0 else 9)]
    def dessin(s, c):
        import cairo; g = cairo.LinearGradient(0, 0, 0, s.H); g.add_color_stop_rgb(0, .05, .12, .24); g.add_color_stop_rgb(1, .22, .46, .60); c.set_source(g); c.paint(); sol = s.H-86; c.set_source_rgb(.16, .33, .47); c.move_to(0, sol); [c.line_to(x, sol-120-70*math.sin(x*.011+1)-36*math.sin(x*.027)) for x in range(0, s.W+20, 20)]; c.line_to(s.W, sol); c.fill(); c.set_source_rgb(.92, .97, 1); c.rectangle(0, sol, s.W, 90); c.fill()
        for x, y, r, v, a, _ in s.b:
            if r == 0: cristal(c, x, y, 17, a, (1, .86, .4)); continue
            c.save(); c.translate(x, y); c.rotate(a); [c.line_to(math.cos(i*math.pi/3+.2)*r*(1+.18*(i % 2)), math.sin(i*math.pi/3+.2)*r*(1+.18*(i % 2))) for i in range(6)]; c.close_path(); c.set_source_rgb(.56, .84, .95); c.fill_preserve(); c.set_source_rgb(.86, .98, 1); c.set_line_width(3); c.stroke(); c.move_to(-r*.4, -r*.3); c.line_to(r*.1, r*.35); c.set_source_rgba(1, 1, 1, .6); c.stroke(); c.restore()
        c.set_source_rgb(.85, .97, 1)
        for e in s.ecl: c.arc(e[0], e[1], 4, 0, 7); c.fill()
        if s.inv == 0 or int(s.inv*12) % 2:
            c.save(); c.translate(s.x, sol-s.y); c.scale(s.dx, 1); c.rotate(math.sin(s.t0*14)*.08 if abs(s.vx) > 40 else 0)
            for x, y, w, h, k in ((-10, -3, 11, 5, (1, .66, .24)), (10, -3, 11, 5, (1, .66, .24)), (0, -32, 25, 31, (.13, .33, .52)), (4, -28, 18, 25, (.95, .98, 1)), (2, -64, 20, 18, (.13, .33, .52)), (8, -61, 13, 12, (.95, .98, 1)), (5, -65, 2.6, 3.3, (.05, .12, .2)), (14, -65, 2.6, 3.3, (.05, .12, .2))): c.save(); c.translate(x, y); c.scale(w, h); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*k); c.fill()
            c.set_source_rgb(1, .66, .24); c.move_to(9, -60); c.line_to(24, -57); c.line_to(9, -54); c.fill(); c.set_source_rgb(.36, .88, .97); c.set_line_width(7); c.move_to(-14, -48); c.line_to(18, -48); c.stroke(); c.restore()
        ecrit(c, f'{int(s.pts)} points', 26, 44, 24, centre=False)
        for i in range(max(0, s.vies)): c.set_source_rgb(1, .45, .5); x = s.W-40-i*36; c.arc(x-6, 32, 7.5, 0, 7); c.arc(x+6, 32, 7.5, 0, 7); c.fill(); c.move_to(x-13, 35); c.line_to(x+13, 35); c.line_to(x, 51); c.fill()
        if s.etat == 'titre': s.voile(c, s.NOM, 'Flèches pour courir, espace pour sauter', 'Évite les blocs, attrape les cristaux dorés', 'Espace pour commencer', f"Record : {records().get('avalanche', 0)}")
        elif s.etat == 'pause': s.voile(c, 'Pause', 'P pour reprendre')
        elif s.etat == 'fin': s.voile(c, 'Enseveli !', f'{int(s.pts)} points', f'Record : {s.rec}', 'Espace pour rejouer')
class Choix(Gtk.Window):
    def __init__(s):
        super().__init__(title='Jeux de glace', default_width=560, border_width=26, icon_name='applications-games', window_position=Gtk.WindowPosition.CENTER); b = Gtk.Box(orientation=1, spacing=8); l = Gtk.Label(); l.set_markup('<span size="xx-large" weight="bold">Jeux de glace</span>'); b.add(l)
        for t, d, cmd in (('Descente givrée', 'Ski entre les sapins', ['givre-descente']), ('Hockey sur glace', "Seul contre l'ordinateur, ou à deux", ['givre-jeux', 'hockey']), ('Casse-glace', 'Brise tous les blocs, attrape les bonus', ['givre-jeux', 'casse']), ('Mémoire de glace', 'Retrouve les douze paires', ['givre-jeux', 'memoire']), ('Serpent de glace', 'Avale les flocons sans te mordre', ['givre-jeux', 'serpent']), ('Quatre glaçons', "Aligne quatre pièces, seul ou à deux", ['givre-jeux', 'quatre']), ('Labyrinthe de glace', 'Trouve la sortie avant le gel', ['givre-jeux', 'labyrinthe']), ('Avalanche', 'Évite les blocs qui tombent', ['givre-jeux', 'avalanche']), ('Tous les jeux', 'Ouvre la Ludothèque', ['givre-ludo'])):
            k = Gtk.Button(); k.add(Gtk.Label(use_markup=True, xalign=0, label=f'<b>{t}</b>\n<small>{d}</small>', margin=8)); k.connect('clicked', lambda _, c: R.lancer(*c), cmd); b.add(k)
        s.add(b); s.connect('destroy', Gtk.main_quit); s.show_all()
if __name__ == '__main__': GLib.set_prgname('givre-jeux'); Gdk.set_program_class('givre-jeux'); {'hockey': Hockey, 'casse': Casse, 'memoire': Memoire, 'serpent': Serpent, 'quatre': Quatre, 'labyrinthe': Labyrinthe, 'avalanche': Avalanche}.get((sys.argv[1:] or [''])[0], Choix)(); Gtk.main()
