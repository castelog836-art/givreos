#!/bin/sh
# Recopie le chargeur signe la ou GivreOS demarre (EFI/BOOT), apres une mise a jour de GRUB ou de shim.
E=/boot/efi/EFI
[ -f $E/BOOT/grubx64.efi ] && [ -f $E/ubuntu/grub.cfg ] || exit 0
copie() { # source destination : remplace seulement si different, sans jamais laisser un fichier a moitie ecrit
  [ -s "$1" ] && [ -f "$2" ] || return 0
  cmp -s "$1" "$2" && return 0
  cp "$1" "$2.neuf" && sync -f "$2.neuf" && cmp -s "$1" "$2.neuf" && mv -f "$2.neuf" "$2" || rm -f "$2.neuf"
}
copie /usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed $E/BOOT/grubx64.efi
copie /usr/lib/shim/shimx64.efi.signed.latest $E/BOOT/BOOTX64.EFI
copie /usr/lib/shim/mmx64.efi $E/BOOT/mmx64.efi
exit 0
