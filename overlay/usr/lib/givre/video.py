#!/usr/bin/python3
"""Intros, fonds animes et ecran de veille de GivreOS (lecture par mpv).
video.py intro [nom] [--forcer] | fond | veille"""
import glob, os, random, subprocess, sys
sys.path.insert(0, '/usr/lib/givre')
import reglages as R
MPV = ['mpv', '--no-config', '--no-terminal', '--no-osc', '--no-input-default-bindings', '--osd-level=0', '--cursor-autohide=always', '--vo=gpu,x11', '--hwdec=auto-safe', '--really-quiet', '--framedrop=vo', '--panscan=1']
def leger():
    """Sans vraie carte graphique (machine virtuelle, pilote de secours), le processeur calcule tout : on lui en demande moins."""
    p = {os.path.basename(os.path.realpath(d)) for d in glob.glob('/sys/class/drm/card*/device/driver')}
    return not p - {'virtio_gpu', 'virtio-pci', 'vmwgfx', 'vboxvideo', 'qxl', 'bochs-drm', 'bochs', 'cirrus', 'cirrus-qemu', 'simpledrm', 'simple-framebuffer', 'efi-framebuffer', 'hyperv_drm'}
RAPIDE = ['--vo=x11', '--sws-scaler=fast-bilinear', '--sws-fast=yes', '--zimg-fast=yes', '--vd-lavc-fast', '--vd-lavc-skiploopfilter=all', '--vd-lavc-threads=0', '--framedrop=decoder+vo']
def intro(nom=None, forcer=False):
    c = R.lire(); nom = nom or c['intro']
    if not forcer and (nom == 'aucune' or (c['intro_quand'] == 'premiere' and c['intro_vue'])): return
    perso = os.path.isfile(nom); noms = [os.path.basename(f)[:-4] for f in glob.glob(R.INTROS+'/*.mp4')]
    if nom == 'surprise': nom = random.choice(noms)
    f = nom if perso else f'{R.INTROS}/{nom}.mp4'
    if not os.path.exists(f): return
    k = '/tmp/givre-intro-%d.conf' % os.getuid(); fd = os.open(k, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w') as g: g.write(''.join(f'{t} quit\n' for t in ('ANY_UNICODE', 'SPACE', 'ENTER', 'ESC', 'MBTN_LEFT', 'MBTN_RIGHT', 'BS', 'TAB')))
    son = [] if c['sons'] else ['--no-audio']
    try: subprocess.run(MPV + (RAPIDE if leger() else []) + son + ['--fs', '--ontop', '--no-border', '--geometry=100%x100%+0+0', '--force-window=immediate', '--volume=80', '--length=30', f'--input-conf={k}', '--', f], timeout=36 if perso else 20)
    except (OSError, subprocess.TimeoutExpired): pass
    if not forcer: R.ecrire(intro_vue=True)
def fond():
    import gi, signal
    gi.require_version('Gtk', '3.0'); gi.require_version('GdkX11', '3.0')
    from gi.repository import Gtk, Gdk, GdkX11, GLib
    f = f"{R.ANIMES}/{R.lire()['fond_anime']}.mp4"
    if not os.path.exists(f): return
    e = Gdk.Screen.get_default(); w = Gtk.Window(type_hint=Gdk.WindowTypeHint.DESKTOP, decorated=False, skip_taskbar_hint=True, skip_pager_hint=True, accept_focus=False, title='Fond animé GivreOS')
    w.set_keep_below(True); w.stick(); w.move(0, 0); w.set_default_size(e.get_width(), e.get_height()); w.show_all(); x = w.get_window().get_xid()
    p = subprocess.Popen(MPV + (RAPIDE if leger() else []) + ['--no-audio', '--loop-file=inf', '--no-input-cursor', f'--wid={x}', '--', f]); arret = lambda *_: (p.terminate(), Gtk.main_quit())
    e.connect('size-changed', lambda *_: w.resize(e.get_width(), e.get_height()))
    for s in (signal.SIGTERM, signal.SIGINT): GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, s, arret)
    GLib.timeout_add_seconds(2, lambda: p.poll() is None or arret() and False); Gtk.main()
def veille():
    v = sorted(glob.glob(R.ANIMES+'/*.mp4')); random.shuffle(v); w = os.environ.get('XSCREENSAVER_WINDOW')
    os.execvp('mpv', MPV + ['--no-audio', '--loop-playlist=inf', *([f'--wid={int(w, 0)}'] if w else ['--fs']), *v])
if __name__ == '__main__':
    a = sys.argv[1:] or ['intro']
    if a[0] == 'intro': intro(next((x for x in a[1:] if x[0] != '-'), None), '--forcer' in a)
    elif a[0] == 'fond': fond()
    elif a[0] == 'veille': veille()
