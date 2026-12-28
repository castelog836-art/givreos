#!/usr/bin/python3
"""Centre GivreOS : apparence, effets, boutique et entretien."""
import json, os, re, shutil, subprocess, sys, threading
sys.path.insert(0, '/usr/lib/givre')
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib, GdkPixbuf, Pango
import reglages as R
LIVE = 'boot=live' in open('/proc/cmdline').read()
CSS = b'''
.lateral { padding: 14px 10px; }
.lateral row { border-radius: 9px; padding: 10px 12px; margin: 2px 0; }
.titre { font-size: 23px; font-weight: 700; } .sous { opacity: .72; } .grand { font-size: 34px; font-weight: 800; }
.carte { border-radius: 12px; padding: 14px 16px; background: alpha(currentColor, .06); }
.vignette { border-radius: 10px; padding: 5px; background: none; border: 3px solid transparent; box-shadow: none; }
.vignette.choisi { border-color: @theme_selected_bg_color; }
progressbar text { color: @theme_fg_color; opacity: 1; font-size: 13px; }
.journal { font-family: monospace; font-size: 11px; }
'''
def boite(v=True, esp=12, **k): return Gtk.Box(orientation=Gtk.Orientation.VERTICAL if v else Gtk.Orientation.HORIZONTAL, spacing=esp, **k)
def texte(t, cl=None, **k):
    l = Gtk.Label(label=t, xalign=0, wrap=True, **k); l.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    if cl: l.get_style_context().add_class(cl)
    return l
def icone(nom, t):
    i = Gtk.Image.new_from_icon_name(nom, Gtk.IconSize.DIALOG); i.set_pixel_size(t); return i
def carte(*w, v=False):
    b = boite(v, 14); b.get_style_context().add_class('carte')
    for x in w: b.pack_start(x, isinstance(x, Gtk.Box), isinstance(x, Gtk.Box), 0)
    return b
def fil(f): threading.Thread(target=f, daemon=True).start()

