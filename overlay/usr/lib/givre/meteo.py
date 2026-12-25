#!/usr/bin/python3
"""Meteo sur 7 jours (donnees Open-Meteo, sans compte)."""
import json, os, sys, time, urllib.parse, urllib.request; sys.path.insert(0, '/usr/lib/givre')
import centre as C
from centre import Gtk, Gdk, GLib, boite, texte, icone, carte, fil
F = os.path.expanduser('~/.config/givre/meteo.json')
def ciel(k): return ('Ciel dégagé', 'weather-clear') if k == 0 else ('Quelques nuages', 'weather-few-clouds') if k < 3 else ('Couvert', 'weather-overcast') if k == 3 else ('Brouillard', 'weather-fog') if k < 50 else ('Neige', 'weather-snow') if k in (71, 73, 75, 77, 85, 86) else ('Orage', 'weather-storm') if k >= 95 else ('Pluie', 'weather-showers')
def web(u, **q):
    with urllib.request.urlopen(urllib.request.Request(u+'?'+urllib.parse.urlencode(q), headers={'User-Agent': 'GivreOS-Meteo/3.0'}), timeout=12) as r: return json.load(r)
class Meteo(Gtk.Window):
    def __init__(s):
        super().__init__(title='Météo', default_width=680, default_height=520, icon_name='weather-few-clouds'); p = Gtk.CssProvider(); p.load_from_data(C.CSS+b'.temp { font-size: 62px; font-weight: 800; }'); Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p, 600)
        s.e = Gtk.SearchEntry(placeholder_text='Ville, puis Entrée'); s.e.connect('activate', lambda e: s.cherche(e.get_text())); s.b = boite(True, 14); b = boite(True, 16, border_width=26); b.pack_start(s.e, False, False, 0); b.pack_start(s.b, True, True, 0); s.add(b); s.connect('destroy', Gtk.main_quit); s.show_all()
        try: s.charge(json.load(open(F)))
        except Exception: s.dire('Tape le nom de ta ville pour voir la météo.')
    def vide(s): [s.b.remove(x) for x in s.b.get_children()]
    def dire(s, t): s.vide(); s.b.pack_start(texte(t, 'sous'), False, False, 0); s.b.show_all(); return False
    def cherche(s, q):
        if not q.strip(): return
        s.dire('Recherche...')
        def f():
            try:
                r = web('https://geocoding-api.open-meteo.com/v1/search', name=q.strip(), count=1, language='fr').get('results')
                if not r: return GLib.idle_add(s.dire, 'Ville introuvable. Vérifie le nom.')
                v = dict(nom=r[0]['name'], pays=r[0].get('country', ''), lat=r[0]['latitude'], lon=r[0]['longitude']); os.makedirs(os.path.dirname(F), exist_ok=True); json.dump(v, open(F, 'w')); GLib.idle_add(s.charge, v)
            except Exception: GLib.idle_add(s.dire, 'Impossible de joindre le service météo. Vérifie ta connexion.')
        fil(f)
    def charge(s, v):
        def f():
            try: d = web('https://api.open-meteo.com/v1/forecast', latitude=v['lat'], longitude=v['lon'], current='temperature_2m,apparent_temperature,weather_code,wind_speed_10m,relative_humidity_2m', daily='weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max', timezone='auto', forecast_days=7); GLib.idle_add(s.montre, v, d)
            except Exception: GLib.idle_add(s.dire, 'Impossible de joindre le service météo. Vérifie ta connexion.')
        fil(f); return False
    def montre(s, v, d):
        s.vide(); a = d['current']; t, ic = ciel(a['weather_code']); h = boite(False, 22); h.pack_start(icone(ic, 104), False, False, 0); x = boite(True, 0); x.pack_start(texte(f"{v['nom']}, {v['pays']}", 'titre'), False, False, 0); x.pack_start(texte(f"{a['temperature_2m']:.0f} °C", 'temp'), False, False, 0); x.pack_start(texte(f"{t}. Ressenti {a['apparent_temperature']:.0f} °C, vent {a['wind_speed_10m']:.0f} km/h, humidité {a['relative_humidity_2m']} %"), False, False, 0); h.pack_start(x, True, True, 0); s.b.pack_start(h, False, False, 0); g = Gtk.Grid(column_spacing=8, column_homogeneous=True); D = d['daily']
        for i, j in enumerate(D['time']):
            c = boite(True, 6); c.get_style_context().add_class('carte'); tm = time.strptime(j, '%Y-%m-%d'); n = "Auj." if i == 0 else ('Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim')[tm.tm_wday]
            for w in (Gtk.Label(label=n), icone(ciel(D['weather_code'][i])[1], 40), Gtk.Label(label=f"{D['temperature_2m_max'][i]:.0f}°"), texte(f"{D['temperature_2m_min'][i]:.0f}°", 'sous', halign=Gtk.Align.CENTER), texte(f"{D['precipitation_probability_max'][i] or 0} %", 'sous', halign=Gtk.Align.CENTER)): c.pack_start(w, False, False, 0)
            g.attach(c, i, 0, 1, 1)
        s.b.pack_start(g, False, False, 0); s.b.pack_start(texte('Dernière ligne : risque de pluie ou de neige. Données : Open-Meteo.com', 'sous'), False, False, 0); s.b.show_all(); return False
if __name__ == '__main__': GLib.set_prgname('givre-meteo'); Meteo(); Gtk.main()
