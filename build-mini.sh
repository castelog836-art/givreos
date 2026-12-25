#!/bin/bash
# Mini-ISO de GivreOS : contient seulement l'installateur, le systeme est telecharge.
# A lancer apres build.sh (reutilise work/rootfs) : sudo ./build-mini.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" = 0 ] || { echo "Lance ce script avec sudo."; exit 1; }
. ./commun.sh
BASE=$PWD/work/rootfs; S=$PWD/work/mini; R=$S/m
umount -Rl "$R" 2>/dev/null || true; umount "$S" 2>/dev/null || true
mkdir -p "$S"; mount -t tmpfs tmpfs "$S"; mkdir -p "$S"/{u,w,m}
mount -t overlay o -o lowerdir="$BASE",upperdir="$S/u",workdir="$S/w" "$R"
trap 'umount_all; umount -l "$R"; umount -l "$S"' EXIT
monter_tout
# copie de travail jetable du systeme : la vraie n'est pas modifiee
cp --remove-destination /etc/resolv.conf "$R/etc/resolv.conf"
printf '#!/bin/sh\nexit 101\n' > "$R/usr/sbin/policy-rc.d"; chmod +x "$R/usr/sbin/policy-rc.d"
inroot apt-get update -qq
inroot apt-get install -y -qq --no-install-recommends busybox-static debootstrap gpgv ubuntu-keyring console-setup >/dev/null
# crochets inutiles ici : neutralises dans la copie de travail
for h in amd64_microcode intel_microcode plymouth live framebuffer kms fsck resume dhcpcd ntfs_3g fuse thermal console_setup kbd zz-busybox-initramfs; do
  [ ! -e "$R/usr/share/initramfs-tools/hooks/$h" ] || chmod -x "$R/usr/share/initramfs-tools/hooks/$h"
done
chmod -x "$R/etc/initramfs-tools/hooks/givre"
mkdir -p "$R/givre" "$R"/tmp/conf/{hooks,scripts,conf.d}
rsync -a --chown=root:root overlay "$R/givre/"; chmod 755 "$R"/givre/overlay/usr/local/{bin,sbin}/*
cp commun.sh "$R/givre/"; cp mini/demarrer mini/dhcp "$R/givre/"; chmod 755 "$R"/givre/{demarrer,dhcp}
cp "$BASE/etc/passwd" "$R/givre/passwd"
printf 'MODULES=list\nBUSYBOX=n\nCOMPRESS=zstd\nCOMPRESSLEVEL=1\nRUNSIZE=20%%\nFSTYPE=auto\n' > "$R/tmp/conf/initramfs.conf"
touch "$R/tmp/conf/modules"; cp mini/crochet "$R/tmp/conf/hooks/givre"; chmod +x "$R/tmp/conf/hooks/givre"
cp mini/scripts-givre "$R/tmp/conf/scripts/givre"
KV=$(ls "$R/usr/lib/modules" | sort -V | tail -1)
inroot mkinitramfs -d /tmp/conf -o /tmp/initrd.zst "$KV"
# recompression : modules decompresses, puis xz sur l'ensemble
mkdir "$S/i"; inroot unmkinitramfs /tmp/initrd.zst /tmp/x
if [ -d "$R/tmp/x/main" ]; then for d in "$R"/tmp/x/*/; do cp -a "$d." "$S/i/"; done; else cp -a "$R/tmp/x/." "$S/i/"; fi
find "$S/i/usr/lib/modules" -name '*.ko.zst' -exec zstd -dq --rm {} +
mkdir -p "$R/i"; mount --bind "$S/i" "$R/i"; inroot depmod -b /i "$KV"; umount "$R/i"
find "$S/i/usr/lib/udev" -name hwdb.bin -delete
du -xm --max-depth=4 "$S/i" | sort -rn | head -14 || true
mkdir -p work/iso-mini/givre work/iso-mini/boot/grub
( cd "$S/i"; find . | sort | cpio -o -H newc -R 0:0 --quiet | xz -T0 --check=crc32 -9e ) > work/iso-mini/givre/initrd
cp "$R/boot/vmlinuz-$KV" work/iso-mini/givre/vmlinuz
cp mini/grub.cfg work/iso-mini/boot/grub/grub.cfg
LEGER=1 faire_iso work/iso-mini "$PWD/givre-mini-$VERSION-amd64.iso" 5000
