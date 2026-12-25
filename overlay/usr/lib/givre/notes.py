#!/usr/bin/python3
"""Notes adhesives de GivreOS."""
import json, os, sys, time, gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib
F = os.path.expanduser('~/.config/givre/notes.json'); COUL = (('#bfeaf7', '#0c2a3a'), ('#ffe7a8', '#3a2b05'), ('#ffc9cf', '#42121a'), ('#cdf3d3', '#0d3318'), ('#dccfff', '#24124a'))
N = []
def sauve(*_): os.makedirs(os.path.dirname(F), exist_ok=True); open(F+'.t', 'w').write(json.dumps([n.etat() for n in N], ensure_ascii=False)); os.replace(F+'.t', F); return False
class Note(Gtk.Window):
    def __init__(s, t='', c=0, x=None, y=None, w=260, h=230):
        super().__init__(title='Note', default_width=w, default_height=h, skip_taskbar_hint=True, icon_name='givre'); s.c = c; N.append(s); s.set_titlebar(hb := Gtk.HeaderBar(show_close_button=False)); s.css = Gtk.CssProvider()
        for ic, tip, f, d in (('list-add-symbolic', 'Nouvelle note', lambda *_: Note(c=(s.c+1) % 5) and sauve(), 0), ('applications-graphics-symbolic', 'Couleur', s.couleur, 0), ('user-trash-symbolic', 'Supprimer', s.suppr, 1)):
            k = Gtk.Button.new_from_icon_name(ic, Gtk.IconSize.MENU); k.set_relief(Gtk.ReliefStyle.NONE); k.set_tooltip_text(tip); k.connect('clicked', f); (hb.pack_end if d else hb.pack_start)(k)
        s.v = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, left_margin=14, right_margin=14, top_margin=10, bottom_margin=10); s.b = s.v.get_buffer(); s.b.set_text(t); s.b.connect('changed', lambda *_: GLib.timeout_add(500, sauve)); d = Gtk.ScrolledWindow(); d.add(s.v); s.add(d)
        for z in (s, hb, s.v, *hb.get_children()): z.get_style_context().add_provider(s.css, 900)
        s.peint(); x is not None and s.move(x, y); s.connect('configure-event', lambda *_: GLib.timeout_add(800, sauve) and False); s.connect('delete-event', lambda *_: sauve() or Gtk.main_quit()); s.show_all()
    def peint(s): a, b = COUL[s.c]; s.css.load_from_data(f'* {{ background: {a}; color: {b}; caret-color: {b}; border: none; box-shadow: none; font-size: 15px; -gtk-icon-shadow: none; text-shadow: none; }} text {{ background: {a}; }} button:hover {{ background: shade({a}, .9); }}'.encode())
    def couleur(s, *_): s.c = (s.c+1) % 5; s.peint(); sauve()
    def suppr(s, *_):
        if s.etat()['t'].strip():
            d = Gtk.MessageDialog(transient_for=s, modal=True, buttons=Gtk.ButtonsType.YES_NO, text='Supprimer cette note ?'); r = d.run(); d.destroy()
            if r != Gtk.ResponseType.YES: return
        N.remove(s); s.hide(); sauve(); N or Gtk.main_quit()
    def etat(s): (x, y), (w, h) = s.get_position(), s.get_size(); return dict(t=s.b.get_text(*s.b.get_bounds(), True), c=s.c, x=x, y=y, w=w, h=h)
if __name__ == '__main__':
    GLib.set_prgname('givre-notes')
    try: L = json.load(open(F))
    except Exception: L = []
    [Note(**n) for n in L] or Note('Écris ici. Tout est enregistré automatiquement.'); Gtk.main()
