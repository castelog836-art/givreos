#!/usr/bin/python3
"""GivreOS 6 : studio.py jeux | film | voix [--selection] | outils"""
import json, os, random, re, shutil, signal, subprocess, sys, tempfile, time; sys.path.insert(0, '/usr/lib/givre')
import centre as C, reglages as R
from centre import Gtk, Gdk, GLib, Pango, boite, texte, icone, carte
from outils import style, bouton, dire, nu
from gi.repository import Gio
class Ludo(Gtk.Window):
    F = os.path.expanduser('~/.config/givre/jeux-joues.json')
    def __init__(s):
        super().__init__(title='Ludothèque', default_width=980, default_height=680, icon_name='applications-games'); style(b'.jeu { padding: 14px 10px; border-radius: 14px; }')
        try: s.vu = json.load(open(s.F))
        except (OSError, ValueError): s.vu = {}
        s.jeux = [a for a in Gio.AppInfo.get_all() if a.should_show() and 'Game' in (a.get_categories() or '').split(';') and a.get_id() != 'givre-ludo.desktop']; b = boite(True, 14, border_width=24); h = boite(False, 10); h.pack_start(texte('Ludothèque', 'titre'), True, True, 0); s.q = Gtk.SearchEntry(placeholder_text='Chercher un jeu', valign=Gtk.Align.CENTER); s.q.connect('search-changed', lambda *_: s.f.invalidate_filter())
        h.pack_end(bouton('Au hasard', lambda: s.jeux and s.joue(random.choice(s.jeux))), False, False, 0); h.pack_end(s.q, False, False, 0); b.pack_start(h, False, False, 0); s.info = texte(f'{len(s.jeux)} jeux installés. Les derniers joués sont en tête.', 'sous'); b.pack_start(s.info, False, False, 0)
        s.f = Gtk.FlowBox(homogeneous=True, column_spacing=8, row_spacing=8, max_children_per_line=6, min_children_per_line=3, selection_mode=Gtk.SelectionMode.NONE, valign=Gtk.Align.START); s.f.set_filter_func(lambda w: nu(s.q.get_text()) in w.nom)
        for a in sorted(s.jeux, key=lambda a: (-s.vu.get(a.get_id(), 0), nu(a.get_display_name()))):
            x = boite(True, 8); g = a.get_icon(); i = Gtk.Image.new_from_gicon(g, Gtk.IconSize.DIALOG) if g else icone('applications-games', 64); i.set_pixel_size(64); x.pack_start(i, False, False, 0)
            for t, k, n in ((a.get_display_name(), None, 1), (a.get_description() or '', 'sous', 2)): l = texte(t, *([k] if k else []), halign=Gtk.Align.CENTER); l.set_justify(Gtk.Justification.CENTER); l.set_max_width_chars(18); l.set_lines(n); l.set_ellipsize(Pango.EllipsizeMode.END); x.pack_start(l, False, False, 0)
            k = Gtk.Button(relief=Gtk.ReliefStyle.NONE, tooltip_text=a.get_description()); k.get_style_context().add_class('jeu'); k.add(x); k.connect('clicked', lambda _, a: s.joue(a), a); c = Gtk.FlowBoxChild(can_focus=False); c.add(k); c.nom = nu(a.get_display_name() + ' ' + (a.get_description() or '')); s.f.add(c)
        d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(s.f); b.pack_start(d, True, True, 0); s.add(b); s.connect('destroy', Gtk.main_quit); s.show_all()
    def joue(s, a):
        s.vu[a.get_id()] = int(time.time())
        try: os.makedirs(os.path.dirname(s.F), exist_ok=True); json.dump(s.vu, open(s.F, 'w'))
        except OSError: pass
        try: a.launch([], Gdk.Display.get_default().get_app_launch_context()); s.info.set_text(f'{a.get_display_name()} se lance...')
        except GLib.Error as e: dire(s, "Ce jeu n'a pas pu se lancer.", e.message)
