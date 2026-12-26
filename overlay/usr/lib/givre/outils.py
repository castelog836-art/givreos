#!/usr/bin/python3
"""Outils GivreOS : outils.py pc | windows [fichier] | appimage fichier | recherche | horloge [--sonne texte]"""
import ast, json, math, operator, os, re, shutil, struct, subprocess, sys, time, unicodedata; sys.path.insert(0, '/usr/lib/givre')
import centre as C, reglages as R
from mesure import coeur
from centre import Gtk, Gdk, GLib, Pango, boite, texte, icone, carte, fil
from gi.repository import Gio
def style(plus=b''): p = Gtk.CssProvider(); p.load_from_data(C.CSS + plus); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p, 600)
def lire(f, d=''):
    try: return open(f, errors='replace').read()
    except OSError: return d
def bouton(t, f, *a, **k): b = Gtk.Button(label=t, valign=Gtk.Align.CENTER, **k); b.connect('clicked', lambda _: f(*a)); return b
def dire(w, t, sous='', oui=None):
    d = Gtk.MessageDialog(transient_for=w, modal=True, text=t, secondary_text=sous or None, window_position=Gtk.WindowPosition.CENTER)
    if oui: d.add_buttons('Annuler', 0, oui, 1); d.set_default_response(1)
    else: d.add_buttons('Fermer', 1)
    r = d.run(); d.destroy(); return r == 1
def prog(ic, t, d, b):
    x = boite(True, 2, valign=Gtk.Align.CENTER); x.pack_start(texte(t), False, False, 0); x.pack_start(texte(d, 'sous'), False, False, 0); c = carte(icone(ic, 38), x)
    if b: c.pack_end(b, False, False, 0)
    return c

# ---------------------------------------------------------------- Mon ordinateur
V2 = {'cx16', 'lahf_lm', 'popcnt', 'sse4_1', 'sse4_2', 'ssse3'}; V3 = V2 | {'avx', 'avx2', 'bmi1', 'bmi2', 'f16c', 'fma', 'abm', 'movbe', 'xsave'}; V4 = V3 | {'avx512f', 'avx512bw', 'avx512cd', 'avx512dq', 'avx512vl'}
def examen():
    cpu = lire('/proc/cpuinfo'); fl = set((re.search(r'^flags\s*:(.*)', cpu, re.M) or [0, ''])[1].split()); nom = (re.search(r'^model name\s*:\s*(.*)', cpu, re.M) or [0, '?'])[1]
    niv = 4 if V4 <= fl else 3 if V3 <= fl else 2 if V2 <= fl else 1; efi = os.path.isdir('/sys/firmware/efi')
    try: sb = open('/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c', 'rb').read()[-1] == 1
    except OSError: sb = False
    mem = int((re.search(r'MemTotal:\s*(\d+)', lire('/proc/meminfo')) or [0, 0])[1])/2**20; d = shutil.disk_usage('/'); vm = R.run('systemd-detect-virt'); vm = '' if vm == 'none' else vm
    gl = R.run('glxinfo', '-B'); rendu = (re.search(r'OpenGL renderer string: (.*)', gl) or [0, 'inconnu'])[1]; ver = (re.search(r'OpenGL core profile version string: ([\d.]+)', gl) or [0, '?'])[1]; logi = 'llvmpipe' in rendu or 'softpipe' in rendu
    vk = [l.split('=')[1].strip() for l in R.run('vulkaninfo', '--summary').splitlines() if 'deviceName' in l]; vkr = [v for v in vk if 'llvmpipe' not in v]
    i386 = 'i386' in R.run('dpkg', '--print-foreign-architectures') and os.path.exists('/usr/lib/i386-linux-gnu/libc.so.6'); wine = bool(shutil.which('wine'))
    virt = 'vmx' in fl or 'svm' in fl
    return [('Processeur', nom, f'{os.cpu_count()} cœurs logiques', True), ('Système 64 bits', 'Oui' if 'lm' in fl else 'Non', f'Niveau x86-64-v{niv} sur 4', 'lm' in fl), ('Programmes 32 bits', 'Oui' if i386 else 'Non', 'Anciens jeux et programmes Linux', i386),
        ('Programmes Windows', '32 et 64 bits' if wine and i386 else '64 bits' if wine else 'Non', "Avec Wine. Certains programmes ne marchent pas.", wine), ('Démarrage', 'UEFI' if efi else 'BIOS', 'Secure Boot actif' if sb else 'Secure Boot inactif', True),
        ('Mémoire', f'{mem:.1f} Go', 'Suffisant' if mem > 3.4 else 'Juste : 4 Go conseillés', mem > 3.4), ('Disque', f'{d.free/1e9:.0f} Go libres', f'sur {d.total/1e9:.0f} Go', d.free > 5e9),
        ('Affichage 3D', rendu, f'OpenGL {ver}' + (", calculé par le processeur : les jeux 3D seront lents" if logi else ''), not logi), ('Vulkan', vkr[0] if vkr else 'Non accéléré', 'Utilisé par les jeux récents', bool(vkr)),
        ('Machines virtuelles', 'Oui' if virt else 'Non', "Virtualisation du processeur" if virt else "À activer dans le BIOS si le processeur le permet", virt)] + ([('Tourne dans', vm, 'GivreOS est dans une machine virtuelle', True)] if vm else [])
