#!/usr/bin/python3
"""Descente givree : esquive les sapins et les rochers, attrape les flocons."""
import json, math, os, random, sys
sys.path.insert(0, '/usr/lib/givre')
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib
import reglages as R
W, H = 640, 760; REC = os.path.expanduser('~/.config/givre/descente.json')
class Jeu(Gtk.Window):
    def __init__(s):
        super().__init__(title='Descente givrée', default_width=W, default_height=H, icon_name='applications-games')
        s.a = Gtk.DrawingArea(can_focus=True); s.add(s.a); s.a.connect('draw', s.dessin); s.t = set(); s.connect('key-press-event', s.bas); s.connect('key-release-event', lambda _, e: s.t.discard(Gdk.keyval_name(e.keyval))); s.connect('focus-out-event', lambda *_: s.t.clear()); s.connect('destroy', Gtk.main_quit)
        try: s.rec = int(json.load(open(REC))['record'])
        except Exception: s.rec = 0
        s.etat = 'titre'; s.neuf(); s.last = GLib.get_monotonic_time(); GLib.timeout_add(16, s.pas); s.show_all()
    def neuf(s): s.x, s.vx, s.v, s.d, s.fl, s.vies, s.inv, s.obs, s.tr, s.proch, s.secousse = W/2, 0, 230, 0, 0, 3, 0, [], [], 0, 0
    def bas(s, _, e):
        k = Gdk.keyval_name(e.keyval); s.t.add(k)
        if k in ('space', 'Return') and s.etat != 'jeu':
            if s.etat != 'pause': s.neuf()
            s.etat = 'jeu'
        elif k in ('p', 'P', 'Escape') and s.etat in ('jeu', 'pause'): s.etat = 'pause' if s.etat == 'jeu' else 'jeu'
    def pas(s):
        n = GLib.get_monotonic_time(); dt = min((n-s.last)/1e6, .05); s.last = n
        if s.etat == 'jeu':
            dr = bool(s.t & {'Right', 'd', 'D'})-bool(s.t & {'Left', 'a', 'A', 'q', 'Q'}); s.vx += (dr*430-s.vx)*min(1, dt*6); s.x = max(26, min(W-26, s.x+s.vx*dt)); s.v = min(620, s.v+dt*7+(120*dt if s.t & {'Down', 's', 'S'} else 0)); s.d += s.v*dt; s.inv = max(0, s.inv-dt); s.secousse = max(0, s.secousse-dt); s.tr.append((s.x, s.d)); s.tr = s.tr[-70:]
            while s.proch < s.d+H+80:
                dens = max(46, 112-s.d/420); s.proch += dens*random.uniform(.6, 1.2); g = random.random(); s.obs.append([random.uniform(20, W-20), s.proch, 'flocon' if g < .27 else 'coeur' if g < .28 else 'roc' if g < .46 else 'sapin', random.uniform(.8, 1.3)])
            garde = []
            for o in s.obs:
                y = o[1]-s.d; r = {'sapin': 15, 'roc': 17, 'flocon': 24, 'coeur': 24}[o[2]]*(o[3] if o[2] in ('sapin', 'roc') else 1)
                if y < -70: continue
                if abs(y-170) < r+5 and abs(o[0]-s.x) < r+8:
                    if o[2] == 'flocon': s.fl += 1; R.jouer('flocon'); continue
                    if o[2] == 'coeur': s.vies = min(5, s.vies+1); R.jouer('complete'); continue
                    if s.inv <= 0:
                        s.vies -= 1; s.inv = 1.8; s.v = max(200, s.v*.6); s.secousse = .3; R.jouer('dialog-error')
                        if s.vies <= 0:
                            s.etat = 'fin'; p = s.points(); s.nouv = p > s.rec; s.rec = max(p, s.rec); os.makedirs(os.path.dirname(REC), exist_ok=True); json.dump({'record': s.rec}, open(REC, 'w'))
                garde.append(o)
            s.obs = garde
        s.a.queue_draw(); return True
    def points(s): return int(s.d/10)+s.fl*25
    def dessin(s, w, c):
        aw, ah = w.get_allocated_width(), w.get_allocated_height(); k = min(aw/W, ah/H); c.set_source_rgb(.03, .08, .15); c.paint(); c.translate((aw-W*k)/2, (ah-H*k)/2); c.scale(k, k); c.rectangle(0, 0, W, H); c.clip()
        if s.secousse: c.translate(random.uniform(-6, 6), random.uniform(-6, 6))
        c.set_source_rgb(.88, .95, .985); c.paint(); c.set_line_width(2); c.set_source_rgba(.45, .66, .80, .20)
        for i in range(-1, 14): y = i*70-(s.d*1.0 % 70); c.move_to(0, y); c.curve_to(W*.3, y+22, W*.6, y-18, W, y+12); c.stroke()
        c.set_source_rgba(.42, .62, .78, .55); c.set_line_width(4)
        for dx in (-6, 6):
            for i, (x, d) in enumerate(s.tr): (c.move_to if i == 0 else c.line_to)(x+dx, 184+d-s.d)
            c.stroke()
        for x, d, t, q in sorted(s.obs, key=lambda o: o[1]):
            y = d-s.d; c.save(); c.translate(x, y)
            if t == 'sapin':
                c.scale(q, q); c.set_source_rgba(.2, .4, .55, .22); c.save(); c.scale(1, .35); c.arc(6, 34, 24, 0, 7); c.restore(); c.fill(); c.set_source_rgb(.36, .25, .20); c.rectangle(-4, 0, 8, 14); c.fill()
                for i, (l, b) in enumerate(((24, 2), (19, -14), (13, -29))):
                    c.set_source_rgb(.08+.03*i, .32+.05*i, .36+.04*i); c.move_to(-l, b); c.line_to(l, b); c.line_to(0, b-25); c.fill(); c.set_source_rgb(.96, .99, 1); c.move_to(0, b-25); c.line_to(-l*.45, b-13); c.line_to(l*.2, b-15); c.fill()
            elif t == 'roc': c.scale(q, q); c.set_source_rgb(.36, .45, .55); c.move_to(-22, 10); c.line_to(-14, -10); c.line_to(2, -17); c.line_to(18, -7); c.line_to(23, 10); c.fill(); c.set_source_rgb(1, 1, 1); c.move_to(-14, -10); c.line_to(2, -17); c.line_to(18, -7); c.line_to(5, -7); c.line_to(-3, -3); c.fill()
            elif t == 'coeur': c.set_source_rgb(.95, .32, .42); c.move_to(0, 14); c.curve_to(-28, -6, -12, -22, 0, -8); c.curve_to(12, -22, 28, -6, 0, 14); c.fill()
            else:
                c.rotate(s.d/260+x); c.set_source_rgb(.10, .52, .78); c.set_line_width(3)
                for _ in range(6): c.move_to(0, 0); c.line_to(0, -15); c.move_to(-4, -13); c.line_to(0, -8); c.line_to(4, -13); c.rotate(math.pi/3)
                c.stroke()
            c.restore()
        if s.inv <= 0 or int(s.inv*10) % 2:
            c.save(); c.translate(s.x, 170); c.rotate(-s.vx/900); c.set_line_width(5); c.set_line_cap(1); c.set_source_rgb(.10, .20, .33)
            for dx in (-7, 7): c.move_to(dx, -20); c.line_to(dx, 24); c.stroke()
            c.set_source_rgb(.85, .25, .33); c.arc(0, -4, 12, 0, 7); c.fill(); c.set_source_rgb(.13, .45, .72); c.arc(0, -17, 9, 0, 7); c.fill(); c.set_source_rgb(1, .82, .48); c.rectangle(-9, -16, 18, 4); c.fill(); c.restore()
        c.select_font_face('Inter', 0, 1); c.set_source_rgba(.03, .09, .17, .82); c.rectangle(0, 0, W, 48); c.fill(); c.set_source_rgb(.92, .97, 1); c.set_font_size(19); c.move_to(16, 31); c.show_text(f'{s.points()} points'); c.move_to(230, 31); c.show_text(f'Flocons : {s.fl}'); c.move_to(W-172, 31); c.show_text('Vies : ' + '♥ '*max(0, s.vies))
        if s.etat != 'jeu':
            c.set_source_rgba(.03, .09, .17, .80); c.rectangle(0, 48, W, H); c.fill(); L = {'titre': ('Descente givrée', ('Flèches gauche et droite pour tourner, bas pour accélérer', 'Attrape les flocons, évite les sapins et les rochers', '', 'Espace pour commencer')), 'pause': ('Pause', ('Espace pour reprendre',)), 'fin': ('Nouveau record !' if getattr(s, 'nouv', 0) else 'Chute !', (f'{s.points()} points, {s.fl} flocons', f'Record : {s.rec}', '', 'Espace pour rejouer'))}[s.etat]
            for t, z, y, col in ((L[0], 50, 320, (.55, .91, .98)), *((l, 20, 380+i*34, (.92, .97, 1)) for i, l in enumerate(L[1]))): c.set_font_size(z); c.set_source_rgb(*col); e = c.text_extents(t); c.move_to((W-e.width)/2-e.x_bearing, y); c.show_text(t)
if __name__ == '__main__': GLib.set_prgname('givre-descente'); Jeu(); Gtk.main()
