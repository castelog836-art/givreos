#!/bin/bash
# GivreOS : ISO en couches. Chaque couche deja publiee reste identique (les morceaux en ligne resservent),
# les nouveautes vont dans une couche de plus. Bien plus rapide que build.sh.
#   sudo ./build-plus.sh preparer NOM filesystem.squashfs [givre-plus.squashfs ...]   (de la plus ancienne a la plus recente)
#   sudo ./build-plus.sh emballer NOM            ex. : NOM=givre-plus2 (l'ordre alphabetique fait l'ordre des couches)
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"; . ./commun.sh
C=${COUCHE:-$PWD/work/couches}; OV=$PWD/overlay; R=$C/m; NOM=$2; D=$C/arbre
bas(){ local s="" f; for f in $(ls $C/bas | LC_ALL=C sort -r); do s="$s:$C/bas/$f"; done; echo "${s#:}"; }
case $1 in
preparer)
  mkdir -p $C/{bas,up,wk,m} $D/live; n=0
  for f in "${@:3}"; do n=$((n+1)); mkdir -p $C/bas/$n; mountpoint -q $C/bas/$n || mount -o loop,ro "$f" $C/bas/$n; ln -f "$f" $D/live/ 2>/dev/null || true; done
  mountpoint -q $R || mount -t overlay givre -o lowerdir=$(bas),upperdir=$C/up,workdir=$C/wk $R
  monter_tout; trap umount_all EXIT
  printf '#!/bin/sh\nexit 101\n' > $R/usr/sbin/policy-rc.d; chmod +x $R/usr/sbin/policy-rc.d
  rm -f $R/etc/resolv.conf; cp /etc/resolv.conf $R/etc/resolv.conf
  rm -f $R/etc/apt/sources.list.d/givreos.sources # remis par le paquet, sans dependre du site pendant la construction
  inroot dpkg --add-architecture i386; inroot apt-get update; installer_paquets "${PKGS_PLUS[@]}" "${PKGS_PLUS2[@]}"
  inroot apt-get full-upgrade -y -o Dpkg::Options::=--force-confold </dev/null
  ./paquet.sh $C/apt; cp $C/apt/*.deb $R/tmp/; inroot sh -c 'apt-get install -y -o Dpkg::Options::=--force-confmiss -o Dpkg::Options::=--force-confnew --reinstall --allow-downgrades /tmp/givreos-systeme_*.deb; rm /tmp/givreos-systeme_*.deb'
  personnaliser; nettoyer;;
emballer)
  umount $R; mkdir -p $C/vide; mount -t overlay givre -o ro,lowerdir=$C/vide:$(bas) $R
  python3 art/couche.py $R $C/up; umount $R
  # l'initrd ne change pas d'une couche a l'autre : inutile de le stocker deux fois
  [ "$(ls $C/bas | wc -l)" = 1 ] || rm -f $C/up/boot/initrd.img-*
  mkdir -p $D/live $D/boot/grub; ln -f $PWD/work/iso/live/{vmlinuz,initrd} $D/live/
  mksquashfs $C/up $D/live/$NOM.squashfs -noappend -comp ${COMP:-xz} -b 1M -no-progress
  cp iso/grub.cfg iso/32bits.cfg $D/boot/grub/
  mount -t overlay givre -o ro,lowerdir=$C/up:$(bas) $R
  cp $R/boot/memtest86+x64.bin $D/boot/memtest.bin; cp $R/boot/memtest86+x64.efi $D/boot/memtest.efi
  ( cd $D && find live -type f -exec sha256sum {} + > SHA256SUMS )
  faire_iso $D "$PWD/givreos-$VERSION-amd64.iso" 10240; umount $R;;
esac
