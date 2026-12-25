#!/bin/bash
# GivreOS - script de construction de l'ISO.
# A lancer en root sur Ubuntu 24.04 (ou Debian recent) : sudo ./build.sh
# Paquets requis : debootstrap squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin
#                  grub-common mtools dosfstools python3-cairo python3-numpy librsvg2-bin rsync
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" = 0 ] || { echo "Lance ce script avec sudo."; exit 1; }
. ./commun.sh
R=$PWD/work/rootfs
OV=$PWD/overlay
trap umount_all EXIT
etape() { echo; echo "=== $* ==="; }

if [ ! -f work/.paquets ]; then
  etape "Systeme de base"
  mkdir -p work
  [ -e "$R/usr/bin/apt" ] || debootstrap --variant=minbase \
      --components=main,universe,restricted,multiverse noble "$R" "$MIRROR"
fi
monter_tout
if [ ! -f work/.paquets ]; then
  etape "Paquets"
  paquets
  touch work/.paquets
fi
etape "Personnalisation"
[ -f overlay/usr/share/backgrounds/givre/givre.png ] || ${PYTHON:-python3} art/fond.py overlay
[ -f overlay/usr/share/backgrounds/givre/aube.jpg ] || ${PYTHON:-python3} art/fonds.py overlay
personnaliser
etape "Nettoyage"
nettoyer
etape "Image ISO"
rm -rf work/iso; mkdir -p work/iso/live work/iso/boot/grub
cp "$R"/boot/vmlinuz-* work/iso/live/vmlinuz
cp "$R"/boot/initrd.img-* work/iso/live/initrd
mksquashfs "$R" work/iso/live/filesystem.squashfs -noappend -comp ${COMP:-xz} -b 1M -no-progress \
  -wildcards -e 'proc/*' 'sys/*' 'dev/*' 'run/*' 'tmp/*'
cp iso/grub.cfg work/iso/boot/grub/grub.cfg
( cd work/iso && find live -type f -exec sha256sum {} + > SHA256SUMS )
faire_iso work/iso "$PWD/givreos-$VERSION-amd64.iso" 10240