def vitesse(dit):
    dit('Test du processeur (un cœur)...'); a = coeur(); dit('Test du processeur (tous les cœurs)...'); n = os.cpu_count()
    ps = [subprocess.Popen([sys.executable, '-c', "import sys; sys.path.insert(0, '/usr/lib/givre'); import mesure; print(mesure.coeur())"], stdout=subprocess.PIPE, text=True) for _ in range(n)]; b = sum(float(p.communicate()[0]) for p in ps)
    dit('Test de la mémoire...'); x = bytearray(64 << 20); t = time.perf_counter(); [bytes(x) for _ in range(6)]; m = 6*64/1024/(time.perf_counter()-t)
    dit('Test du disque...'); f = os.path.expanduser('~/.cache/givre-test'); os.makedirs(os.path.dirname(f), exist_ok=True); blo = os.urandom(8 << 20); t = time.perf_counter()
    try:
        with open(f, 'wb') as h:
            for _ in range(24): h.write(blo)
            h.flush(); os.fsync(h.fileno())
        d = 192/(time.perf_counter()-t)
    except OSError: d = 0
    finally:
        if os.path.exists(f): os.remove(f)
    return a, b, m, d
class PC(Gtk.Window):
    def __init__(s):
        super().__init__(title='Mon ordinateur', default_width=860, default_height=680, icon_name='computer'); style(); s.rap = []
        b = boite(True, 14, border_width=26); h = boite(False, 12); h.pack_start(texte('Mon ordinateur', 'titre'), True, True, 0); h.pack_end(bouton('Copier le rapport', s.copier), False, False, 0); b.pack_start(h, False, False, 0)
        s.g = Gtk.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True); s.g.attach(texte('Examen en cours...', 'sous'), 0, 0, 1, 1); b.pack_start(s.g, False, False, 0)
        s.prof = boite(True, 10); b.pack_start(s.prof, False, False, 0); s.res = texte('Processeur, mémoire et disque, en 10 secondes environ.', 'sous'); s.kv = bouton('Lancer le test', s.test); x = boite(True, 2, valign=Gtk.Align.CENTER); x.pack_start(texte('Test de vitesse'), False, False, 0); x.pack_start(s.res, False, False, 0); c = carte(icone('utilities-system-monitor', 38), x); c.pack_end(s.kv, False, False, 0); b.pack_start(c, False, False, 0)
        d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(b); s.add(d); s.connect('destroy', Gtk.main_quit); s.show_all(); s.profils(); fil(lambda: GLib.idle_add(s.montre, examen()))
    def montre(s, l):
        s.rap = l; [s.g.remove(w) for w in s.g.get_children()]
        for i, (a, v, d, ok) in enumerate(l):
            x = boite(True, 1); x.pack_start(texte(a, 'sous'), False, False, 0); t = texte(v); t.set_markup(f'<b>{GLib.markup_escape_text(v)}</b>'); x.pack_start(t, False, False, 0); x.pack_start(texte(d, 'sous'), False, False, 0)
            s.g.attach(carte(icone('emblem-default' if ok else 'dialog-warning', 26), x), i % 2, i//2, 1, 1)
        s.g.show_all(); return False
    def copier(s): Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text('\n'.join(f'{a} : {v} ({d})' for a, v, d, _ in s.rap), -1); dire(s, 'Rapport copié.', 'Colle-le où tu veux avec Ctrl+V.')
    def profils(s):
        [s.prof.remove(w) for w in s.prof.get_children()]; N = {'power-saver': 'Économie', 'balanced': 'Équilibré', 'performance': 'Performances'}; L = re.findall(r'^\s*(\*?)\s*([a-z-]+):\s*$', R.run('powerprofilesctl', 'list'), re.M)
        if not L: return
        k = boite(False, 6, valign=Gtk.Align.CENTER); k.get_style_context().add_class('linked')
        for act, n in reversed(L):
            b = bouton(N.get(n, n), lambda n: (R.run('powerprofilesctl', 'set', n), s.profils()), n); act and b.get_style_context().add_class('suggested-action'); k.pack_start(b, False, False, 0)
        s.prof.pack_start(prog('system-run', 'Énergie', "Économie prolonge la batterie. Performances accélère les jeux.", k), False, False, 0); s.prof.show_all()
    def test(s):
        s.kv.set_sensitive(False)
        def f():
            try: a, b, m, d = vitesse(lambda t: GLib.idle_add(s.res.set_text, t)); t = f'Un cœur : {a*10:.0f} points. Tous les cœurs : {b*10:.0f} points. Mémoire : {m:.1f} Go/s. Écriture disque : {d:.0f} Mo/s.'
            except Exception as e: t = f'Le test a échoué : {e}'
            GLib.idle_add(s.res.set_text, t); GLib.idle_add(s.kv.set_sensitive, True)
        fil(f)

# ---------------------------------------------------------------- Programmes Windows et AppImage
def bits(f):
    """32 ou 64 d'apres l'en-tete PE, None si ce n'est pas un programme Windows."""
    try:
        with open(f, 'rb') as h:
            if h.read(2) != b'MZ': return None
            h.seek(0x3c); h.seek(struct.unpack('<I', h.read(4))[0])
            if h.read(4) != b'PE\0\0': return 16
            return {0x14c: 32, 0x8664: 64, 0xaa64: 'ARM'}.get(struct.unpack('<H', h.read(2))[0], 32)
    except (OSError, struct.error): return None
WP = os.path.expanduser('~/.wine')
class Windows(Gtk.Window):
    def __init__(s, f=None):
        super().__init__(title='Programmes Windows', default_width=640, icon_name='application-x-executable', window_position=Gtk.WindowPosition.CENTER); style(); s.set_default_icon_name('application-x-executable')
        b = boite(True, 12, border_width=26); b.pack_start(texte('Programmes Windows', 'titre'), False, False, 0); b.pack_start(texte("Ouvre des fichiers .exe et .msi, en 32 et 64 bits. Beaucoup de programmes marchent, pas tous. Les jeux avec anti-triche refusent souvent de démarrer.", 'sous'), False, False, 0)
        for ic, t, d, l, g in (('document-open', 'Ouvrir un programme', 'Choisis un fichier .exe ou .msi.', 'Choisir...', s.choisir), ('folder', 'Disque C:', 'Les fichiers des programmes installés.', 'Ouvrir', lambda: s.avec(lambda: R.lancer('thunar', WP + '/drive_c'))),
            ('edit-delete', 'Désinstaller', 'Liste des programmes Windows installés.', 'Ouvrir', lambda: s.avec(lambda: R.lancer('wine', 'uninstaller'))), ('preferences-system', 'Réglages', "Version de Windows, affichage et son.", 'Ouvrir', lambda: s.avec(lambda: R.lancer('winecfg'))),
            ('system-software-install', 'Composants', "Ajoute des éléments manquants (Visual C++, .NET, polices) avec Winetricks.", 'Ouvrir', lambda: s.avec(lambda: R.lancer('xfce4-terminal', '--hold', '-x', 'winetricks', '--gui')) if shutil.which('zenity') else dire(s, 'Zenity est nécessaire.', 'Installe-le avec : givre installer zenity'))):
            b.pack_start(prog(ic, t, d, bouton(l, g, width_request=110)), False, False, 0)
        s.etat = texte('', 'sous'); s.roue = Gtk.Spinner(); h = boite(False, 10); h.pack_start(s.roue, False, False, 0); h.pack_start(s.etat, True, True, 0); b.pack_start(h, False, False, 0); s.add(b); s.connect('destroy', Gtk.main_quit); s.show_all(); f and GLib.idle_add(s.ouvrir, f)
    def avec(s, suite):
        """Prepare le dossier Windows la premiere fois, puis continue."""
        if os.path.exists(WP + '/system.reg'): suite(); return
        s.etat.set_text('Première utilisation : préparation, une minute environ...'); s.roue.start()
        def f():
            try: ok = subprocess.run(['wineboot', '-i'], env={**os.environ, 'WINEDLLOVERRIDES': 'mscoree,mshtml=', 'WINEDEBUG': '-all'}, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600).returncode == 0; subprocess.run(['wineserver', '-w'], timeout=120)
            except (OSError, subprocess.TimeoutExpired): ok = os.path.exists(WP + '/system.reg')
            def fin(): s.roue.stop(); s.etat.set_text('Prêt.' if ok else 'La préparation a échoué. Vérifie la place libre, puis réessaie.'); ok and suite(); return False
            GLib.idle_add(fin)
        fil(f)
    def choisir(s):
        d = Gtk.FileChooserDialog(title='Choisir un programme Windows', transient_for=s, action=Gtk.FileChooserAction.OPEN); d.add_buttons('Annuler', Gtk.ResponseType.CANCEL, 'Ouvrir', Gtk.ResponseType.OK); f = Gtk.FileFilter(); f.set_name('Programmes Windows'); [f.add_pattern(p) for p in ('*.exe', '*.EXE', '*.msi', '*.MSI')]; d.add_filter(f); r = d.run(); n = d.get_filename(); d.destroy()
        if r == Gtk.ResponseType.OK: s.ouvrir(n)
    def ouvrir(s, f):
        f = os.path.abspath(f); n = bits(f); msi = f.lower().endswith('.msi')
        if n is None and not msi: dire(s, "Ce fichier n'est pas un programme Windows."); return False
        if n == 'ARM': dire(s, 'Ce programme est fait pour les PC ARM.', 'Cherche une version « x64 » ou « x86 ».'); return False
        if not dire(s, f'Lancer « {os.path.basename(f)} » ?', ('Installateur Windows.' if msi else f'Programme Windows {n} bits.') + "\nIl aura accès à tes fichiers : ne lance que ce dont tu connais l'origine.", 'Lancer'): return False
        def go():
            s.etat.set_text(f'« {os.path.basename(f)} » se lance...'); p = subprocess.Popen(['wine', 'msiexec', '/i', f] if msi else ['wine', f], cwd=os.path.dirname(f), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env={**os.environ, 'WINEDEBUG': '-all'})
            GLib.timeout_add(1500, lambda: (p.poll() is None and s.etat.set_text(f'« {os.path.basename(f)} » est ouvert.') or p.poll() is None) or bool(s.etat.set_text(f'« {os.path.basename(f)} » est fermé.' if p.returncode == 0 else f"« {os.path.basename(f)} » s'est arrêté (code {p.returncode}).")))
        s.avec(go); return False
def appimage(f):
    style(); f = os.path.abspath(f); tete = open(f, 'rb').read(20)
    if tete[:4] != b'\x7fELF': return dire(None, "Ce fichier n'est pas une AppImage valide.", 'Télécharge-le à nouveau.')
    if struct.unpack('<H', tete[18:20])[0] not in (62, 3): return dire(None, "Cette AppImage n'est pas faite pour ce processeur.", 'Cherche une version « x86_64 » ou « amd64 ».')
    if dire(None, f'Lancer « {os.path.basename(f)} » ?', "Elle aura accès à tes fichiers : ne lance que ce dont tu connais l'origine.", 'Lancer'): os.chmod(f, os.stat(f).st_mode | 0o100); R.lancer(f)

# ---------------------------------------------------------------- Recherche rapide
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Mod: operator.mod, ast.USub: operator.neg, ast.UAdd: operator.pos}
def calcul(t):
    def v(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return n.value
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
            a, b = v(n.left), v(n.right)
            if abs(b) > 64 or abs(a) > 1e9: raise ValueError
            return a**b
        if isinstance(n, ast.BinOp): return OPS[type(n.op)](v(n.left), v(n.right))
        if isinstance(n, ast.UnaryOp): return OPS[type(n.op)](v(n.operand))
        if isinstance(n, ast.Call) and n.func.id in ('racine', 'sqrt') and len(n.args) == 1: return math.sqrt(v(n.args[0]))
        raise ValueError
    t = t.strip().rstrip('=')
    if len(t) > 80 or not re.search(r'\d', t) or not re.search(r'[-+*/^%x×÷(]', t): return None
    try: r = v(ast.parse(re.sub(r'(?<=[\d) ])[x×](?=[\d( ])', '*', t).replace('÷', '/').replace('^', '**').replace(',', '.'), mode='eval').body)
    except Exception: return None
    return f'{r:.10g}'.replace('.', ',') if isinstance(r, float) else str(r)
def nu(t): return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(c))
class Recherche(Gtk.Window):
    def __init__(s):
        super().__init__(title='Recherche', decorated=False, skip_taskbar_hint=True, window_position=Gtk.WindowPosition.CENTER_ALWAYS, default_width=640, resizable=False, icon_name='system-search'); style(b'.cherche { font-size: 24px; padding: 12px 16px; } .res row { padding: 9px 14px; border-radius: 8px; }')
        s.e = Gtk.Entry(placeholder_text='Appli, fichier, calcul...'); s.e.get_style_context().add_class('cherche'); s.l = Gtk.ListBox(); s.l.get_style_context().add_class('res'); b = boite(True, 8, border_width=12); b.pack_start(s.e, False, False, 0); b.pack_start(s.l, False, False, 0); s.add(b); s.set_size_request(640, -1)
        s.apps = [(nu(a.get_display_name()), nu(' '.join([a.get_description() or '', a.get_executable() or '', ' '.join(a.get_keywords() if hasattr(a, 'get_keywords') else [])])), a) for a in Gio.AppInfo.get_all() if a.should_show()]; s.fich = []; s.n = 0; fil(s.indexe)
        th = [(f'thème {v[1]}', 'preferences-desktop-theme', ['givre', 'theme', k]) for k, v in R.THEMES.items()]; s.act = th + [('Mettre à jour GivreOS', 'system-software-update', ['givre-centre', '--page', 'entretien']), ('Verrouiller', 'system-lock-screen', ['xflock4']), ('Éteindre ou redémarrer', 'system-shutdown', ['xfce4-session-logout']), ("Capture d'écran", 'org.xfce.screenshooter', ['flameshot', 'gui']), ('Neige sur le bureau', 'weather-snow', ['givre', 'neige', 'on']), ("Arrêter la neige", 'weather-snow', ['givre', 'neige', 'off'])]
        s.e.connect('changed', lambda *_: s.cherche()); s.e.connect('activate', lambda *_: s.lance(s.l.get_selected_row() or s.l.get_row_at_index(0))); s.l.connect('row-activated', lambda _, r: s.lance(r)); s.connect('key-press-event', s.touche); s.connect('destroy', Gtk.main_quit); s.connect('focus-out-event', lambda *_: s.destroy()); s.show_all(); s.l.hide(); s.present_with_time(Gdk.CURRENT_TIME)
    def indexe(s):
        h = os.path.expanduser('~'); r = []
        for d, ds, fs in os.walk(h):
            ds[:] = [x for x in ds if x[0] != '.' and x != 'node_modules'] if d[len(h):].count('/') < 6 else []; r += [(nu(x), d + '/' + x) for x in ds + fs if x[0] != '.']
            if len(r) > 60000: break
        def fin(): s.fich = r; s.e.get_text() and s.cherche(); return False
        GLib.idle_add(fin)
    def touche(s, _, e):
        k = Gdk.keyval_name(e.keyval)
        if k == 'Escape': s.destroy(); return True
        if k in ('Down', 'Up') and s.l.get_children():
            i = s.l.get_selected_row(); i = (i.get_index() if i else 0) + (1 if k == 'Down' else -1); r = s.l.get_row_at_index(max(0, min(len(s.l.get_children())-1, i))); s.l.select_row(r); return True
        return False
    def cherche(s):
        q = nu(s.e.get_text().strip()); [s.l.remove(w) for w in s.l.get_children()]; R_ = []
        if q:
            c = calcul(s.e.get_text())
            if c: R_.append(('accessories-calculator', f'= {c}', 'Entrée pour copier', ('copie', c)))
            m = sorted((0 if n.startswith(q) else 1 if ' ' + q in n else 2 if q in n else 3, n, i) for i, (n, d, _) in enumerate(s.apps) if q in n or (len(q) > 2 and q in d))
            for _, _, i in m[:5]: a = s.apps[i][2]; g = a.get_icon(); R_.append((g or 'application-x-executable', a.get_display_name(), a.get_description() or 'Application', ('app', a)))
            R_ += [(i, t[0].upper() + t[1:], 'Action GivreOS', ('cmd', x)) for t, i, x in s.act if len(q) > 1 and q in nu(t)][:3]
            f = sorted((0 if n.startswith(q) else 1, len(p), p) for n, p in s.fich if q in n) if len(q) > 1 else []
            R_ += [('folder' if os.path.isdir(p) else Gio.content_type_get_icon(Gio.content_type_guess(p)[0]), os.path.basename(p), os.path.dirname(p).replace(os.path.expanduser('~'), 'Dossier personnel', 1), ('fich', p)) for _, _, p in f[:5]]
            R_ = R_[:9] + [('internet-web-browser', f'Chercher « {s.e.get_text().strip()} » sur Internet', 'DuckDuckGo', ('web', s.e.get_text().strip()))]
        for ic, t, d, a in R_:
            h = boite(False, 14); i = icone(ic, 30) if isinstance(ic, str) else Gtk.Image.new_from_gicon(ic, Gtk.IconSize.DIALOG); i.set_pixel_size(30); x = boite(True, 0); [x.pack_start(w, False, False, 0) for w in (texte(t), texte(d, 'sous'))]
            for w in x.get_children(): w.set_line_wrap(False); w.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
            h.pack_start(i, False, False, 0); h.pack_start(x, True, True, 0); r = Gtk.ListBoxRow(); r.a = a; r.add(h); s.l.add(r)
        s.l.show_all() if R_ else s.l.hide(); R_ and s.l.select_row(s.l.get_row_at_index(0)); s.resize(640, 1)
    def lance(s, r):
        if not r: return
        k, a = r.a
        if k == 'copie': c = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD); c.set_text(a, -1); c.store()
        elif k == 'app': a.launch([], Gdk.Display.get_default().get_app_launch_context())
        elif k == 'cmd': R.lancer(*a)
        elif k == 'fich': R.lancer('xdg-open', a)
        else: import urllib.parse; R.lancer('xdg-open', 'https://duckduckgo.com/?q=' + urllib.parse.quote(a))
        s.destroy()

