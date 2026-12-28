#!/usr/bin/python3
"""Reglages du bureau GivreOS : theme, fond, disposition, effets. Utilise par le Centre et la commande givre."""
import json, os, re, shutil, signal, subprocess, sys, threading, time
CONF = os.path.expanduser('~/.config/givre/reglages.json')
FONDS = '/usr/share/backgrounds/givre'
THEMES = {  # nom : (theme GTK, titre, accent, accent clair, fond panneau)
    'glace': ('GivreOS', 'Glace', '#2380b8', '#81ecfc', (.035, .085, .15)),
    'aurore': ('GivreOS-Aurore', 'Aurore', '#1c8a63', '#7ff0c0', (.025, .105, .095)),
    'amethyste': ('GivreOS-Amethyste', 'Améthyste', '#7450c8', '#c9b1ff', (.08, .06, .16)),
    'corail': ('GivreOS-Corail', 'Corail', '#c04a5a', '#ffb0b4', (.14, .06, .09)),
    'soleil': ('GivreOS-Soleil', 'Soleil', '#a8690f', '#ffd27a', (.13, .09, .045)),
    'clair': ('GivreOS-Clair', 'Clair', '#1f78b0', '#1f78b0', (.05, .12, .20)),
}
INTROS = '/usr/share/givre/intros'; ANIMES = '/usr/share/givre/fonds-animes'
LISTE_INTROS = {'cristal': 'Cristal', 'aurore': 'Aurore', 'vitesse': 'Vitesse', 'retro': 'Rétro', 'chalet': 'Chalet', 'espace': 'Espace', 'ocean': 'Océan', 'neon': 'Néon', 'fete': 'Fête', 'surprise': 'Surprise', 'aucune': 'Aucune'}
LISTE_ANIMES = {'aucun': 'Aucun', 'neige-de-nuit': 'Neige de nuit', 'aurore': 'Aurore vivante', 'neige-de-jour': 'Neige de jour', 'neige-violette': 'Neige violette'}
DEFAUT = dict(intro='cristal', intro_quand='toujours', intro_vue=False, fond_anime='aucun', heure=False, theme='glace', fond='givre.png', disposition='classique', neige=False, widget=False, manchot=False, transparence=False, nuit=False, sons=True, avis=True, avis_vu='', bienvenue=False)
def lire():
    try: return {**DEFAUT, **json.load(open(CONF))}
    except (OSError, ValueError): return dict(DEFAUT)
def ecrire(**k):
    c = {**lire(), **k}; os.makedirs(os.path.dirname(CONF), exist_ok=True)
    with open(CONF + '.tmp', 'w') as f: json.dump(c, f, indent=1)
    os.replace(CONF + '.tmp', CONF); return c
def run(*a):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return ''
def xf(canal, prop, val, typ='string'): run('xfconf-query', '-c', canal, '-p', prop, '-n', '-t', typ, '-s', str(val))
def theme(nom):
    gtk, _, acc, clair, pan = THEMES[nom]; light = nom == 'clair'
    xf('xsettings', '/Net/ThemeName', gtk); xf('xfwm4', '/general/theme', gtk)
    run('gsettings', 'set', 'org.gnome.desktop.interface', 'color-scheme', 'default' if light else 'prefer-dark')
    run('gsettings', 'set', 'org.gnome.desktop.interface', 'gtk-theme', gtk)
    run('xfconf-query', '-c', 'xfce4-panel', '-p', '/panels/dark-mode', '-n', '-t', 'bool', '-s', 'true')
    xf('xsettings', '/Net/IconThemeName', 'GivreOS-Clair' if light else 'GivreOS')
    run('gsettings', 'set', 'org.gnome.desktop.interface', 'icon-theme', 'GivreOS-Clair' if light else 'GivreOS')
    run('xfconf-query', '-c', 'xfce4-panel', '-p', '/panels/panel-1/background-rgba', '-n', *sum((['-t', 'double', '-s', str(v)] for v in (*pan, .92)), []))
    m = lambda f, x: '#%02x%02x%02x' % tuple(min(255, int(c*255*f+x)) for c in pan)
    d = os.path.expanduser('~/.config/gtk-4.0'); os.makedirs(d, exist_ok=True)
    noms = dict(accent_bg_color=acc, accent_fg_color='#ffffff', accent_color=clair)
    if not light: noms.update(window_bg_color=m(1.35, 5), view_bg_color=m(1, 3), headerbar_bg_color=m(1.7, 7), headerbar_backdrop_color=m(1.35, 5), card_bg_color=m(2, 9),
        popover_bg_color=m(2, 9), dialog_bg_color=m(1.7, 7), sidebar_bg_color=m(1.2, 4), **{k: '#e9f3f8' for k in ('window_fg_color', 'view_fg_color', 'headerbar_fg_color')})
    with open(d + '/gtk.css', 'w') as f: f.write('/* ecrit par le Centre GivreOS */\n' + ''.join(f'@define-color {k} {v};\n' for k, v in noms.items()))
    c = ecrire(theme=nom)
    if c['widget']: widget(True)
