# GivreOS 8.1

Distribution Linux en français, basée sur les paquets d'Ubuntu 24.04 LTS (noyau 7.0, bureau Xfce).

![Bureau de GivreOS](givreos-bureau.png)

## Télécharger

**[Télécharger GivreOS sur le site](https://castelog836-art.github.io/givreos/)** : l'ISO complète (8,8 Go) en un seul fichier.

Autre possibilité : le dossier [ISO COMPILED](ISO%20COMPILED), avec l'ISO en morceaux et un script qui l'assemble (17,7 Go libres nécessaires).

Pour PC et Mac Intel 64 bits, en BIOS ou UEFI. Pas de version ARM (Mac M1 et suivants, Raspberry Pi).

SHA-256 : `3d25e6b95a3e76f0a53ed98f422e2f93b6909b55d59f564afe1eb8e472f990a8`

## Passer de la 8.0 à la 8.1 sans réinstaller

Ouvre un terminal (Windows + T) et colle :

```
cd /tmp && wget https://castelog836-art.github.io/givreos/apt/givreos-systeme_8.1_all.deb && sudo apt update && sudo apt install ./givreos-systeme_8.1_all.deb
```

Ensuite, les prochaines versions arrivent avec le bouton **Mettre à jour** (Centre GivreOS, puis Entretien).

## Nouveautés de la version 8.1

- **Correctifs de sécurité automatiques réparés** : avant, ils ne s'installaient jamais seuls.
- **Mises à jour de GivreOS sans réinstaller**, avec un message quand elles sont prêtes.
- Une mise à jour ne se bloque plus sur une question cachée, et GivreOS garde son nom.
- Le chargeur de démarrage du disque suit les mises à jour.
- Intro et fonds animés plus légers sans carte graphique.
- Bouton **Réparer** et bouton **Quoi de neuf**.

`paquet.sh` fabrique le paquet `givreos-systeme` et le dépôt APT du site.

## Nouveautés de la version 8.0

- **Flocon, le manchot** : il se promène, glisse et dort en bas de ton écran. Clique dessus ou porte-le (Centre GivreOS, puis Effets).
- **FlightGear**, simulateur de vol, et **TORCS**, course automobile.
- **Deux jeux maison** : Labyrinthe de glace et Avalanche.
- **Boîte à outils** : unités, code QR, mots de passe, couleurs.
- **Calibre** pour les livres, **Mixxx** pour mixer, **Hydrogen** pour les rythmes, **Marble** pour explorer le globe.
- **Deux intros** : Néon et Fête, avec feu d'artifice.

![Flocon, le manchot de GivreOS](givreos-manchot.png)

## Nouveautés de la version 6.0

- **Grands jeux** : 0 A.D., Warzone 2100, Battle for Wesnoth, Hedgewars, Colobot, LinCity, Teeworlds, Pingus, Frozen Bubble.
- **Apprendre et créer** : Stellarium, Scratch 1.4, Tux Paint et ses tampons, TuxMath, MuseScore, Scribus, Sweet Home 3D.
- **Ludothèque** (Windows + J) : tous les jeux au même endroit.
- **Enregistreur d'écran** : tout l'écran ou une zone, avec le son.
- **Lecture à voix haute** (Windows + H) : lit le texte sélectionné, en cinq langues.
- **Deux intros** : Espace et Océan.

![Ludothèque de GivreOS](givreos-ludotheque.png)

## Nouveautés de la version 3.1

- **Compatibilité 32 et 64 bits** : le système est en 64 bits et ouvre aussi les programmes 32 bits.
- **Programmes Windows** : double-clic sur un `.exe` ou un `.msi`, en 32 ou 64 bits (avec Wine ; certains ne marchent pas).
- **AppImage** : double-clic pour les lancer.
- **Mon ordinateur** : ce que ton PC sait faire, profils d'énergie, test de vitesse.
- **Recherche rapide** (Windows + Espace) : applis, fichiers, calculs, Internet.
- **Horloge** : alarmes, chronomètre, minuteur, heures du monde.
- **Clic droit sur un fichier** : convertir en JPG, PNG, PDF, MP4 ou MP3, réduire, tourner, empreinte SHA-256.
- **Deux jeux** : Serpent de glace et Quatre glaçons.
- **Mes réglages** : export et import du bureau, des thèmes et des notes.
- **Menu de démarrage** : test de la mémoire, et explication claire si la machine est réglée en 32 bits.

![Programmes Windows dans GivreOS](givreos-windows.png)

## Nouveautés de la version 3.0

- **Cinq intros animées avec musique** à l'ouverture de la session : Cristal, Aurore, Vitesse, Rétro et Chalet. Tu peux aussi mettre ta propre vidéo, ou les couper.
- **Démarrage animé** : cristal qui grandit sous la neige, et menu de démarrage illustré.
- **Fonds d'écran animés** et écran de veille assorti, fond qui suit l'heure du jour.
- **Visite de bienvenue** et guide hors connexion.
- **Applis maison** : Ambiance (sons naturels, six musiques, minuteur), Notes, Météo.
- **Jeux maison** : Hockey sur glace (seul ou à deux), Casse-glace, Mémoire de glace, Descente givrée.
- **Déjà installés** : Blender, Krita, GIMP, Inkscape, Kdenlive, OBS, Audacity, LMMS, darktable, Godot, LibreOffice, VLC, Wine, Java, Node.js, compilateurs C et C++.
- **Jeux inclus** : SuperTuxKart, Extreme Tux Racer, Luanti, OpenTTD, X-Moto, Neverball, GCompris, échecs, sudoku...
- Polices pour presque toutes les langues, et micrologiciels NVIDIA.

![Choix de l'intro](givreos-centre.png)

## Construction en couches

`build-plus.sh` ajoute les nouveautés dans une seconde couche, sans toucher à la base de la 3.0.

## Aussi dans GivreOS

- **Installateur graphique** en cinq écrans.
- **Centre GivreOS** : 6 thèmes, 8 fonds d'écran, 3 dispositions, neige, horloge, flou, lumière nocturne, sons.
- **Boutique** : 61 applis en un clic, depuis Ubuntu ou Flathub.
- **Entretien** : mises à jour, nettoyage, pilotes, sauvegardes Timeshift, pare-feu actif par défaut.
- **Commande `givre`** : `givre aide` liste tout.

Raccourcis : touche Windows (menu), Win+C (Centre), Win+B (Boutique), Win+T (terminal), Win+L (verrouiller), Win+flèches (ranger les fenêtres).

## Dans une machine virtuelle (Parallels, VirtualBox, VMware, QEMU...)

1. Crée une VM **Linux / Ubuntu (64-bit)** : 4 Go de RAM, disque virtuel de 60 Go.
2. Choisis `givreos-8.1-amd64.iso` comme DVD et démarre.
3. L'installateur s'ouvre tout seul. Suis les étapes, puis éjecte l'ISO au redémarrage.

Tout est ensuite enregistré sur le disque virtuel.

**VirtualBox :** mets la mémoire vidéo à 128 Mo et garde le contrôleur graphique VMSVGA. Les additions
invité sont déjà installées. Si l'installation automatique est proposée, coche « Skip Unattended Installation ».
Un Mac M1 ou plus récent ne peut pas lancer cette version (processeur ARM).

## Sur une clé USB

Il faut une clé d'au moins 16 Go (32 Go conseillés). **Tout son contenu sera effacé.**

1. Écris l'ISO avec [balenaEtcher](https://etcher.balena.io), ou Rufus en mode **Image DD**.
2. Démarre l'ordinateur sur la clé (touche F12, F11, F9 ou Échap ; touche Option sur un Mac).
3. Choisis ton clavier dans le menu.

Au premier démarrage, Givre crée un espace de stockage dans la place libre de la clé. Fichiers,
réglages et logiciels installés y sont gardés, et la clé fonctionne d'un ordinateur à l'autre.

La session de la clé s'ouvre sans mot de passe : ne laisse pas traîner une clé qui contient des
documents privés. Pour un système protégé par mot de passe, utilise l'installation ci-dessous.

## Installation sur un disque

Icône **Installer GivreOS** sur le bureau. Le disque choisi est effacé **en entier** : pas de
double démarrage avec Windows ou macOS. On peut aussi viser une deuxième clé USB.

## Mac Intel avec puce T2 (2018-2020)

- Démarre avec Cmd+R, puis Utilitaire de sécurité au démarrage : **Aucune sécurité** et
  **Autoriser le démarrage depuis un support externe**. À remettre ensuite si tu n'utilises plus la clé.
- Branche un clavier et une souris USB : le clavier et le trackpad internes, le son et le Wi-Fi internes
  ne fonctionnent pas avec le noyau standard.
- N'installe pas Givre sur le disque interne : macOS serait effacé.

## Si ça coince

- Écran noir : choisis « Affichage de secours » dans le menu.
- Clavier : `sudo givre-clavier fr` (ou `ch:fr`, `us`, `be`), puis redémarre.
- Mises à jour : `sudo apt update && sudo apt upgrade`.

## Reconstruire ou modifier la distribution

Sur Ubuntu 24.04, dans le dossier des sources : `sudo ./build.sh`

- `build.sh` : liste des logiciels et fabrication de l'ISO
- `overlay/` : fichiers ajoutés au système (thème, installateur, réglages)
- `iso/grub.cfg` : menu de démarrage
- `art/fond.py` : fond d'écran et logo

## Thème et licences

- Icônes et curseurs GivreOS : packs GivreOS 1.0 fournis par l'auteur du projet.
- GivreOS-Base : icônes KDE Breeze (LGPL-3+), licences dans `overlay/usr/share/icons/GivreOS-Base/`.
- Thème de fenêtres : dérivé de Greybird (GPL-2+), recoloré par `art/theme.py`.
- Le système est assemblé à partir des paquets d'Ubuntu 24.04, sans lien officiel avec Ubuntu ou Canonical.
