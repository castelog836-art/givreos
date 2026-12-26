#!/usr/bin/python3
"""Flocon, le manchot qui vit sur le bureau. Clic : il saute. Glisser : on le porte. Clic droit : menu."""
import math, random, sys, time; sys.path.insert(0, '/usr/lib/givre')
import gi; gi.require_version('Gtk', '3.0')
import cairo
from gi.repository import Gtk, Gdk, GLib
import reglages as R
L, H = 230, 190; SOL = 172
DITS = ('Coucou !', 'Il fait bon ici.', 'Tu as pensé à enregistrer ?', 'Une petite pause ?', 'Brrr... parfait.', "J'ai vu un poisson !", 'Je surveille ton bureau.', 'Bois un peu d\'eau !')
class Manchot(Gtk.Window):
    def __init__(s):
        super().__init__(type=Gtk.WindowType.POPUP, title='Flocon'); v = s.get_screen().get_rgba_visual(); s.compo = bool(v and s.get_screen().is_composited()); v and s.set_visual(v); s.set_app_paintable(True); s.set_default_size(L, H); s.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.POINTER_MOTION_MASK)
        s.zone(); s.x = s.g[0]+s.g[2]*random.uniform(.2, .7); s.y = s.bas-400; s.vx = s.vy = 0; s.d = 1; s.e = 'tombe'; s.fin = 0; s.t = 0; s.dit = ''; s.dq = 0; s.main = None; s.bouge = False; s.last = time.monotonic()
        s.connect('draw', s.dessin); s.connect('button-press-event', s.appuie); s.connect('button-release-event', s.lache); s.connect('motion-notify-event', s.porte); s.connect('destroy', Gtk.main_quit); s.realize(); s.forme(); s.move(int(s.x-L/2), int(s.y-SOL)); s.show_all(); GLib.timeout_add(50, s.pas)
    def zone(s):
        d = Gdk.Display.get_default(); m = d.get_primary_monitor() or d.get_monitor(0); w = m.get_workarea(); s.g = (w.x, w.y, w.width, w.height); s.bas = w.y+w.height
    def etat(s, e, d): s.e = e; s.fin = s.t+d
    def parle(s, t, d=4): s.dit = t; s.dq = s.t+d
    def pas(s):
        n = time.monotonic(); dt = min(n-s.last, .1); s.last = n; s.t += dt
        if int(s.t*2) % 20 == 0: s.zone()
        if s.main: pass
        elif s.y < s.bas or s.vy < 0:
            s.vy += 1500*dt; s.y += s.vy*dt; s.x += s.vx*dt; s.e = 'tombe'
            if s.y >= s.bas: s.y = s.bas; s.vy = 0; s.etat('assis' if s.vx == 0 else 'arret', 1.2); s.vx = 0
        else:
            s.y = s.bas
            if s.e in ('marche', 'glisse'):
                s.x += s.d*(46 if s.e == 'marche' else 170)*dt
                if s.x < s.g[0]+50: s.d = 1
                if s.x > s.g[0]+s.g[2]-50: s.d = -1
            if s.t > s.fin:
                r = random.random(); s.d = random.choice((-1, 1)) if r < .5 else s.d
                if r < .48: s.etat('marche', random.uniform(3, 9))
                elif r < .62: s.etat('glisse', random.uniform(1, 2.2))
                elif r < .85: s.etat('arret', random.uniform(2, 6))
                elif r < .93: s.etat('dort', random.uniform(12, 30))
                else: s.etat('arret', 5); s.parle(random.choice(DITS))
        if s.t > s.dq: s.dit = ''
        s.x = max(s.g[0]+40, min(s.g[0]+s.g[2]-40, s.x)); s.move(int(s.x-L/2), int(s.y-SOL)); s.forme(); s.queue_draw(); return True
    def forme(s):
        f = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, H); s.peint(cairo.Context(f)); s.img = f; r = Gdk.cairo_region_create_from_surface(f); w = s.get_window()
        if w: w.input_shape_combine_region(r, 0, 0); s.compo or w.shape_combine_region(r, 0, 0)
    def dessin(s, w, c): c.set_operator(cairo.OPERATOR_SOURCE); c.set_source_surface(s.img); c.paint(); return True
    def peint(s, c):
        t = s.t; m = s.e == 'marche'; bal = math.sin(t*9)*.10 if m else 0; dort = s.e == 'dort'; air = s.e == 'tombe'
        c.save(); c.translate(L/2, SOL); c.scale(s.d, 1)
        if s.e == 'glisse': c.translate(-34, -22); c.rotate(math.pi/2*.94); c.translate(0, 34)
        c.rotate(bal); re = 1+.02*math.sin(t*(1.6 if dort else 3))
        for q in (-1, 1): h = max(0, math.sin(t*9+(q > 0)*math.pi))*7 if m else 0; c.save(); c.translate(q*13, -3-h); c.scale(13, 6); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(1, .66, .24); c.fill()
        c.scale(1/re, re); a = (-1.1+.5*math.sin(t*22)) if air or s.main else (.25*math.sin(t*9) if m else .05)
        for q in (-1, 1): c.save(); c.translate(q*27, -58); c.rotate(-q*(.28-a)); c.scale(8, 25); c.arc(0, .8, 1, 0, 7); c.restore(); c.set_source_rgb(.09, .24, .40); c.fill()
        def ov(x, y, w, h, *k): c.save(); c.translate(x, y); c.scale(w, h); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*k); c.fill()
        ov(0, -45, 33, 42, .13, .33, .52); ov(4, -39, 24, 34, .95, .98, 1); ov(2, -90, 26, 24, .13, .33, .52); ov(9, -86, 17, 16, .95, .98, 1)
        cl = dort or (t % 4.2) < .14
        for x in (4, 17):
            if cl: c.set_source_rgb(.05, .12, .2); c.set_line_width(2.4); c.arc(x, -91, 3.5, .2, math.pi-.2); c.stroke()
            else: ov(x, -91, 3.3, 4.2, .05, .12, .2); ov(x+1.1, -92.5, 1.2, 1.2, 1, 1, 1)
        c.set_source_rgb(1, .66, .24); c.move_to(6, -85); c.line_to(26, -81); c.line_to(6, -77); c.close_path(); c.fill()
        c.set_source_rgb(.36, .88, .97); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-20, -69); c.curve_to(-8, -61, 12, -61, 23, -69); c.stroke(); c.move_to(-15, -65); c.line_to(-22, -46+3*math.sin(t*5)); c.stroke(); c.restore()
        c.select_font_face('Inter', 0, 1); c.set_font_size(14)
        if dort and not s.dit:
            for i in range(3): k = (t*.45+i/3) % 1; c.set_source_rgb(.62, .92, 1); c.set_font_size(11+k*9); c.move_to(L/2+s.d*18+k*24, 74-k*38); c.show_text('z')
        if s.dit:
            c.set_font_size(13); e = c.text_extents(s.dit); w = min(L-6, e.width+22); x = (L-w)/2; r = 11
            for u, v, k in ((x+w-r, 5+r, -1), (x+w-r, 33-r, 0), (x+r, 33-r, 1), (x+r, 5+r, 2)): c.arc(u, v, r, k*math.pi/2, (k+1)*math.pi/2)
            c.close_path(); c.set_source_rgb(.95, .98, 1); c.fill(); c.move_to(L/2-7, 32); c.line_to(L/2+7, 32); c.line_to(L/2+3, 43); c.fill(); c.set_source_rgb(.06, .15, .25); c.move_to(x+(w-e.width)/2-e.x_bearing, 24); c.show_text(s.dit)
    def appuie(s, _, e):
        if e.button == 3: s.menu(e); return True
        s.main = (e.x_root-s.x, e.y_root-s.y); s.dep = (e.x_root, e.y_root); s.bouge = False; s.hist = [(s.t, e.x_root)]; return True
    def porte(s, _, e):
        if s.main:
            if math.hypot(e.x_root-s.dep[0], e.y_root-s.dep[1]) > 6: s.bouge = True
            if s.bouge: s.x = e.x_root-s.main[0]; s.y = min(s.bas, e.y_root-s.main[1]); s.hist = (s.hist+[(s.t, e.x_root)])[-4:]
        return True
    def lache(s, _, e):
        if not s.main: return True
        s.main = None
        if s.bouge: a, b = s.hist[0], s.hist[-1]; s.vx = max(-600, min(600, (b[1]-a[1])/max(.05, b[0]-a[0]))); s.vy = 0
        else: s.vy = -430; s.vx = s.d*50; s.parle(random.choice(DITS), 3)
        return True
    def menu(s, e):
        s.mn = Gtk.Menu()
        for t, f in (("Quelle heure est-il ?", lambda: s.parle(time.strftime('Il est %H:%M'), 5)), ('Dors un peu', lambda: s.etat('dort', 120)), ('Glisse !', lambda: s.etat('glisse', 3)), ('Au revoir', lambda: R.manchot(False))): i = Gtk.MenuItem(label=t); i.connect('activate', lambda _, f: f(), f); s.mn.append(i)
        s.mn.show_all(); s.mn.popup_at_pointer(e)
if __name__ == '__main__': GLib.set_prgname('givre-manchot'); Manchot(); Gtk.main()