class Film(Gtk.Window):
    def __init__(s):
        super().__init__(title="Enregistreur d'écran", default_width=560, resizable=False, icon_name='media-record', window_position=Gtk.WindowPosition.CENTER); style(b'.temps { font-size: 46px; font-weight: 800; font-feature-settings: "tnum"; }'); s.p = None; b = boite(True, 14, border_width=26); b.pack_start(texte("Enregistreur d'écran", 'titre'), False, False, 0); s.t = texte('00:00', 'temps', halign=Gtk.Align.CENTER); b.pack_start(s.t, False, False, 0)
        def ch(t, l): c = Gtk.ComboBoxText(valign=Gtk.Align.CENTER); [c.append(k, v) for k, v in l]; c.set_active(0); x = carte(texte(t)); x.pack_end(c, False, False, 0); b.pack_start(x, False, False, 0); return c
        s.zone = ch('Image', (('tout', "Tout l'écran"), ('zone', 'Une zone à dessiner'))); s.son = ch('Son', (('pc', "Son de l'ordinateur"), ('micro', 'Microphone'), ('deux', 'Les deux'), ('non', 'Aucun'))); s.ips = ch('Fluidité', (('30', '30 images par seconde'), ('60', '60 images par seconde'), ('15', '15 images par seconde')))
        s.k = bouton('Enregistrer', s.bascule); s.k.get_style_context().add_class('suggested-action'); b.pack_start(s.k, False, False, 0); s.i = texte("La fenêtre se réduit pendant l'enregistrement. Rouvre-la depuis la barre pour arrêter.", 'sous'); b.pack_start(s.i, False, False, 0); s.voir = bouton('Voir la vidéo', lambda: R.lancer('xdg-open', s.f)); s.voir.set_no_show_all(True); b.pack_start(s.voir, False, False, 0); s.add(b); s.connect('destroy', s.fin); s.show_all()
    def fin(s, *_):
        if s.p and s.p.poll() is None: s.p.send_signal(signal.SIGINT); s.p.wait(15)
        Gtk.main_quit()
    def bascule(s):
        if s.p: s.k.set_sensitive(False); s.p.send_signal(signal.SIGINT); return
        e = Gdk.Screen.get_default(); x, y, w, h = 0, 0, e.get_width(), e.get_height()
        if s.zone.get_active_id() == 'zone':
            z = re.match(r'(\d+) (\d+) (\d+) (\d+)', R.run('slop', '-f', '%x %y %w %h'))
            if not z: s.i.set_text('Aucune zone choisie.'); return
            x, y, w, h = map(int, z.groups())
        w -= w % 2; h -= h % 2
        if w < 32 or h < 32: s.i.set_text('Cette zone est trop petite.'); return
        s.n = 3; s.k.set_sensitive(False)
        def compte():
            if s.n: s.t.set_text(str(s.n)); s.n -= 1; return True
            s.iconify(); GLib.timeout_add(400, s.go, x, y, w, h); return False
        compte(); GLib.timeout_add(1000, compte)
    def go(s, x, y, w, h):
        d = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_VIDEOS) or os.path.expanduser('~'); os.makedirs(d, exist_ok=True); s.f = f'{d}/{time.strftime("ecran-%Y-%m-%d-%Hh%Mm%S")}.mp4'; k = s.son.get_active_id(); src = {'pc': ['@DEFAULT_MONITOR@'], 'micro': ['@DEFAULT_SOURCE@'], 'deux': ['@DEFAULT_MONITOR@', '@DEFAULT_SOURCE@'], 'non': []}[k]
        c = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-thread_queue_size', '512', '-f', 'x11grab', '-framerate', s.ips.get_active_id(), '-video_size', f'{w}x{h}', '-i', f"{os.environ.get('DISPLAY', ':0')}+{x},{y}"]
        for q in src: c += ['-thread_queue_size', '1024', '-f', 'pulse', '-i', q]
        if len(src) == 2: c += ['-filter_complex', '[1:a][2:a]amix=inputs=2:duration=longest[a]', '-map', '0:v', '-map', '[a]']
        c += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p'] + (['-c:a', 'aac', '-b:a', '160k'] if src else []) + ['-movflags', '+faststart', s.f]; s.err = tempfile.TemporaryFile('w+'); s.p = subprocess.Popen(c, stderr=s.err, start_new_session=True); s.t0 = time.time(); s.k.set_label('Arrêter'); s.k.set_sensitive(True); s.voir.hide(); GLib.timeout_add(250, s.tic); return False
    def tic(s):
        if s.p.poll() is None: n = int(time.time()-s.t0); s.t.set_text(f'{n//60:02d}:{n % 60:02d}'); return True
        s.err.seek(0); e = s.err.read().strip().splitlines(); ok = os.path.exists(s.f) and os.path.getsize(s.f) > 1000; s.p = None; s.k.set_label('Enregistrer'); s.k.set_sensitive(True); s.deiconify(); s.present()
        s.i.set_text(f'Vidéo enregistrée : {s.f}' if ok else "L'enregistrement a échoué. " + ('Essaie avec « Aucun » son.' if s.son.get_active_id() != 'non' else (e or [''])[-1][:160])); s.voir.set_visible(ok); return False
