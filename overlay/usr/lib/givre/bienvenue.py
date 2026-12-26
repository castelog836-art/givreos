#!/usr/bin/python3
"""Visite de bienvenue : theme, disposition, intro, puis quelques reperes."""
import sys; sys.path.insert(0, '/usr/lib/givre')
import centre as C, reglages as R
from centre import Gtk, Gdk, GLib, boite, texte, icone, fil, os, GdkPixbuf
class Visite(Gtk.Window):
    groupe = C.Centre.groupe
    def __init__(s):
        super().__init__(title='Bienvenue', default_width=820, default_height=600, icon_name='givre', window_position=Gtk.WindowPosition.CENTER); s.conf = R.lire(); s.i = 0
        p = Gtk.CssProvider(); p.load_from_data(C.CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p, 600); s.pile = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT); s.p = [s.salut(), s.look(), s.intro(), s.reperes()]
        for i, w in enumerate(s.p): w.set_border_width(34); d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(w); s.pile.add_named(d, str(i))
        s.prec = Gtk.Button(label='Retour'); s.suiv = Gtk.Button(label='Commencer'); s.suiv.get_style_context().add_class('suggested-action'); s.pas = Gtk.Label(); b = boite(False, 12, border_width=16); b.pack_start(s.prec, False, False, 0); b.set_center_widget(s.pas); b.pack_end(s.suiv, False, False, 0)
        s.prec.connect('clicked', lambda *_: s.va(-1)); s.suiv.connect('clicked', lambda *_: s.va(1)); t = boite(True, 0); t.pack_start(s.pile, True, True, 0); t.pack_start(Gtk.Separator(), False, False, 0); t.pack_start(b, False, False, 0); s.add(t); s.connect('destroy', Gtk.main_quit); s.show_all(); s.va(0)
    def va(s, d):
        if s.i+d >= len(s.p): return s.destroy()
        s.i += d; s.pile.set_visible_child_name(str(s.i)); s.prec.set_visible(s.i > 0); s.suiv.set_label(('Commencer', 'Continuer', 'Continuer', 'Terminer')[s.i]); s.pas.set_text(f'{s.i+1} sur {len(s.p)}')
    def salut(s):
        b = boite(True, 16, valign=Gtk.Align.CENTER); b.pack_start(icone('givre', 128), False, False, 0); n = GLib.get_real_name().split(',')[0].split(); t = texte('Bienvenue' + (', ' + n[0] if n and n[0] != 'Unknown' else '') + ' !', 'grand'); t.set_xalign(.5); b.pack_start(t, False, False, 0); t = texte('Trois réglages rapides, et GivreOS est à toi.', 'sous'); t.set_xalign(.5); b.pack_start(t, False, False, 0); return b
    def look(s):
        b = boite(True, 12); b.pack_start(texte('Choisis ton style', 'titre'), False, False, 0)
        def pastille(n):
            a = Gtk.DrawingArea(); a.set_size_request(150, 54); _, _, acc, cl, pan = R.THEMES[n]; pan = (.58, .62, .64) if n == 'clair' else pan; h = lambda c: [int(c[i:i+2], 16)/255 for i in (1, 3, 5)]
            a.connect('draw', lambda w, c: (c.set_source_rgb(*[min(1, v*1.5+.02) for v in pan]), c.paint(), c.set_source_rgb(*h(acc)), c.rectangle(12, 12, 62, 12), c.fill(), c.set_source_rgb(*h(cl)), c.rectangle(12, 34, 96, 6), c.fill())); return a
        b.pack_start(s.groupe([(k, v[1]) for k, v in R.THEMES.items()], 'theme', R.theme, pastille, 150), False, False, 0); b.pack_start(texte('Et la disposition', 'titre'), False, False, 6)
        d = {'classique': 'Barre en bas', 'dock': 'Barre en haut et dock', 'minimal': 'Barre qui se cache'}; b.pack_start(s.groupe(list(d.items()), 'disposition', R.disposition, lambda n: icone({'classique': 'view-list', 'dock': 'view-app-grid', 'minimal': 'view-fullscreen'}[n], 44), 150), False, False, 0); return b
    def intro(s):
        b = boite(True, 12); b.pack_start(texte("Ton intro de démarrage", 'titre'), False, False, 0); b.pack_start(texte("Elle se joue à l'ouverture de la session. Une touche suffit pour la passer.", 'sous'), False, False, 0)
        def mini(n): p = f'{R.INTROS}/{n}.jpg'; return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(p, 176, 99, False)) if os.path.exists(p) else icone('process-stop', 60)
        b.pack_start(s.groupe([(k, v) for k, v in R.LISTE_INTROS.items() if k != 'surprise'], 'intro', R.intro, mini, 176), False, False, 0); return b
    def reperes(s):
        b = boite(True, 12); b.pack_start(texte('Bon à savoir', 'titre'), False, False, 0)
        for ic, t, d in (('givre-menu', 'Touche Windows', 'Ouvre le menu. Win+Espace cherche une appli ou un fichier, Win+C ouvre le Centre.'), ('applications-games', 'Jeux inclus', 'SuperTuxKart, Extreme Tux Racer, Luanti, OpenTTD, et les jeux maison.'), ('applications-graphics', 'Création', 'Blender, Krita, GIMP, Inkscape, Kdenlive, OBS et Audacity sont déjà là.'), ('utilities-terminal', 'Commande givre', 'Tape « givre aide » dans le terminal.')):
            x = boite(True, 2, valign=Gtk.Align.CENTER); x.pack_start(texte(t), False, False, 0); x.pack_start(texte(d, 'sous'), False, False, 0); b.pack_start(C.carte(icone(ic, 38), x), False, False, 0)
        k = Gtk.Button(label='Ouvrir le guide', halign=Gtk.Align.START); k.connect('clicked', lambda *_: R.lancer('xdg-open', '/usr/share/givre/guide/index.html')); b.pack_start(k, False, False, 0); return b
if __name__ == '__main__': GLib.set_prgname('givre-bienvenue'); Visite(); Gtk.main()