def fond(chemin):
    if '/' not in chemin: chemin = f'{FONDS}/{chemin}'
    if not os.path.isfile(chemin): raise SystemExit('Image introuvable : ' + chemin)
    props = [p for p in run('xfconf-query', '-c', 'xfce4-desktop', '-l').split() if p.endswith('/last-image')]
    for e in re.findall(r'^(\S+) connected', run('xrandr'), re.M):
        for w in range(2): props.append(f'/backdrop/screen0/monitor{e}/workspace{w}/last-image')
    for p in sorted(set(props)):
        xf('xfce4-desktop', p, chemin); xf('xfce4-desktop', p.replace('last-image', 'image-style'), 5, 'int')
    ecrire(fond=chemin)
def tuer(nom):
    run('pkill', '-u', str(os.getuid()), '-x', nom)
def lancer(*a, log='/dev/null'):
    if shutil.which(a[0]):
        with open(log, 'w') as f: subprocess.Popen(a, stdin=subprocess.DEVNULL, stdout=f, stderr=f, start_new_session=True)
def disposition(nom):
    p = '/panels/panel-1/'
    pos, taille, cache = {'classique': ('p=8;x=0;y=0', 40, 0), 'dock': ('p=6;x=0;y=0', 32, 0), 'minimal': ('p=8;x=0;y=0', 40, 1)}[nom]
    xf('xfce4-panel', p + 'position', pos); xf('xfce4-panel', p + 'size', taille, 'uint'); xf('xfce4-panel', p + 'icon-size', 22 if taille == 40 else 18, 'uint'); xf('xfce4-panel', p + 'autohide-behavior', cache, 'uint')
    tuer('plank')
    if nom == 'dock':
        d = os.path.expanduser('~/.config/plank/dock1/launchers')
        if not os.path.isdir(d):
            os.makedirs(d)
            for i, a in enumerate(('thunar', 'org.gnome.Epiphany', 'xfce4-terminal', 'libreoffice-writer', 'gimp', 'vlc', 'givre-boutique', 'givre-centre')):
                for r in ('/usr/share/applications/', '/usr/local/share/applications/'):
                    if os.path.exists(r + a + '.desktop'):
                        open(f'{d}/{i}{a}.dockitem', 'w').write(f'[PlankDockItemPreferences]\nLauncher=file://{r}{a}.desktop\n'); break
        s = 'net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/'
        for k, v in (('theme', "'GivreOS'"), ('icon-size', '46'), ('zoom-enabled', 'true'), ('zoom-percent', '135'), ('hide-mode', "'intelligent'"), ('position', "'bottom'"),
                     ('dock-items', str([f for f in sorted(os.listdir(d)) if f.endswith('.dockitem')]))): run('gsettings', 'set', s, k, v)
        lancer('plank')
    ecrire(disposition=nom)
def neige(on):
    tuer('xsnow')
    if on: lancer('xsnow', '-noconfig', '-showbirds', '0', '-nomenu', '-nosanta', '-notrees', '-nometeors', '-moon', '0', '-aurora', '0', '-stars', '0', '-snowflakes', '70', '-sc', '#e4f7ff')
    ecrire(neige=on)