UNITES = {'Longueur': {'mètre': 1, 'kilomètre': 1000, 'centimètre': .01, 'millimètre': .001, 'mile': 1609.344, 'yard': .9144, 'pied': .3048, 'pouce': .0254}, 'Masse': {'kilogramme': 1, 'gramme': .001, 'tonne': 1000, 'livre (lb)': .45359237, 'once': .028349523125},
    'Volume': {'litre': 1, 'millilitre': .001, 'centilitre': .01, 'mètre cube': 1000, 'gallon US': 3.785411784, 'tasse US': .2365882365}, 'Vitesse': {'km/h': 1/3.6, 'm/s': 1, 'mph': .44704, 'nœud': 1852/3600}, 'Surface': {'mètre carré': 1, 'kilomètre carré': 1e6, 'hectare': 1e4, 'are': 100, 'pied carré': .09290304, 'acre': 4046.8564224},
    'Données': {'octet': 1, 'Ko': 1e3, 'Mo': 1e6, 'Go': 1e9, 'To': 1e12, 'Kio': 1024, 'Mio': 2**20, 'Gio': 2**30, 'Tio': 2**40}, 'Durée': {'seconde': 1, 'minute': 60, 'heure': 3600, 'jour': 86400, 'semaine': 604800}, 'Température': {'°C': None, '°F': None, 'K': None}}
def convertit(cat, x, a, b):
    if cat != 'Température': u = UNITES[cat]; return x*u[a]/u[b]
    c = {'°C': x, '°F': (x-32)/1.8, 'K': x-273.15}[a]; return {'°C': c, '°F': c*1.8+32, 'K': c+273.15}[b]
