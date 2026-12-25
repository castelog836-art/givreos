#!/usr/bin/python3
"""Installateur graphique de GivreOS. Le travail est fait par givre-installer --graphique."""
import json, os, re, subprocess, sys, threading
sys.path.insert(0, '/usr/lib/givre')
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib
from centre import CSS, boite, texte, icone
INST = ['sudo', '-n', '/usr/local/sbin/givre-installer']
CLAV = (('ch:fr', 'Suisse romand (QWERTZ)'), ('fr', 'Français (AZERTY)'), ('be', 'Belge (AZERTY)'), ('ca', 'Canadien français (QWERTY)'), ('us', 'Américain (QWERTY)'), ('ch', 'Suisse allemand (QWERTZ)'))
ASTUCES = ('Le Centre GivreOS change le thème, le fond et la disposition en un clic.', 'Tape « givre » dans le terminal pour voir tout ce que la commande sait faire.', 'La Boutique propose Steam, Discord, Firefox, Blender et bien d\'autres.',
           'Tu peux faire neiger sur ton bureau : Centre GivreOS, puis Effets.', 'La touche Windows ouvre le menu GivreOS.', 'Timeshift crée des points de restauration : pense à en faire un.')
class Installateur(Gtk.Window):
    def __init__(s):
        super().__init__(title='Installer GivreOS', default_width=820, default_height=560, icon_name='givre', window_position=Gtk.WindowPosition.CENTER); s.travail = False
        p = Gtk.CssProvider(); p.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p, 600)
        s.pile = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT); s.pages = []
        for f in (s.p_debut, s.p_clavier, s.p_disque, s.p_compte, s.p_resume, s.p_travail, s.p_fin):
            c = f(); c.set_border_width(34); d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(c); s.pile.add_named(d, f.__name__); s.pages.append(f.__name__)
        s.prec = Gtk.Button(label='Retour'); s.suiv = Gtk.Button(label='Continuer'); s.suiv.get_style_context().add_class('suggested-action'); s.prec.connect('clicked', lambda *_: s.va(s.i-1)); s.suiv.connect('clicked', s.suivant); s.err = texte('')
        s.bas = boite(False, 12, border_width=16); s.bas.pack_start(s.prec, False, False, 0); s.bas.pack_start(s.err, True, True, 0); s.bas.pack_end(s.suiv, False, False, 0)
        t = boite(True, 0); t.pack_start(s.pile, True, True, 0); t.pack_start(Gtk.Separator(), False, False, 0); t.pack_start(s.bas, False, False, 0); s.add(t); s.connect('delete-event', lambda *_: s.travail); s.connect('destroy', Gtk.main_quit); s.show_all(); s.va(0)
    def tete(s, ic, t, d):
        b = boite(True, 18); h = boite(False, 18); h.pack_start(icone(ic, 64), False, False, 0); x = boite(True, 3, valign=Gtk.Align.CENTER); x.pack_start(texte(t, 'titre'), False, False, 0); x.pack_start(texte(d, 'sous'), False, False, 0); h.pack_start(x, True, True, 0); b.pack_start(h, False, False, 0); return b
    def va(s, i):
        s.i = i; s.pile.set_visible_child_name(s.pages[i]); s.err.set_text(''); s.prec.set_visible(0 < i < 5); s.suiv.set_visible(i < 5); s.suiv.set_sensitive(True); s.suiv.set_label('Installer' if i == 4 else 'Continuer')
        ctx = s.suiv.get_style_context(); (ctx.add_class if i == 4 else ctx.remove_class)('destructive-action'); (ctx.remove_class if i == 4 else ctx.add_class)('suggested-action'); s.bas.set_visible(i < 5)
        if i == 2: s.disques()
        if i == 4: s.resume()
    def p_debut(s):
        b = s.tete('givre', 'Installer GivreOS', 'Quelques questions, puis une dizaine de minutes de copie.')
        for ic, t in (('drive-harddisk', "GivreOS occupe un disque entier : interne, virtuel ou clé USB. Tout ce qu'il contient sera effacé."), ('dialog-warning', "L'installation à côté de Windows ou de macOS n'est pas prise en charge."), ('document-save', 'Sauvegarde tes fichiers importants avant de continuer.')):
            h = boite(False, 14); h.get_style_context().add_class('carte'); h.pack_start(icone(ic, 32), False, False, 0); h.pack_start(texte(t), True, True, 0); b.pack_start(h, False, False, 0)
        return b
    def p_clavier(s):
        b = s.tete('preferences-desktop-keyboard', 'Clavier et heure', 'Le clavier change tout de suite : essaie-le dans la case.'); s.clav = Gtk.ComboBoxText()
        for k, t in CLAV: s.clav.append(k, t)
        a = re.search(r'givre\.clavier=(\S+)', open('/proc/cmdline').read()); s.clav.set_active_id(a[1] if a and a[1] in dict(CLAV) else 'ch:fr'); s.clav.connect('changed', s.essai_clavier)
        s.zone = Gtk.ComboBoxText(); zs = sorted(l.split('\t')[2].strip() for l in open('/usr/share/zoneinfo/tzdata.zi' if False else '/usr/share/zoneinfo/zone.tab') if l[0] != '#')
        for z in zs: s.zone.append(z, z.replace('_', ' '))
        s.zone.set_active_id('Europe/Zurich')
        for t, w in (('Disposition du clavier', s.clav), ('Essai', Gtk.Entry(placeholder_text='Tape ici : é à ç @ #')), ('Fuseau horaire', s.zone)): b.pack_start(texte(t), False, False, 0); b.pack_start(w, False, False, 0)
        return b
    def essai_clavier(s, *_):
        l, _, v = s.clav.get_active_id().partition(':'); subprocess.run(['setxkbmap', l, '-variant', v]) if v else subprocess.run(['setxkbmap', '-layout', l, '-variant', ''])
    def p_disque(s): b = s.tete('drive-harddisk', 'Choisis le disque', 'Le disque choisi sera effacé en entier. La clé de démarrage n\'est pas proposée.'); s.dl = boite(True, 10); b.pack_start(s.dl, False, False, 0); return b
    def disques(s):
        [s.dl.remove(c) for c in s.dl.get_children()]; s.choix = None
        try: ds = json.loads(subprocess.run(INST + ['--lister'], capture_output=True, text=True, timeout=30).stdout)
        except Exception: ds = []
        g = None
        for d in ds:
            r = Gtk.RadioButton.new_from_widget(g); g = g or r; x = boite(False, 14, border_width=8); x.pack_start(icone('drive-removable-media' if d['usb'] else 'drive-harddisk', 40), False, False, 0); y = boite(True, 2); y.pack_start(texte(f'{d["modele"] or "Disque"}, {d["taille"]}'), False, False, 0)
            y.pack_start(texte(d['nom'] + (' (USB)' if d['usb'] else '') + (', contient : ' + d['contenu'] if d['contenu'] else ', vide'), 'sous'), False, False, 0); x.pack_start(y, True, True, 0); r.add(x); r.d = d; r.get_style_context().add_class('carte'); r.connect('toggled', lambda w: w.get_active() and s.prendre(w.d)); s.dl.pack_start(r, False, False, 0)
        if ds: s.prendre(ds[0])
        else: s.dl.pack_start(texte("Aucun disque d'au moins 14 Go n'a été trouvé. Dans une machine virtuelle, ajoute un disque de 20 Go."), False, False, 0); s.suiv.set_sensitive(False)
        s.dl.show_all()
    def prendre(s, d): s.choix = d
    def p_compte(s):
        b = s.tete('preferences-system-users', 'Ton compte', 'Ce mot de passe servira à ouvrir la session et à installer des logiciels.'); g = Gtk.Grid(column_spacing=16, row_spacing=12); s.e = {}
        for i, (k, t, ph) in enumerate((('complet', 'Ton nom', 'Alex Dupont'), ('nom', "Nom d'utilisateur", 'alex'), ('mdp', 'Mot de passe', ''), ('mdp2', 'Confirmation', ''), ('machine', "Nom de l'ordinateur", 'givre'))):
            e = Gtk.Entry(hexpand=True, placeholder_text=ph, visibility=not k.startswith('mdp')); e.connect('activate', lambda *_: s.suivant()); s.e[k] = e; g.attach(texte(t), 0, i, 1, 1); g.attach(e, 1, i, 1, 1)
        s.e['machine'].set_text('givre'); s.auto = Gtk.CheckButton(label='Ouvrir ma session sans demander le mot de passe'); g.attach(s.auto, 1, 5, 1, 1)
        def propose(e):
            import unicodedata
            m = (e.get_text().split() or [''])[0]; s.e['nom'].set_text(re.sub(r'[^a-z0-9-]', '', unicodedata.normalize('NFD', m).encode('ascii', 'ignore').decode().lower())[:30])
        s.e['complet'].connect('changed', propose); b.pack_start(g, False, False, 0); return b
    def p_resume(s): b = s.tete('dialog-warning', 'Dernière vérification', 'Rien n\'a encore été modifié.'); s.res = texte(''); s.res.get_style_context().add_class('carte'); b.pack_start(s.res, False, False, 0); s.ok = Gtk.CheckButton(); s.okl = texte(''); s.ok.add(s.okl); b.pack_start(s.ok, False, False, 0); return b
    def resume(s):
        d = s.choix; s.res.set_text(f'Disque : {d["modele"] or "Disque"} {d["taille"]} ({d["nom"]})\nContenu actuel : {d["contenu"] or "vide"}\nUtilisateur : {s.e["nom"].get_text()}\nOrdinateur : {s.e["machine"].get_text()}\nClavier : {s.clav.get_active_text()}\nFuseau : {s.zone.get_active_text()}')
        s.okl.set_text(f"J'ai compris que tout le contenu de {d['nom']} sera effacé définitivement."); s.ok.set_active(False)
    def suivant(s, *_):
        v = {k: e.get_text().strip() if not k.startswith('mdp') else e.get_text() for k, e in s.e.items()}; e = ''
        if s.i == 3:
            if not re.fullmatch(r'[a-z][a-z0-9-]{0,30}', v['nom']): e = "Le nom d'utilisateur doit commencer par une lettre minuscule, sans accent ni espace."
            elif v['nom'] == 'live' or subprocess.run(['getent', 'passwd', v['nom']], capture_output=True).returncode == 0 or subprocess.run(['getent', 'group', v['nom']], capture_output=True).returncode == 0: e = "Ce nom d'utilisateur est réservé. Choisis-en un autre."
            elif not v['mdp']: e = 'Choisis un mot de passe.'
            elif v['mdp'] != v['mdp2']: e = 'Les deux mots de passe sont différents.'
            elif not re.fullmatch(r'[a-z][a-z0-9-]{0,30}', v['machine']): e = "Le nom de l'ordinateur : lettres minuscules, chiffres et tirets."
        if s.i == 4 and not s.ok.get_active(): e = 'Coche la case pour confirmer.'
        if e: return s.err.set_text(e)
        if s.i == 4: return s.lancer(v)
        s.va(s.i+1)
    def p_travail(s):
        b = s.tete('givre', 'Installation en cours', "N'éteins pas l'ordinateur."); s.bar = Gtk.ProgressBar(show_text=True, margin_top=30); b.pack_start(s.bar, False, False, 0); s.ast = texte(ASTUCES[0]); s.ast.get_style_context().add_class('carte'); s.ast.set_margin_top(40); b.pack_start(s.ast, False, False, 0); return b
    def lancer(s, v):
        s.travail = True; s.va(5); n = [0]
        def tourne(): n[0] += 1; s.ast.set_text(ASTUCES[n[0] % len(ASTUCES)]); return s.travail
        GLib.timeout_add_seconds(12, tourne); net = lambda t: re.sub(r'[\r\n:,]', ' ', t)
        ent = f'DISQUE={s.choix["nom"]}\nNOM={v["nom"]}\nCOMPLET={net(v["complet"])}\nMACHINE={v["machine"]}\nCLAVIER={s.clav.get_active_id()}\nFUSEAU={s.zone.get_active_id()}\nCONNEXION={int(s.auto.get_active())}\nMDP={v["mdp"]}\n'
        def f():
            dern = ''
            try:
                p = subprocess.Popen(INST + ['--graphique'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); p.stdin.write(ent); p.stdin.close()
                for l in p.stdout:
                    m = re.match(r'(\d+)% (.*)', l)
                    if m: GLib.idle_add(lambda a=int(m[1]), t=m[2]: (s.bar.set_fraction(a/100), s.bar.set_text(f'{t} {a} %')) and False)
                    elif l.strip(): dern = (dern + l)[-900:]
                code = p.wait()
            except OSError as e: code, dern = 1, str(e)
            GLib.idle_add(s.finir, code, dern)
        threading.Thread(target=f, daemon=True).start()
    def finir(s, code, d):
        s.travail = False
        if code: s.fic.set_text("L'installation a échoué"); s.fid.set_text(d.strip() + '\n\nJournal complet : /var/log/givre-installer.log')
        s.va(6)
    def p_fin(s):
        b = boite(True, 18, valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER); b.pack_start(icone('givre', 110), False, False, 0); s.fic = texte('GivreOS est installé !', 'grand'); s.fic.set_xalign(.5); s.fid = texte("Retire la clé USB ou l'ISO au redémarrage."); s.fid.set_xalign(.5); b.pack_start(s.fic, False, False, 0); b.pack_start(s.fid, False, False, 0)
        h = boite(False, 12, halign=Gtk.Align.CENTER)
        for t, f in (('Rester ici', lambda *_: s.destroy()), ('Redémarrer', lambda *_: subprocess.run(['systemctl', 'reboot']))): k = Gtk.Button(label=t); k.connect('clicked', f); h.pack_start(k, False, False, 0)
        b.pack_start(h, False, False, 0); return b
if __name__ == '__main__': GLib.set_prgname('givre-installateur'); Installateur(); Gtk.main()
