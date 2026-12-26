#!/bin/bash
# GivreOS : ISO en deux couches. La base (filesystem.squashfs d'une ISO precedente) reste identique,
# les nouveautes vont dans live/givre-plus.squashfs. Bien plus rapide que build.sh, et la mise en ligne est courte.
# sudo ./build-plus.sh ISO-DE-BASE preparer|emballer
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"; . ./commun.sh
C=${COUCHE:-$PWD/work/plus}; OV=$PWD/overlay; R=$C/m
case $2 in
preparer)
  mkdir -p $C/{iso,base,up,wk,m}
  mountpoint -q $C/base || { mount -o loop,ro "$1" $C/iso; mount -o loop,ro $C/iso/live/filesystem.squashfs $C/base; }
  mountpoint -q $R || mount -t overlay givre -o lowerdir=$C/base,upperdir=$C/up,workdir=$C/wk $R
  monter_tout; trap umount_all EXIT
  printf '#!/bin/sh\nexit 101\n' > $R/usr/sbin/policy-rc.d; chmod +x $R/usr/sbin/policy-rc.d
  rm -f $R/etc/resolv.conf; cp /etc/resolv.conf $R/etc/resolv.conf
  inroot dpkg --add-architecture i386; inroot apt-get update; installer_paquets "${PKGS_PLUS[@]}"
  personnaliser; nettoyer;;
emballer)
  umount $R
  python3 art/couche.py $C/base $C/up
  D=$C/arbre; mkdir -p $D/live $D/boot/grub
  ln -f $PWD/work/iso/live/{vmlinuz,initrd,filesystem.squashfs} $D/live/
  mksquashfs $C/up $D/live/givre-plus.squashfs -noappend -comp ${COMP:-xz} -b 1M -no-progress
  cp iso/grub.cfg iso/32bits.cfg $D/boot/grub/
  mount -t overlay givre -o ro,lowerdir=$C/up:$C/base $R
  cp $R/boot/memtest86+x64.bin $D/boot/memtest.bin; cp $R/boot/memtest86+x64.efi $D/boot/memtest.efi
  ( cd $D && find live -type f -exec sha256sum {} + > SHA256SUMS )
  faire_iso $D "$PWD/givreos-$VERSION-amd64.iso" 10240; umount $R;;
esac