class Outils(Gtk.Window):
    def __init__(s):
        super().__init__(title='Boîte à outils', default_width=640, default_height=560, icon_name='applications-utilities', window_position=Gtk.WindowPosition.CENTER); style(b'.res { font-size: 34px; font-weight: 800; }'); p = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE); b = boite(True, 20, border_width=24); b.pack_start(Gtk.StackSwitcher(stack=p, halign=Gtk.Align.CENTER), False, False, 0); b.pack_start(p, True, True, 0); s.add(b)
        for n, t, w in (('u', 'Unités', s.unites()), ('q', 'Code QR', s.qr()), ('m', 'Mot de passe', s.mdp()), ('c', 'Couleurs', s.couleurs())): p.add_titled(w, n, t)
        s.connect('destroy', Gtk.main_quit); s.show_all(); s.majcat()
    def copie(s, t): c = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD); c.set_text(t, -1); c.store()
    def unites(s):
        b = boite(True, 14); s.uc = Gtk.ComboBoxText(); [s.uc.append(k, k) for k in UNITES]; s.uc.set_active(0); s.ux = Gtk.Entry(text='1'); s.ua, s.ub = Gtk.ComboBoxText(), Gtk.ComboBoxText(); s.ur = texte('', 'res', halign=Gtk.Align.CENTER); s.ur.set_selectable(True); s.ur.set_can_focus(False)
        h = boite(False, 10); [h.pack_start(w, True, True, 0) for w in (s.ux, s.ua, Gtk.Label(label='en'), s.ub)]; [b.pack_start(w, False, False, 0) for w in (s.uc, h, s.ur)]; b.pack_start(bouton('Inverser', s.inverse, halign=Gtk.Align.CENTER), False, False, 0); s.uc.connect('changed', lambda *_: s.majcat()); s.ux.connect('changed', lambda *_: s.majres()); [w.connect('changed', lambda *_: s.majres()) for w in (s.ua, s.ub)]; return b
    def inverse(s): a, c = s.ua.get_active(), s.ub.get_active(); s.ua.set_active(c); s.ub.set_active(a)
    def majcat(s):
        for i, w in enumerate((s.ua, s.ub)): w.remove_all(); [w.append(k, k) for k in UNITES[s.uc.get_active_id()]]; w.set_active(i)
    def majres(s):
        a, b = s.ua.get_active_id(), s.ub.get_active_id()
        if not a or not b or b not in UNITES[s.uc.get_active_id()] or a not in UNITES[s.uc.get_active_id()]: return
        try: r = convertit(s.uc.get_active_id(), float(s.ux.get_text().replace(',', '.').replace(' ', '')), a, b); s.ur.set_text(f'{r:.10g} {b}'.replace('.', ','))
        except ValueError: s.ur.set_text('Tape un nombre')
    def qr(s):
        b = boite(True, 12); s.qe = Gtk.Entry(placeholder_text='Lien, texte, numéro...'); s.qi = Gtk.Image(); s.qp = None; b.pack_start(s.qe, False, False, 0); b.pack_start(s.qi, True, True, 0); s.qk = bouton("Enregistrer l'image...", s.qsauve, halign=Gtk.Align.CENTER); s.qk.set_sensitive(False); b.pack_start(s.qk, False, False, 0); s.qe.connect('changed', lambda *_: s.qmaj()); return b
    def qmaj(s):
        from gi.repository import GdkPixbuf; t = s.qe.get_text(); s.qp = None
        if t:
            r = subprocess.run(['qrencode', '-t', 'PNG', '-s', '10', '-m', '3', '-l', 'M', '-o', '-'], input=t.encode(), capture_output=True)
            if r.returncode == 0: l = GdkPixbuf.PixbufLoader(); l.write(r.stdout); l.close(); s.qp = r.stdout; s.qi.set_from_pixbuf(l.get_pixbuf().scale_simple(300, 300, GdkPixbuf.InterpType.NEAREST))
        if not s.qp: s.qi.clear()
        s.qk.set_sensitive(bool(s.qp))
    def qsauve(s):
        d = Gtk.FileChooserDialog(title='Enregistrer le code QR', transient_for=s, action=Gtk.FileChooserAction.SAVE, do_overwrite_confirmation=True); d.add_buttons('Annuler', Gtk.ResponseType.CANCEL, 'Enregistrer', Gtk.ResponseType.OK); d.set_current_name('code-qr.png'); r = d.run(); f = d.get_filename(); d.destroy()
        if r == Gtk.ResponseType.OK:
            try: open(f, 'wb').write(s.qp)
            except OSError as e: dire(s, "L'enregistrement a échoué.", e.strerror)
    def mdp(s):
        b = boite(True, 14); s.mr = texte('', 'res', halign=Gtk.Align.CENTER); s.mr.set_line_wrap_mode(Pango.WrapMode.CHAR); s.mr.set_max_width_chars(24); s.mr.set_justify(Gtk.Justification.CENTER); s.mn = Gtk.SpinButton.new_with_range(8, 64, 1); s.mn.set_value(18); s.ms = Gtk.CheckButton(label='Symboles', active=True); s.ml = Gtk.CheckButton(label='Facile à lire (sans 0 O 1 l I)', active=True); h = boite(False, 12, halign=Gtk.Align.CENTER); [h.pack_start(w, False, False, 0) for w in (Gtk.Label(label='Longueur'), s.mn, s.ms, s.ml)]
        k = boite(False, 10, halign=Gtk.Align.CENTER); [k.pack_start(w, False, False, 0) for w in (bouton('Un autre', s.mneuf), bouton('Copier', lambda: s.copie(s.mr.get_text())))]; [b.pack_start(w, False, False, 0) for w in (s.mr, h, k)]; b.pack_start(texte("Créé sur cet ordinateur, jamais enregistré. Garde-le dans KeePassXC.", 'sous', halign=Gtk.Align.CENTER), False, False, 0); s.mn.connect('value-changed', lambda *_: s.mneuf()); [w.connect('toggled', lambda *_: s.mneuf()) for w in (s.ms, s.ml)]; s.mneuf(); return b
    def mneuf(s):
        import secrets, string; G = [string.ascii_lowercase, string.ascii_uppercase, string.digits] + (['!?@#%+-_=*'] if s.ms.get_active() else [])
        if s.ml.get_active(): G = [''.join(c for c in g if c not in '0O1lI') for g in G]
        l = [secrets.choice(g) for g in G]; l += [secrets.choice(''.join(G)) for _ in range(s.mn.get_value_as_int()-len(l))]; secrets.SystemRandom().shuffle(l); s.mr.set_text(''.join(l))
    def couleurs(s):
        b = boite(True, 14); s.cc = Gtk.ColorChooserWidget(show_editor=True, use_alpha=False, halign=Gtk.Align.CENTER); s.cc.set_rgba(Gdk.RGBA(.55, .91, .98, 1)); s.cl = texte('', halign=Gtk.Align.CENTER); s.cc.connect('notify::rgba', lambda *_: s.cmaj()); b.pack_start(s.cc, False, False, 0); b.pack_start(s.cl, False, False, 0); b.pack_start(bouton('Copier le code', lambda: s.copie(s.hexa()), halign=Gtk.Align.CENTER), False, False, 0); s.cmaj(); return b
    def hexa(s): c = s.cc.get_rgba(); return '#%02x%02x%02x' % tuple(round(v*255) for v in (c.red, c.green, c.blue))
    def cmaj(s): h = s.hexa(); s.cl.set_text(f'{h}   rgb({int(h[1:3], 16)}, {int(h[3:5], 16)}, {int(h[5:], 16)})')