def widget(on):
    tuer('conky'); c = lire()
    if on:
        clair = '#eaf6fb' if c['theme'] == 'clair' else THEMES[c['theme']][3]
        t = open('/usr/share/givre/conky.conf').read().replace('@ACCENT@', clair.lstrip('#')); f = os.path.dirname(CONF) + '/conky.conf'
        os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(t); lancer('conky', '-c', f)
    ecrire(widget=on)
def transparence(on):
    tuer('picom'); xf('xfwm4', '/general/use_compositing', 'false' if on else 'true', 'bool')
    if on: time.sleep(.6); lancer('picom', '--config', '/usr/share/givre/picom.conf')
    ecrire(transparence=on)
def nuit(on):
    tuer('redshift'); run('redshift', '-x')
    if on: lancer('redshift', '-r', '-l', '46.8:8.2', '-t', '6500:3600')
    ecrire(nuit=on)
def sons(on):
    xf('xsettings', '/Net/SoundThemeName', 'givre')
    for p in ('EnableEventSounds', 'EnableInputFeedbackSounds'): xf('xsettings', '/Net/' + p, 'true' if on and p[6] == 'E' else 'false', 'bool')
    ecrire(sons=on)
def jouer(nom):
    f = f'/usr/share/sounds/givre/stereo/{nom}.wav'
    for l in ('pw-play', 'paplay', 'aplay'):
        if shutil.which(l): lancer(l, f); return
def intro(nom):
    ecrire(intro=nom)
def fond_anime(nom):
    run('pkill', '-u', str(os.getuid()), '-f', '^/usr/bin/python3 /usr/lib/givre/video.py fond'); ecrire(fond_anime=nom)
    if nom != 'aucun': lancer('/usr/bin/python3', '/usr/lib/givre/video.py', 'fond')
def selon_heure():
    h = time.localtime().tm_hour; return 'aube.jpg' if 6 <= h < 9 else 'plein-jour.jpg' if 9 <= h < 17 else 'lac-du-soir.jpg' if 17 <= h < 20 else 'givre.png' if 20 <= h < 23 else 'pleine-lune.jpg'
def heure(on):
    """Fond d'ecran qui suit l'heure du jour."""
    ecrire(heure=on)
    if on: fond(selon_heure())
GARDE = ('givre', 'xfce4', 'plank', 'gtk-3.0', 'gtk-4.0', 'Thunar')
def exporter(f):
    import tarfile; d = os.path.expanduser('~/.config')
    try:
        with tarfile.open(f + '.tmp', 'w:gz') as t: [t.add(f'{d}/{n}', n, filter=lambda m: m if m.isfile() or m.isdir() else None) for n in GARDE if os.path.isdir(f'{d}/{n}')]
        os.replace(f + '.tmp', f); return 'Réglages enregistrés dans ' + f
    except OSError as e: return f"L'enregistrement a échoué : {e.strerror}"
def importer(f):
    import tarfile; d = os.path.expanduser('~/.config')
    try:
        with tarfile.open(f, 'r:gz') as t:
            l = t.getmembers()
            if not l or any(m.name.split('/')[0] not in GARDE or not (m.isfile() or m.isdir()) for m in l): return "Ce fichier n'est pas une sauvegarde de réglages GivreOS."
            exporter(os.path.expanduser('~/reglages-avant.givre')); t.extractall(d, members=l, filter='data')
        run('pkill', '-KILL', '-u', str(os.getuid()), '-x', 'xfconfd'); return 'Réglages importés. Ferme ta session puis rouvre-la pour les voir.'
    except (EOFError, tarfile.TarError): return "Ce fichier n'est pas une sauvegarde de réglages GivreOS."
    except OSError as e: return f"L'import a échoué : {e.strerror or e}"
def manchot(on):
    ecrire(manchot=on); run('pkill', '-u', str(os.getuid()), '-f', '/usr/lib/givre/manchot.py')
    if on: lancer('python3', '/usr/lib/givre/manchot.py')
def maj_pretes():
    """(nombre de paquets, dont securite, nouvelle version de GivreOS ou '') d'apres les listes deja telechargees."""
    try: s = subprocess.run(['nice', 'apt-get', '-s', '-o', 'Debug::NoLocking=1', 'full-upgrade'], env={**os.environ, 'LC_ALL': 'C'}, capture_output=True, text=True, timeout=300).stdout
    except (OSError, subprocess.TimeoutExpired): return 0, 0, ''
    l = [x for x in s.splitlines() if x.startswith('Inst ')]
    g = next((re.search(r'\((\S+)', x) for x in l if x.startswith('Inst givreos-systeme ')), None); return len(l), sum('-security' in x for x in l), g[1] if g else ''