class Centre(Gtk.Window):
    def __init__(s, page):
        super().__init__(title='Centre GivreOS', default_width=980, default_height=640, icon_name='givre'); s.occupe = False; s.conf = R.lire()
        p = Gtk.CssProvider(); p.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p, 600)
        s.pile = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE); s.liste = Gtk.ListBox(); s.liste.get_style_context().add_class('lateral')
        s.liste.set_size_request(210, -1); s.noms = []
        for nom, titre, ic, f in (('accueil', 'Accueil', 'givre', s.accueil), ('apparence', 'Apparence', 'preferences-desktop-wallpaper', s.apparence), ('intros', 'Intros', 'multimedia-video-player', s.intros), ('effets', 'Effets', 'preferences-desktop-theme', s.effets),
                               ('boutique', 'Boutique', 'system-software-install', s.boutique), ('entretien', 'Entretien', 'systemsettings', s.entretien)):
            b = boite(False, 12); b.pack_start(icone(ic, 24), False, False, 0); b.pack_start(texte(titre), True, True, 0); s.liste.add(b)
            c = f(); c.set_border_width(26)
            if nom != 'boutique': d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(c); c = d
            s.pile.add_named(c, nom); s.noms.append(nom)
        s.liste.connect('row-selected', lambda _, r: r and s.pile.set_visible_child_name(s.noms[r.get_index()]))
        h = boite(False, 0); h.pack_start(s.liste, False, False, 0); h.pack_start(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL), False, False, 0); h.pack_start(s.pile, True, True, 0)
        s.jbuf = Gtk.TextBuffer(); v = Gtk.TextView(buffer=s.jbuf, editable=False, cursor_visible=False, wrap_mode=Gtk.WrapMode.CHAR, left_margin=12, top_margin=8); v.get_style_context().add_class('journal')
        s.jd = Gtk.ScrolledWindow(min_content_height=150); s.jd.add(v); s.barre = Gtk.ProgressBar(show_text=True); s.barre.set_ellipsize(Pango.EllipsizeMode.END)
        s.exp = Gtk.Expander(label='Détails'); s.exp.add(s.jd); s.bas = boite(True, 4, border_width=12); s.bas.pack_start(s.barre, False, False, 0); s.bas.pack_start(s.exp, False, False, 0)
        tout = boite(True, 0); tout.pack_start(h, True, True, 0); tout.pack_start(s.bas, False, False, 0); s.add(tout); s.connect('destroy', Gtk.main_quit); s.connect('delete-event', s.quitter)
        s.show_all(); s.bas.hide(); s.aller(page)
    def aller(s, page): s.liste.select_row(s.liste.get_row_at_index(s.noms.index(page)))
    def quitter(s, *_):
        if not s.occupe: return False
        s.dire('Une opération est en cours. Attends la fin avant de fermer.'); return True
    def dire(s, t):
        d = Gtk.MessageDialog(transient_for=s, modal=True, buttons=Gtk.ButtonsType.OK, text=t); d.run(); d.destroy()
    # --- actions administrateur
    def action(s, titre, args, fin=None):
        if s.occupe: return s.dire('Une opération est déjà en cours.')
        s.occupe = True; s.jbuf.set_text(''); s.bas.show_all(); s.barre.set_text(titre + '...'); s.barre.set_fraction(0)
        def pouls():
            if s.occupe: s.barre.pulse()
            return s.occupe
        GLib.timeout_add(120, pouls)
        def ligne(l):
            s.jbuf.insert(s.jbuf.get_end_iter(), l); a = s.jd.get_vadjustment(); a.set_value(a.get_upper())
            if l.strip(): s.barre.set_text(f'{titre} : {l.strip()[:90]}')
        def finir(code):
            s.occupe = False; s.barre.set_fraction(1 if code == 0 else 0)
            s.barre.set_text(titre + (' : terminé' if code == 0 else ' : annulé' if code in (126, 127) else ' : échec, ouvre les détails'))
            if code not in (0, 126, 127): s.exp.set_expanded(True)
            if fin: fin(code)
        def travail():
            try:
                p = subprocess.Popen(['pkexec', '/usr/local/sbin/givre-action', *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, errors='replace')
                for l in p.stdout: GLib.idle_add(ligne, l)
                code = p.wait()
            except OSError as e: GLib.idle_add(ligne, str(e)); code = 1
            GLib.idle_add(finir, code)
        fil(travail)
    # --- pages
    def accueil(s):
        b = boite(True, 18); t = boite(False, 18); t.pack_start(icone('givre', 84), False, False, 0); q = boite(True, 4, valign=Gtk.Align.CENTER)
        nom = GLib.get_real_name().split(',')[0]; nom = '' if LIVE or nom in ('Unknown', '') else ', ' + nom.split()[0]
        q.pack_start(texte(f'Bienvenue{nom} !', 'grand'), False, False, 0); v = dict(re.findall(r'^(\w+)="?([^"\n]*)', open('/etc/os-release').read(), re.M)).get('PRETTY_NAME', 'GivreOS')
        q.pack_start(texte(v + (' (session d\'essai)' if LIVE else ''), 'sous'), False, False, 0); t.pack_start(q, True, True, 0); b.pack_start(t, False, False, 0)
        g = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        cs = [('preferences-desktop-wallpaper', 'Personnaliser', 'Thèmes, fonds et dock', lambda *_: s.aller('apparence')), ('system-software-install', 'Installer des applis', 'Jeux, création, musique...', lambda *_: s.aller('boutique')),
              ('system-software-update', 'Mettre à jour', 'Système et applis', lambda *_: s.action('Mise à jour', ['maj'])), ('applications-games', 'Jouer', 'Tous les jeux installés', lambda *_: R.lancer('givre-ludo')), ('computer', 'Mon ordinateur', 'Compatibilité, énergie et vitesse', lambda *_: R.lancer('givre-pc')), ('application-x-executable', 'Programmes Windows', 'Ouvrir un .exe ou un .msi', lambda *_: R.lancer('givre-windows')), ('media-record', "Filmer l'écran", 'Avec le son, tout ou une zone', lambda *_: R.lancer('givre-film')), ('audio-volume-high', 'Lecture à voix haute', 'Dans cinq langues', lambda *_: R.lancer('givre-voix')), ('applications-utilities', 'Boîte à outils', 'Unités, code QR, mots de passe', lambda *_: R.lancer('givre-outils')), ('weather-snow', 'Flocon, le manchot', 'Un compagnon sur le bureau', lambda *_: fil(lambda: R.manchot(not R.lire()['manchot'])))]
        if LIVE: cs[2] = ('givre', 'Installer GivreOS', 'Sur un disque', lambda *_: R.lancer('givre-installateur'))
        for i, (ic, a, d, f) in enumerate(cs):
            x = boite(False, 14, border_width=8); x.pack_start(icone(ic, 44), False, False, 0); y = boite(True, 2, valign=Gtk.Align.CENTER); y.pack_start(texte(a), False, False, 0); y.pack_start(texte(d, 'sous'), False, False, 0); x.pack_start(y, True, True, 0)
            k = Gtk.Button(); k.add(x); k.connect('clicked', f); g.attach(k, i % 2, i//2, 1, 1)
        b.pack_start(g, False, False, 0); m = Gtk.Grid(column_spacing=22, row_spacing=7); m.get_style_context().add_class('carte')
        import psutil
        d = shutil.disk_usage('/'); cpu = next((l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), '?')
        gpu = R.run('sh', '-c', "lspci | sed -n 's/.*\\(VGA\\|3D\\).*: //p' | head -1") or '?'
        for i, (k, v) in enumerate((('Ordinateur', os.uname().nodename), ('Processeur', cpu), ('Carte graphique', gpu), ('Mémoire', f'{psutil.virtual_memory().total/2**30:.1f} Go'), ('Disque', f'{d.free/1e9:.0f} Go libres sur {d.total/1e9:.0f} Go'), ('Noyau', os.uname().release))):
            m.attach(texte(k, 'sous'), 0, i, 1, 1); m.attach(texte(v, hexpand=True), 1, i, 1, 1)
        b.pack_start(m, False, False, 0); return b
    def groupe(s, noms, cle, faire, dessin, larg):
        f = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=4, min_children_per_line=2, homogeneous=True, column_spacing=8, row_spacing=8); bs = {}
        def marque(n):
            for k, b in bs.items(): (b.get_style_context().add_class if k == n else b.get_style_context().remove_class)('choisi')
        def clic(_, n):
            marque(n); w = Gdk.Window.get_cursor
            fil(lambda: faire(n))
        for n, t in noms:
            x = boite(True, 6); x.pack_start(dessin(n), False, False, 0); x.pack_start(Gtk.Label(label=t), False, False, 0); b = Gtk.Button(relief=Gtk.ReliefStyle.NONE); b.get_style_context().add_class('vignette'); b.add(x); b.connect('clicked', clic, n); bs[n] = b; f.add(b)
        marque(os.path.basename(s.conf[cle]) if cle == 'fond' else s.conf[cle]); return f
    def apparence(s):
        b = boite(True, 14); b.pack_start(texte('Thème', 'titre'), False, False, 0)
        def pastille(n):
            a = Gtk.DrawingArea(); a.set_size_request(150, 64); _, _, acc, cl, pan = R.THEMES[n]; pan = (.58, .62, .64) if n == 'clair' else pan; h = lambda c: [int(c[i:i+2], 16)/255 for i in (1, 3, 5)]
            def des(w, c):
                L, H = w.get_allocated_width(), w.get_allocated_height()
                for x, y, r in ((9, 9, 3.14), (L-9, 9, 4.71), (L-9, H-9, 0), (9, H-9, 1.57)): c.arc(x, y, 9, r, r+1.571)
                c.set_source_rgb(*[min(1, v*1.5+.02) for v in pan]); c.fill(); c.set_source_rgb(*h(acc)); c.rectangle(14, 16, L*.46, 13); c.fill(); c.set_source_rgb(*h(cl)); c.rectangle(14, 37, L*.7, 6); c.fill(); c.arc(L-24, 22, 8, 0, 6.3); c.fill()
            a.connect('draw', des); return a
        b.pack_start(s.groupe([(k, v[1]) for k, v in R.THEMES.items()], 'theme', R.theme, pastille, 150), False, False, 0)
        l = boite(False, 12); l.pack_start(texte("Fond d'écran", 'titre'), True, True, 0); k = Gtk.Button(label='Choisir une image...'); k.connect('clicked', s.image); l.pack_end(k, False, False, 0); b.pack_start(l, False, False, 8)
        N = {'givre.png': 'Nuit givrée', 'aube.jpg': 'Aube', 'plein-jour.jpg': 'Plein jour', 'aurore-verte.jpg': 'Aurore verte', 'aurore-violette.jpg': 'Aurore violette', 'pleine-lune.jpg': 'Pleine lune', 'lac-du-soir.jpg': 'Lac du soir', 'flocons.jpg': 'Flocons'}
        mini = lambda n: Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(f'{R.FONDS}/{n}', 160, 90, False))
        b.pack_start(s.groupe([(k, v) for k, v in N.items() if os.path.exists(f'{R.FONDS}/{k}')], 'fond', R.fond, mini, 160), False, False, 0)
        b.pack_start(texte('Disposition du bureau', 'titre'), False, False, 8)
        def plan(n):
            a = Gtk.DrawingArea(); a.set_size_request(150, 84)
            def des(w, c):
                L, H = w.get_allocated_width(), 84; c.set_source_rgb(.10, .23, .36); c.rectangle(0, 0, L, H); c.fill(); c.set_source_rgba(1, 1, 1, .16); c.rectangle(L*.25, 20, L*.5, 36); c.fill(); c.set_source_rgb(.55, .91, .98)
                if n == 'classique': c.rectangle(0, H-11, L, 11)
                elif n == 'dock': c.rectangle(0, 0, L, 8); c.rectangle(L*.24, H-15, L*.52, 11)
                else: c.rectangle(L*.4, H-3, L*.2, 3)
                c.fill()
            a.connect('draw', des); return a
        b.pack_start(s.groupe([('classique', 'Classique'), ('dock', 'Dock'), ('minimal', 'Minimal')], 'disposition', R.disposition, plan, 150), False, False, 0); return b
    def intros(s):
        b = boite(True, 14); l = boite(False, 12); l.pack_start(texte('Intro de démarrage', 'titre'), True, True, 0)
        for t, f in (('Ma vidéo...', s.ma_video), ('Voir', lambda *_: R.lancer('/usr/bin/python3', '/usr/lib/givre/video.py', 'intro', '--forcer'))): k = Gtk.Button(label=t); k.connect('clicked', f); l.pack_end(k, False, False, 0)
        b.pack_start(l, False, False, 0); b.pack_start(texte("Elle se joue à l'ouverture de la session. N'importe quelle touche la passe.", 'sous'), False, False, 0)
        def mini(d):
            def f(n):
                p = f'{d}/{n}.jpg'
                if os.path.exists(p): return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(p, 160, 90, False))
                i = icone('media-playlist-shuffle' if n == 'surprise' else 'process-stop', 44); i.set_size_request(160, 90); return i
            return f
        b.pack_start(s.groupe(list(R.LISTE_INTROS.items()), 'intro', R.intro, mini(R.INTROS), 160), False, False, 0)
        q = Gtk.CheckButton(label='Seulement à la première ouverture de session', active=s.conf['intro_quand'] == 'premiere'); q.connect('toggled', lambda w: R.ecrire(intro_quand='premiere' if w.get_active() else 'toujours')); b.pack_start(q, False, False, 0)
        b.pack_start(texte("Fond d'écran animé", 'titre'), False, False, 8); b.pack_start(texte('Il cache les icônes du bureau et consomme plus de batterie.', 'sous'), False, False, 0)
        b.pack_start(s.groupe(list(R.LISTE_ANIMES.items()), 'fond_anime', R.fond_anime, mini(R.ANIMES), 160), False, False, 0); return b
    def ma_video(s, *_):
        d = Gtk.FileChooserDialog(title='Choisir une vidéo (30 secondes au plus)', transient_for=s, action=Gtk.FileChooserAction.OPEN); d.add_buttons('Annuler', Gtk.ResponseType.CANCEL, 'Utiliser', Gtk.ResponseType.OK); f = Gtk.FileFilter(); f.set_name('Vidéos'); f.add_mime_type('video/*'); d.add_filter(f)
        if d.run() == Gtk.ResponseType.OK: R.intro(d.get_filename())
        d.destroy()
    def image(s, *_):
        d = Gtk.FileChooserDialog(title='Choisir une image', transient_for=s, action=Gtk.FileChooserAction.OPEN); d.add_buttons('Annuler', Gtk.ResponseType.CANCEL, 'Utiliser', Gtk.ResponseType.OK)
        f = Gtk.FileFilter(); f.set_name('Images'); f.add_pixbuf_formats(); d.add_filter(f)
        if d.run() == Gtk.ResponseType.OK: R.fond(d.get_filename())
        d.destroy()
    def effets(s):
        b = boite(True, 12); b.pack_start(texte('Effets', 'titre'), False, False, 0)
        for cle, ic, t, d in (('avis', 'system-software-update', 'Annonce des mises à jour', 'Un message quand des mises à jour sont prêtes.'), ('manchot', 'weather-snow', 'Flocon, le manchot', 'Il se promène en bas de ton écran. Clique dessus, porte-le, ou fais un clic droit.'), ('heure', 'accessories-clock', "Fond selon l'heure", 'Aube, jour, soir et nuit : le fond change au fil de la journée.'), ('neige', 'weather-snow', 'Neige', 'Des flocons tombent sur le bureau et se posent sur les fenêtres.'), ('widget', 'accessories-clock', 'Horloge et système sur le bureau', 'Heure, date, processeur, mémoire et disque.'),
                              ('transparence', 'view-visible', 'Flou et animations', 'Ombres douces, fondus et flou derrière les fenêtres. À éviter sur un vieux PC ou en machine virtuelle.'),
                              ('nuit', 'weather-moon', 'Lumière nocturne', "Couleurs plus chaudes le soir pour reposer les yeux."), ('sons', 'audio-volume-high', 'Sons GivreOS', "Sons de cristal à l'ouverture de session et pour les alertes.")):
            i = Gtk.Switch(active=s.conf[cle], valign=Gtk.Align.CENTER)
            def bascule(w, _, cle=cle):
                on = w.get_active(); fil(lambda: R.BASCULES[cle](on))
                if cle == 'sons' and on: R.jouer('complete')
            i.connect('notify::active', bascule); x = boite(True, 2, valign=Gtk.Align.CENTER); x.pack_start(texte(t), False, False, 0); x.pack_start(texte(d, 'sous'), False, False, 0); c = carte(icone(ic, 40), x); c.pack_end(i, False, False, 0); b.pack_start(c, False, False, 0)
        return b
    def boutique(s):
        s.cat = json.load(open('/usr/share/givre/catalogue.json')); b = boite(True, 12); h = boite(False, 12); h.pack_start(texte('Boutique', 'titre'), True, True, 0)
        s.rech = Gtk.SearchEntry(placeholder_text='Chercher une appli', width_chars=26); h.pack_end(s.rech, False, False, 0); b.pack_start(h, False, False, 0)
        s.filtre = Gtk.ComboBoxText()
        for c in ['Toutes les catégories'] + list(dict.fromkeys(a['cat'] for a in s.cat)): s.filtre.append_text(c)
        s.filtre.set_active(0); l = boite(False, 12); l.pack_start(s.filtre, False, False, 0)
        k = Gtk.Button(label='Tous les paquets (Synaptic)'); k.connect('clicked', lambda *_: R.lancer('synaptic-pkexec')); l.pack_end(k, False, False, 0); b.pack_start(l, False, False, 0)
        s.lb = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE); s.boutons = {}
        for a in s.cat:
            x = boite(False, 14, border_width=9); th = Gtk.IconTheme.get_default(); ic = next((i for i in (a['paquets'][0], a['id'], a['paquets'][0].split('-')[0]) if th.has_icon(i)), 'application-x-executable'); x.pack_start(icone(ic, 38), False, False, 0)
            y = boite(True, 1, valign=Gtk.Align.CENTER); y.pack_start(texte(a['nom']), False, False, 0); y.pack_start(texte(a['desc'], 'sous'), False, False, 0); x.pack_start(y, True, True, 0)
            k = Gtk.Button(valign=Gtk.Align.CENTER, width_request=110); k.connect('clicked', s.appli, a); x.pack_end(k, False, False, 0); x.pack_end(texte('Flathub' if a['type'] == 'flatpak' else 'Ubuntu', 'sous'), False, False, 0); s.boutons[a['id']] = k
            r = Gtk.ListBoxRow(activatable=False); r.a = a; r.add(x); s.lb.add(r)
        def voir(r):
            q = s.rech.get_text().lower().strip(); c = s.filtre.get_active_text(); return (s.filtre.get_active() == 0 or r.a['cat'] == c) and q in (r.a['nom'] + ' ' + r.a['desc']).lower()
        s.lb.set_filter_func(voir); s.rech.connect('search-changed', lambda *_: s.lb.invalidate_filter()); s.filtre.connect('changed', lambda *_: s.lb.invalidate_filter())
        d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(s.lb); b.pack_start(d, True, True, 0)
        b.pack_start(texte("Les applis Flathub sont fournies par leurs auteurs ou par la communauté, et demandent plus de place la première fois.", 'sous'), False, False, 0); s.etats(); return b
    def etats(s):
        def f():
            apt = set(R.run('sh', '-c', "dpkg-query -W -f '${db:Status-Abbrev} ${Package}\\n' | sed -n 's/^ii  *//p'").split()); fp = set(R.run('flatpak', 'list', '--app', '--columns=application').split())
            GLib.idle_add(lambda: [s.bouton(a, a['paquets'][0] in (fp if a['type'] == 'flatpak' else apt)) for a in s.cat] and False)
        fil(f)
    def bouton(s, a, inst): k = s.boutons[a['id']]; k.inst = inst; k.set_label('Retirer' if inst else 'Installer')
    def appli(s, k, a):
        if getattr(k, 'inst', None) is None: return
        if k.inst:
            d = Gtk.MessageDialog(transient_for=s, modal=True, buttons=Gtk.ButtonsType.YES_NO, text=f'Retirer {a["nom"]} ?'); r = d.run(); d.destroy()
            if r != Gtk.ResponseType.YES: return
        s.action(('Retrait de ' if k.inst else 'Installation de ') + a['nom'], ['retirer' if k.inst else 'installer', a['id']], lambda c: s.etats())
    def entretien(s):
        b = boite(True, 12); b.pack_start(texte('Entretien', 'titre'), False, False, 0)
        def l(ic, t, d, lab, f):
            x = boite(True, 2, valign=Gtk.Align.CENTER); x.pack_start(texte(t), False, False, 0); x.pack_start(texte(d, 'sous'), False, False, 0); c = carte(icone(ic, 40), x); k = Gtk.Button(label=lab, valign=Gtk.Align.CENTER, width_request=120); k.connect('clicked', f); c.pack_end(k, False, False, 0); b.pack_start(c, False, False, 0); return c, k
        l('system-software-update', 'Mises à jour', 'Système, applis et correctifs de sécurité.', 'Mettre à jour', lambda *_: s.action('Mise à jour', ['maj']))
        l('emblem-default', 'Réparer', 'Termine une installation de logiciels interrompue et vérifie les services.', 'Réparer', lambda *_: s.action('Réparation', ['reparer']))
        l('givre', 'Quoi de neuf', 'Ce qui a changé dans cette version de GivreOS.', 'Lire', s.neuf)
        l('utilities-system-monitor', 'Nettoyage', 'Supprime les paquets inutiles, les téléchargements et les vieux journaux.', 'Nettoyer', lambda *_: s.action('Nettoyage', ['nettoyer']))
        l('computer', 'Pilotes', 'Installe les pilotes recommandés, par exemple pour une carte NVIDIA.', 'Installer', lambda *_: s.action('Pilotes', ['pilotes']))
        l('drive-harddisk', 'Sauvegardes', "Points de restauration du système avec Timeshift.", 'Ouvrir', lambda *_: R.lancer('timeshift-launcher'))
        x = boite(True, 2, valign=Gtk.Align.CENTER); x.pack_start(texte('Pare-feu'), False, False, 0); x.pack_start(texte('Bloque les connexions entrantes non demandées.', 'sous'), False, False, 0); c = carte(icone('security-high', 40), x)
        for t, v in (('Couper', 'off'), ('Activer', 'on')): k = Gtk.Button(label=t, valign=Gtk.Align.CENTER); k.connect('clicked', lambda _, v=v: s.action('Pare-feu', ['parefeu', v])); c.pack_end(k, False, False, 0)
        b.pack_start(c, False, False, 0); l('drive-harddisk', 'Disques', 'État de santé, formatage et clés USB.', 'Ouvrir', lambda *_: R.lancer('gnome-disks')); l('utilities-system-monitor', 'Processus', 'Voir et arrêter ce qui ralentit le PC.', 'Ouvrir', lambda *_: R.lancer('xfce4-taskmanager'))
        x = boite(True, 2, valign=Gtk.Align.CENTER); x.pack_start(texte('Mes réglages'), False, False, 0); x.pack_start(texte('Copie le bureau, les thèmes et les notes dans un fichier, pour les reprendre ailleurs.', 'sous'), False, False, 0); c = carte(icone('document-save', 40), x)
        for t, f in (('Importer', s.importer), ('Exporter', s.exporter)): k = Gtk.Button(label=t, valign=Gtk.Align.CENTER); k.connect('clicked', f); c.pack_end(k, False, False, 0)
        b.pack_start(c, False, False, 0); return b
    def neuf(s, *_):
        try: t = open('/usr/share/givre/nouveautes.txt').read()
        except OSError: t = 'Aucune note.'
        a, _, r = t.partition('\n'); d = Gtk.MessageDialog(transient_for=s, modal=True, buttons=Gtk.ButtonsType.CLOSE, text=a, secondary_text=r.strip()); d.run(); d.destroy()
    def fichier(s, titre, act, ok, nom=None):
        d = Gtk.FileChooserDialog(title=titre, transient_for=s, action=act, do_overwrite_confirmation=True); d.add_buttons('Annuler', Gtk.ResponseType.CANCEL, ok, Gtk.ResponseType.OK)
        if nom: d.set_current_name(nom)
        else: f = Gtk.FileFilter(); f.set_name('Réglages GivreOS'); f.add_pattern('*.givre'); d.add_filter(f)
        r = d.run() == Gtk.ResponseType.OK and d.get_filename(); d.destroy(); return r
    def exporter(s, *_):
        f = s.fichier('Enregistrer mes réglages', Gtk.FileChooserAction.SAVE, 'Enregistrer', 'mes-reglages.givre')
        if f: s.dire(R.exporter(f))
    def importer(s, *_):
        f = s.fichier('Choisir un fichier de réglages', Gtk.FileChooserAction.OPEN, 'Importer')
        if not f: return
        d = Gtk.MessageDialog(transient_for=s, modal=True, buttons=Gtk.ButtonsType.YES_NO, text='Remplacer tes réglages actuels ?', secondary_text='Les réglages actuels sont copiés avant, dans reglages-avant.givre.'); r = d.run(); d.destroy()
        if r == Gtk.ResponseType.YES: s.dire(R.importer(f))
if __name__ == '__main__':
    GLib.set_prgname('givre-centre'); a = sys.argv[1:]; p = a[1] if len(a) > 1 and a[0] == '--page' else 'accueil'
    Centre(p if p in ('accueil', 'apparence', 'intros', 'effets', 'boutique', 'entretien') else 'accueil'); Gtk.main()