LANG = (('fr', 'Français'), ('en', 'Anglais'), ('de', 'Allemand'), ('it', 'Italien'), ('es', 'Espagnol'))
class Voix(Gtk.Window):
    def __init__(s, sel=False):
        super().__init__(title='Lecture à voix haute', default_width=640, default_height=480, icon_name='audio-volume-high', window_position=Gtk.WindowPosition.CENTER); style(); s.p = None; b = boite(True, 12, border_width=24); b.pack_start(texte('Lecture à voix haute', 'titre'), False, False, 0); b.pack_start(texte("Colle un texte ici. Ou sélectionne-le dans n'importe quelle appli, puis fais Windows + H.", 'sous'), False, False, 0)
        s.v = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, left_margin=12, right_margin=12, top_margin=10); d = Gtk.ScrolledWindow(); d.add(s.v); b.pack_start(d, True, True, 0); h = boite(False, 10); s.l = Gtk.ComboBoxText(valign=Gtk.Align.CENTER); [s.l.append(k, n) for k, n in LANG]; s.l.set_active(0); s.r = Gtk.Scale.new_with_range(0, 90, 280, 10); s.r.set_value(160); s.r.set_draw_value(False); s.r.set_tooltip_text('Vitesse')
        s.k = bouton('Lire', s.bascule); s.k.get_style_context().add_class('suggested-action'); [h.pack_start(w, e, e, 0) for w, e in ((s.l, False), (Gtk.Label(label='Vitesse'), False), (s.r, True), (bouton('Enregistrer en son...', s.garde), False), (s.k, False))]; b.pack_start(h, False, False, 0); s.add(b); s.connect('destroy', lambda *_: (s.stop(), Gtk.main_quit())); s.show_all()
        if sel:
            t = Gtk.Clipboard.get(Gdk.SELECTION_PRIMARY).wait_for_text()
            if t and t.strip(): s.v.get_buffer().set_text(t); s.bascule()
    def cmd(s, *a): return ['espeak-ng', '-v', s.l.get_active_id(), '-s', str(int(s.r.get_value())), *a, '--stdin']
    def lu(s): q = s.v.get_buffer(); return q.get_text(*q.get_bounds(), False).strip()
    def stop(s):
        if s.p and s.p.poll() is None: s.p.terminate()
    def bascule(s):
        if s.p and s.p.poll() is None: s.stop(); return
        t = s.lu()
        if not t: dire(s, 'Écris ou colle un texte à lire.'); return
        f = tempfile.TemporaryFile(); f.write(t.encode()); f.seek(0); s.p = subprocess.Popen(s.cmd(), stdin=f, stderr=subprocess.DEVNULL); s.k.set_label('Arrêter')
        GLib.timeout_add(200, lambda: s.p.poll() is None or bool(s.k.set_label('Lire')))
    def garde(s):
        t = s.lu()
        if not t: dire(s, 'Écris ou colle un texte à lire.'); return
        d = Gtk.FileChooserDialog(title='Enregistrer la lecture', transient_for=s, action=Gtk.FileChooserAction.SAVE, do_overwrite_confirmation=True); d.add_buttons('Annuler', Gtk.ResponseType.CANCEL, 'Enregistrer', Gtk.ResponseType.OK); d.set_current_name('lecture.wav'); r = d.run(); f = d.get_filename(); d.destroy()
        if r == Gtk.ResponseType.OK: ok = subprocess.run(s.cmd('-w', f), input=t.encode()).returncode == 0; dire(s, 'Lecture enregistrée.' if ok else "L'enregistrement a échoué.", f)
if __name__ == '__main__':
    k, *a = sys.argv[1:] or ['jeux']; GLib.set_prgname(n := {'jeux': 'givre-ludo'}.get(k, 'givre-' + k)); Gdk.set_program_class(n); {'jeux': Ludo, 'outils': Outils, 'film': Film, 'voix': lambda: Voix('--selection' in a)}[k](); Gtk.main()