# ---------------------------------------------------------------- Horloge
FA = os.path.expanduser('~/.config/givre/alarmes.json')
def alarmes(l=None):
    if l is not None: os.makedirs(os.path.dirname(FA), exist_ok=True); open(FA + '.t', 'w').write(json.dumps(l, ensure_ascii=False)); os.replace(FA + '.t', FA); return l
    try: return json.load(open(FA))
    except (OSError, ValueError): return []
VILLES = (('Zurich', 'Europe/Zurich'), ('Londres', 'Europe/London'), ('New York', 'America/New_York'), ('Los Angeles', 'America/Los_Angeles'), ('Tokyo', 'Asia/Tokyo'), ('Sydney', 'Australia/Sydney'))
def sonne(t):
    style(); w = Gtk.Window(title='Horloge', resizable=False, width_request=420, border_width=30, window_position=Gtk.WindowPosition.CENTER, icon_name='accessories-clock'); w.set_keep_above(True); b = boite(True, 18); l = texte(t, 'grand', halign=Gtk.Align.CENTER); b.add(l); b.add(texte(time.strftime('%H:%M'), 'titre', halign=Gtk.Align.CENTER)); k = bouton('Arrêter', w.destroy); b.add(k); w.add(b); w.connect('destroy', Gtk.main_quit); w.show_all(); w.present(); n = [0]
    def bip(): R.jouer('complete'); n[0] += 1; return n[0] < 40
    bip(); GLib.timeout_add(1500, bip); Gtk.main()
