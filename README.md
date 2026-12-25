# GivreOS 2.0

Distribution Linux en français, basée sur les paquets d'Ubuntu 24.04 LTS (noyau 7.0, bureau Xfce).

![Bureau de GivreOS](givreos-bureau.png)

## Télécharger

**[Télécharger GivreOS sur le site](https://castelog836-art.github.io/givreos/)** : l'ISO complète (1,4 Go) en un seul fichier.

Autre possibilité : le dossier [ISO COMPILED](ISO%20COMPILED), avec l'ISO en morceaux et un script qui l'assemble.

Pour PC et Mac Intel 64 bits, en BIOS ou UEFI. Pas de version ARM (Mac M1 et suivants, Raspberry Pi).

SHA-256 : `ff30c06063949456502145de51e914dd14eccc8eff322c37c80b12f4c6ad77ae`

## Nouveautés de la version 2.0

- **Installateur graphique** : clavier, fuseau, disque, compte, progression.
- **Centre GivreOS** : 6 thèmes, 8 fonds d'écran, 3 dispositions (classique, dock, minimal), neige, widget, flou, lumière nocturne, sons.
- **Boutique** : 61 applis en un clic (Steam, Discord, Firefox, Blender, Prism Launcher...), depuis Ubuntu ou Flathub.
- **Entretien** : mises à jour, nettoyage, pilotes NVIDIA, sauvegardes Timeshift, pare-feu actif par défaut.
- **Logiciels inclus** : LibreOffice, GIMP, VLC, Geany, KeePassXC, enregistreur d'écran, scanner, imprimantes, jeux.
- **Descente givrée** : un petit jeu de ski créé pour GivreOS.
- **Commande `givre`** : `givre maj`, `givre installer steam`, `givre neige on`, `givre aide`...
- Noyau Linux 7.0, mémoire compressée (zram), mode jeu (GameMode, MangoHud).

Raccourcis : touche Windows (menu), Win+C (Centre), Win+B (Boutique), Win+T (terminal), Win+L (verrouiller), Win+flèches (ranger les fenêtres).

![Centre GivreOS](givreos-centre.png)

## Dans une machine virtuelle (Parallels, VirtualBox, VMware, QEMU...)

1. Crée une VM **Linux / Ubuntu (64-bit)** : 2 Go de RAM au minimum (4 conseillés), disque virtuel de 20 Go.
2. Choisis `givreos-2.0-amd64.iso` comme DVD et démarre.
3. L'installateur s'ouvre tout seul. Suis les étapes, puis éjecte l'ISO au redémarrage.

Tout est ensuite enregistré sur le disque virtuel.

**VirtualBox :** mets la mémoire vidéo à 128 Mo et garde le contrôleur graphique VMSVGA. Les additions
invité sont déjà installées. Si l'installation automatique est proposée, coche « Skip Unattended Installation ».
Un Mac M1 ou plus récent ne peut pas lancer cette version (processeur ARM).

## Sur une clé USB

Il faut une clé d'au moins 8 Go. **Tout son contenu sera effacé.**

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
