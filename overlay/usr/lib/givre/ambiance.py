#!/usr/bin/python3
"""Ambiance : melange de sons naturels, musiques et minuteur de concentration."""
import glob, json, os, socket, subprocess, sys; sys.path.insert(0, '/usr/lib/givre')
import centre as C, reglages as R
from centre import Gtk, Gdk, GLib, boite, texte, icone, carte
D = '/usr/share/sounds/givre/'
S = (('pluie', 'Pluie', 'weather-showers'), ('vent', 'Vent', 'weather-windy'), ('feu', 'Feu de bois', 'weather-clear'), ('vagues', 'Vagues', 'weather-fog'), ('blizzard', 'Blizzard', 'weather-snow'), ('ruisseau', 'Ruisseau', 'weather-overcast'), ('grillons', "Nuit d'été", 'weather-moon'), ('bruit-brun', 'Bruit brun', 'audio-volume-low'))
class Lecteur:
    def __init__(s, nom, fichiers): s.sock = f"{os.environ.get('XDG_RUNTIME_DIR', '/tmp')}/givre-{nom}.sock"; s.f = fichiers; s.p = None
    def volume(s, v):
        if v <= 0: return s.stop()
        if not s.p or s.p.poll() is not None:
            s.p = subprocess.Popen(['mpv', '--no-config', '--no-video', '--no-terminal', '--loop-playlist=inf', '--gapless-audio=yes', f'--volume={v}', f'--input-ipc-server={s.sock}', '--', *s.f], stdin=subprocess.DEVNULL); return
        try:
            with socket.socket(socket.AF_UNIX) as k: k.settimeout(.3); k.connect(s.sock); k.sendall(json.dumps({'command': ['set_property', 'volume', v]}).encode()+b'\n')
        except OSError: pass
    def stop(s):
        if s.p: s.p.terminate(); s.p = None
class Ambiance(Gtk.Window):
    def __init__(s):
        super().__init__(title='Ambiance', default_width=640, default_height=640, icon_name='audio-headphones'); p = Gtk.CssProvider(); p.load_from_data(C.CSS+b'.temps { font-size: 46px; font-weight: 800; }'); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p, 600); s.l = []
        b = boite(True, 12, border_width=26); b.pack_start(texte('Ambiance', 'titre'), False, False, 0); b.pack_start(texte('Mélange les sons pour te concentrer, lire ou dormir.', 'sous'), False, False, 0); g = Gtk.Grid(column_spacing=18, row_spacing=8, column_homogeneous=True)
        for i, (n, t, ic) in enumerate(S): h = s.reglette(Lecteur(n, [D+f'ambiance/{n}.flac']), t, ic); g.attach(h, i % 2, i//2, 1, 1)
        b.pack_start(g, False, False, 0); b.pack_start(s.reglette(Lecteur('musique', sorted(glob.glob(D+'musiques/*.flac'))), 'Musique : Paysages de givre', 'multimedia-audio-player'), False, False, 6)
        s.reste, s.tourne, s.pause = 1500, False, False; s.h = texte('25:00', 'temps'); s.e = texte('Concentration', 'sous'); x = boite(True, 0, valign=Gtk.Align.CENTER); x.pack_start(s.h, False, False, 0); x.pack_start(s.e, False, False, 0); c = carte(x); s.k = Gtk.Button(label='Démarrer', valign=Gtk.Align.CENTER, width_request=110); s.k.connect('clicked', s.bouton); z = Gtk.Button(label='Remettre à zéro', valign=Gtk.Align.CENTER); z.connect('clicked', s.zero); c.pack_end(s.k, False, False, 0); c.pack_end(z, False, False, 0); b.pack_start(texte('Minuteur 25 / 5', 'titre'), False, False, 6); b.pack_start(c, False, False, 0)
        d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(b); s.add(d); s.connect('destroy', s.fin); GLib.timeout_add_seconds(1, s.tic); s.show_all()
    def reglette(s, l, t, ic):
        s.l.append(l); h = boite(False, 10); h.pack_start(icone(ic, 30), False, False, 0); v = boite(True, 0); v.pack_start(texte(t), False, False, 0); r = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 5); r.set_draw_value(False); r.connect('value-changed', lambda w: l.volume(w.get_value())); v.pack_start(r, False, False, 0); h.pack_start(v, True, True, 0); return h
    def bouton(s, k): s.tourne = not s.tourne; k.set_label('Pause' if s.tourne else 'Reprendre')
    def zero(s, *_): s.tourne = s.pause = False; s.reste = 1500; s.k.set_label('Démarrer'); s.affiche()
    def affiche(s): s.h.set_text(f'{s.reste//60:02d}:{s.reste%60:02d}'); s.e.set_text('Pause' if s.pause else 'Concentration')
    def tic(s):
        if s.tourne:
            s.reste -= 1
            if s.reste <= 0: s.pause = not s.pause; s.reste = 300 if s.pause else 1500; R.jouer('complete'); R.lancer('notify-send', '-i', 'givre', 'Ambiance', 'Fais une pause de 5 minutes.' if s.pause else "C'est reparti pour 25 minutes.")
            s.affiche()
        return True
    def fin(s, *_): [l.stop() for l in s.l]; Gtk.main_quit()
if __name__ == '__main__': GLib.set_prgname('givre-ambiance'); Ambiance(); Gtk.main()