class Horloge(Gtk.Window):
    def __init__(s):
        super().__init__(title='Horloge', default_width=620, default_height=520, icon_name='accessories-clock'); style(b'.chiffres { font-size: 64px; font-weight: 800; font-feature-settings: "tnum"; }'); s.p = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE); sw = Gtk.StackSwitcher(stack=s.p, halign=Gtk.Align.CENTER); b = boite(True, 18, border_width=24); b.pack_start(sw, False, False, 0); b.pack_start(s.p, True, True, 0); s.add(b)
        for n, t, w in (('monde', 'Monde', s.monde()), ('alarme', 'Alarmes', s.alarme()), ('chrono', 'Chronomètre', s.chrono()), ('minuteur', 'Minuteur', s.minuteur())): s.p.add_titled(w, n, t)
        s.connect('destroy', Gtk.main_quit); s.show_all(); GLib.timeout_add(50, s.tic)
    def monde(s):
        from zoneinfo import ZoneInfo; b = boite(True, 12); s.gros = texte('', 'chiffres', halign=Gtk.Align.CENTER); b.pack_start(s.gros, False, False, 0); g = Gtk.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True); s.v = []
        for i, (n, z) in enumerate(VILLES): l = texte('', 'titre'); g.attach(carte(texte(n), l, v=True), i % 3, i//3, 1, 1); s.v.append((l, ZoneInfo(z)))
        b.pack_start(g, False, False, 0); return b
    def alarme(s):
        b = boite(True, 12); h = boite(False, 8, halign=Gtk.Align.CENTER); a = Gtk.SpinButton.new_with_range(0, 23, 1); m = Gtk.SpinButton.new_with_range(0, 59, 1); a.set_value(7); [x.connect('output', lambda x: x.set_text(f'{x.get_value_as_int():02d}') or True) for x in (a, m)]; [x.set_wrap(True) for x in (a, m)]; n = Gtk.Entry(placeholder_text='Nom (facultatif)', max_length=40)
        for w in (a, Gtk.Label(label=':'), m, n, bouton('Ajouter', lambda: (alarmes(sorted(alarmes() + [dict(h=f'{a.get_value_as_int():02d}:{m.get_value_as_int():02d}', t=n.get_text().strip(), on=True)], key=lambda x: x['h'])), n.set_text(''), s.liste()))): h.pack_start(w, False, False, 0)
        b.pack_start(h, False, False, 0); s.la = boite(True, 8); d = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); d.add(s.la); b.pack_start(d, True, True, 0); b.pack_start(texte("Les alarmes sonnent chaque jour, même si cette fenêtre est fermée. L'ordinateur doit être allumé et ta session ouverte.", 'sous'), False, False, 0); s.liste(); return b
    def liste(s):
        [s.la.remove(w) for w in s.la.get_children()]; L = alarmes()
        for i, x in enumerate(L):
            sw = Gtk.Switch(active=x['on'], valign=Gtk.Align.CENTER)
            def chg(w, _, i=i): L[i]['on'] = w.get_active(); alarmes(L)
            sw.connect('notify::active', chg); c = carte(texte(x['h'], 'titre'), texte(x['t'] or 'Alarme')); c.pack_end(bouton('Supprimer', lambda i=i: (L.pop(i), alarmes(L), s.liste())), False, False, 0); c.pack_end(sw, False, False, 0); s.la.pack_start(c, False, False, 0)
        if not L: s.la.pack_start(texte('Aucune alarme.', 'sous', halign=Gtk.Align.CENTER), False, False, 20)
        s.la.show_all()
    def chrono(s):
        b = boite(True, 14); s.cd, s.ca, s.nt = None, 0, 0; s.ct = texte('00:00,00', 'chiffres', halign=Gtk.Align.CENTER); s.tours = Gtk.TextView(editable=False, cursor_visible=False, justification=Gtk.Justification.CENTER); h = boite(False, 8, halign=Gtk.Align.CENTER); val = lambda: s.ca + (time.monotonic()-s.cd if s.cd else 0); s.cval = val
        def go(): s.ca, s.cd = (val(), None) if s.cd else (s.ca, time.monotonic()); s.kc.set_label('Pause' if s.cd else 'Reprendre')
        def zero(): s.cd, s.ca, s.nt = None, 0, 0; s.kc.set_label('Démarrer'); s.tours.get_buffer().set_text('')
        def tour():
            if val(): s.nt += 1; q = s.tours.get_buffer(); q.insert(q.get_start_iter(), f'Tour {s.nt} : {s.fmt(val())}\n')
        s.kc = bouton('Démarrer', go); [h.pack_start(w, False, False, 0) for w in (s.kc, bouton('Tour', tour), bouton('Remettre à zéro', zero))]; b.pack_start(s.ct, False, False, 0); b.pack_start(h, False, False, 0); d = Gtk.ScrolledWindow(); d.add(s.tours); b.pack_start(d, True, True, 0); return b
    def fmt(s, t): return (f'{int(t)//3600}:' if t >= 3600 else '') + f'{int(t) % 3600//60:02d}:{int(t) % 60:02d},{int(t*100) % 100:02d}'
    def minuteur(s):
        b = boite(True, 16); s.fin = 0; s.mt = texte('05:00', 'chiffres', halign=Gtk.Align.CENTER); s.md = 300; b.pack_start(s.mt, False, False, 0); h = boite(False, 8, halign=Gtk.Align.CENTER)
        def met(m): s.fin = 0; s.md = m*60; s.km.set_label('Démarrer')
        def go():
            if s.fin: s.md = max(1, s.fin-time.monotonic()); s.fin = 0
            else: s.fin = time.monotonic()+s.md
            s.km.set_label('Pause' if s.fin else 'Démarrer')
        for m in (1, 3, 5, 10, 25, 60): h.pack_start(bouton(f'{m} min', met, m), False, False, 0)
        s.km = bouton('Démarrer', go, halign=Gtk.Align.CENTER); b.pack_start(h, False, False, 0); b.pack_start(s.km, False, False, 0); b.pack_start(texte('Laisse cette fenêtre ouverte (elle peut être réduite) pendant le décompte.', 'sous', halign=Gtk.Align.CENTER), False, False, 0); return b
    def tic(s):
        from datetime import datetime; s.gros.set_text(time.strftime('%H:%M:%S')); [l.set_text(datetime.now(z).strftime('%H:%M')) for l, z in s.v]; s.ct.set_text(s.fmt(s.cval())); r = s.md
        if s.fin:
            r = s.fin-time.monotonic()
            if r <= 0: s.fin = 0; s.md = r = 300; s.km.set_label('Démarrer'); R.lancer('givre-horloge', '--sonne', 'Minuteur terminé')
        r = math.ceil(r); s.mt.set_text((f'{r//3600}:' if r >= 3600 else '') + f'{r % 3600//60:02d}:{r % 60:02d}'); return True

if __name__ == '__main__':
    k, *a = sys.argv[1:] or ['pc']; GLib.set_prgname('givre-' + k); Gdk.set_program_class('givre-' + k)
    if k == 'appimage': a and appimage(a[0])
    elif k == 'horloge' and a[:1] == ['--sonne']: sonne(a[1] if len(a) > 1 and a[1] else 'Alarme')
    else: {'pc': PC, 'windows': lambda: Windows(*a[:1]), 'recherche': Recherche, 'horloge': Horloge}[k](); Gtk.main()
