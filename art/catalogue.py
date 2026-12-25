"""Catalogue de la Boutique GivreOS -> overlay/usr/share/givre/catalogue.json"""
import json,sys
C={'Internet':'''firefox|Firefox|Le navigateur libre de Mozilla|flatpak|org.mozilla.firefox
chromium|Chromium|Navigateur rapide, base de Chrome|flatpak|org.chromium.Chromium
thunderbird|Thunderbird|Courriel, agenda et contacts|flatpak|org.mozilla.Thunderbird
discord|Discord|Discussions et vocal entre amis|flatpak|com.discordapp.Discord
telegram|Telegram|Messagerie rapide|flatpak|org.telegram.desktop
signal|Signal|Messagerie chiffrée|flatpak|org.signal.Signal
transmission|Transmission|Téléchargement de torrents|apt|transmission-gtk
filezilla|FileZilla|Transfert de fichiers FTP|apt|filezilla
remmina|Remmina|Bureau à distance|apt|remmina''',
'Jeux':'''steam|Steam|La plus grande boutique de jeux PC|flatpak|com.valvesoftware.Steam
heroic|Heroic|Jeux Epic Games et GOG|flatpak|com.heroicgameslauncher.hgl
lutris|Lutris|Tous tes jeux au même endroit|flatpak|net.lutris.Lutris
prism|Prism Launcher|Lanceur Minecraft avec mods|flatpak|org.prismlauncher.PrismLauncher
bottles|Bottles|Lance des logiciels Windows|flatpak|com.usebottles.bottles
supertuxkart|SuperTuxKart|Course de karts en 3D|apt|supertuxkart
supertux|SuperTux|Jeu de plateforme avec Tux|apt|supertux
extremetux|Extreme Tux Racer|Descente à toute vitesse sur la glace|apt|extremetuxracer
luanti|Luanti|Monde de blocs libre (ex-Minetest)|apt|minetest
wesnoth|Battle for Wesnoth|Stratégie fantastique au tour par tour|apt|wesnoth
openttd|OpenTTD|Bâtis ton empire de transports|apt|openttd
xonotic|Xonotic|Jeu de tir rapide en arène|flatpak|org.xonotic.Xonotic
zeroad|0 A.D.|Stratégie historique en temps réel|apt|0ad
retroarch|RetroArch|Émulateur multi-consoles|flatpak|org.libretro.RetroArch''',
'Création':'''inkscape|Inkscape|Dessin vectoriel et logos|apt|inkscape
krita|Krita|Peinture numérique|apt|krita
blender|Blender|Modélisation et animation 3D|flatpak|org.blender.Blender
blockbench|Blockbench|Modèles 3D pour Minecraft|flatpak|net.blockbench.Blockbench
darktable|darktable|Développement de photos|apt|darktable
audacity|Audacity|Enregistrement et montage audio|apt|audacity
lmms|LMMS|Composition de musique|apt|lmms
kdenlive|Kdenlive|Montage vidéo|apt|kdenlive
obs|OBS Studio|Enregistrement et diffusion en direct|apt|obs-studio
godot|Godot|Moteur de jeux 2D et 3D|flatpak|org.godotengine.Godot''',
'Développement':'''vscodium|VSCodium|VS Code sans télémétrie|flatpak|com.vscodium.codium
vscode|Visual Studio Code|L'éditeur de Microsoft|flatpak|com.visualstudio.code
outils-c|Compilateurs C et C++|GCC, G++, Make et GDB|apt|build-essential gdb cmake
java|Java 21|Kit de développement Java|apt|openjdk-21-jdk
node|Node.js|JavaScript côté serveur|apt|nodejs npm
python-dev|Python complet|pip, venv et IDLE|apt|python3-pip python3-venv idle3
arduino|Arduino IDE|Programmation de cartes Arduino|flatpak|cc.arduino.IDE2
docker|Docker|Conteneurs|apt|docker.io
qemu|Machines virtuelles|Virt-manager et QEMU|apt|virt-manager qemu-system-x86''',
'Multimédia':'''spotify|Spotify|Musique en streaming|flatpak|com.spotify.Client
strawberry|Strawberry|Lecteur et bibliothèque musicale|apt|strawberry
mpv|mpv|Lecteur vidéo léger|apt|mpv
handbrake|HandBrake|Conversion de vidéos|apt|handbrake
kodi|Kodi|Centre multimédia pour la télé|apt|kodi''',
'Bureautique et études':'''onlyoffice|ONLYOFFICE|Compatible avec les fichiers Microsoft|flatpak|org.onlyoffice.desktopeditors
obsidian|Obsidian|Prise de notes reliées|flatpak|md.obsidian.Obsidian
xournal|Xournal++|Notes manuscrites et PDF|apt|xournalpp
geogebra|GeoGebra|Géométrie et maths|flatpak|org.geogebra.GeoGebra
gcompris|GCompris|Activités éducatives pour enfants|apt|gcompris-qt
stellarium|Stellarium|Planétarium|apt|stellarium
anki|Anki|Cartes mémoire pour réviser|flatpak|net.ankiweb.Anki''',
'Outils':'''gparted|GParted|Gestion des partitions|apt|gparted
bleachbit|BleachBit|Nettoyage approfondi|apt|bleachbit
flameshot|Flameshot|Captures d'écran annotées|apt|flameshot
wine|Wine|Lance des programmes Windows|apt|wine
btop|btop|Moniteur système en terminal|apt|btop
clamav|ClamTk|Analyse antivirus|apt|clamtk
flatseal|Flatseal|Permissions des applis Flatpak|flatpak|com.github.tchx84.Flatseal'''}
L=[]
for cat,t in C.items():
    for l in t.splitlines():
        i,n,d,k,p=l.split('|'); L.append(dict(id=i,nom=n,desc=d,cat=cat,type=k,paquets=p.split()))
assert len({x['id'] for x in L})==len(L)
json.dump(L,open(sys.argv[1]+'/usr/share/givre/catalogue.json','w'),ensure_ascii=False,indent=1); print(len(L),'applis')
print(*[p for x in L if x['type']=='apt' for p in x['paquets']],file=open('/tmp/apts','w'))