def previens():
    c = lire(); jour = time.strftime('%F')
    if not c['avis'] or c['avis_vu'] == jour: return
    n, sec, g = maj_pretes()
    if not n: return
    ecrire(avis_vu=jour); t = f'GivreOS {g} est prêt' if g else f'{n} mise{"s" * (n > 1)} à jour prête{"s" * (n > 1)}'; d = f'Dont {sec} de sécurité.' if sec else 'À installer quand tu veux.'
    try: r = subprocess.run(['notify-send', '-a', 'GivreOS', '-i', 'system-software-update', '-t', '30000', '-A', 'maj=Mettre à jour', t, d], capture_output=True, text=True, timeout=600).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return
    if r == 'maj': lancer('givre-centre', '--page', 'entretien')
BASCULES = dict(avis=lambda on: ecrire(avis=on), manchot=manchot, heure=heure, neige=neige, widget=widget, transparence=transparence, nuit=nuit, sons=sons)
def session():
    """Au debut de la session : relance ce que l'utilisateur a active."""
    c = lire(); lancer('xcape', '-e', 'Super_L=Alt_L|F1')
    if c['sons']: sons(True); jouer('desktop-login')
    time.sleep(2)
    if c['disposition'] == 'dock': lancer('plank')
    for n in ('transparence', 'neige', 'widget', 'nuit', 'manchot'):
        if c[n]: BASCULES[n](True)
    if c['fond_anime'] != 'aucun': fond_anime(c['fond_anime'])
    live = 'boot=live' in open('/proc/cmdline').read()
    if not c['bienvenue'] and not live: ecrire(bienvenue=True); time.sleep(2); lancer('givre-bienvenue')
    n = 0; vu = time.strftime('%H:%M')
    while True:   # une petite tache de fond : les alarmes, et le fond qui suit l'heure
        time.sleep(10); n += 1
        if n % 2160 == 18 and not live: threading.Thread(target=previens, daemon=True).start()   # apres 3 minutes, puis toutes les 6 heures
        h = time.strftime('%H:%M')
        if h != vu:
            vu = h
            try: l = json.load(open(os.path.dirname(CONF) + '/alarmes.json'))
            except (OSError, ValueError): l = []
            for a in l:
                if a.get('on') and a.get('h') == h: lancer('givre-horloge', '--sonne', a.get('t') or 'Alarme')
        if n % 60 == 0:
            c = lire()
            if c['heure'] and os.path.basename(c['fond']) != selon_heure(): fond(selon_heure())
def main(a):
    if a == ['session']: return session()
    if a[:1] in (['exporter'], ['importer']) and len(a) == 2: return print({'exporter': exporter, 'importer': importer}[a[0]](os.path.abspath(a[1])))
    k, v = (a + ['', ''])[:2]
    if k == 'theme' and v in THEMES: theme(v)
    elif k == 'fond' and v: fond(v)
    elif k == 'disposition' and v in ('classique', 'dock', 'minimal'): disposition(v)
    elif k == 'intro' and v == 'voir': lancer('/usr/bin/python3', '/usr/lib/givre/video.py', 'intro', '--forcer')
    elif k == 'intro' and (v in LISTE_INTROS or os.path.isfile(v)): intro(os.path.abspath(v) if os.path.isfile(v) else v)
    elif k == 'anime' and v in LISTE_ANIMES: fond_anime(v)
    elif k in BASCULES and v in ('on', 'off'): BASCULES[k](v == 'on')
    else:
        aide = {'theme': ', '.join(THEMES), 'fond': ', '.join(sorted(os.listdir(FONDS))), 'disposition': 'classique, dock, minimal', 'intro': ', '.join(LISTE_INTROS) + ', voir, ou un fichier vidéo', 'anime': ', '.join(LISTE_ANIMES)}
        raise SystemExit(f'Valeurs possibles pour {k} : {aide.get(k, "on, off")}')
if __name__ == '__main__': main(sys.argv[1:])
