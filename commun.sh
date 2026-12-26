# GivreOS : parties communes a l'ISO complete (build.sh), a la mini-ISO (build-mini.sh)
# et a l'installation par Internet (givre-installer).
VERSION=8.0
MIRROR=${MIRROR:-http://archive.ubuntu.com/ubuntu}

PKGS=(
  # systeme
  linux-image-generic-hwe-24.04 linux-firmware-minimal linux-firmware-amd-graphics
  linux-firmware-intel-graphics linux-firmware-intel-wireless linux-firmware-broadcom-wireless
  linux-firmware-mediatek linux-firmware-realtek linux-firmware-qualcomm-wireless
  linux-firmware-marvell-wireless linux-firmware-misc firmware-sof-signed
  systemd-sysv systemd-timesyncd systemd-resolved dbus-x11 udev kmod sudo locales tzdata console-setup
  keyboard-configuration initramfs-tools zstd live-boot live-boot-initramfs-tools
  apparmor polkitd ca-certificates curl wget nano less htop bash-completion man-db
  iproute2 iputils-ping pciutils usbutils file unzip zip rsync parted dosfstools e2fsprogs
  ntfs-3g exfatprogs grub-common grub2-common grub-pc-bin grub-efi-amd64 grub-efi-amd64-signed
  shim-signed grub-efi-ia32-bin efibootmgr fdisk whiptail
  unattended-upgrades ufw
  # langue
  language-pack-fr language-pack-gnome-fr
  # bureau
  xserver-xorg-core xserver-xorg-input-libinput xserver-xorg-video-all xinit x11-xserver-utils
  libgl1-mesa-dri mesa-vulkan-drivers mesa-va-drivers
  xfce4-session xfce4-panel xfce4-settings xfdesktop4 xfwm4 thunar thunar-volman thunar-archive-plugin
  xfce4-terminal xfce4-whiskermenu-plugin xfce4-pulseaudio-plugin xfce4-power-manager xfce4-notifyd
  xfce4-screenshooter xfce4-taskmanager xfce4-appfinder tumbler gvfs gvfs-backends
  lightdm lightdm-gtk-greeter greybird-gtk-theme elementary-xfce-icon-theme dmz-cursor-theme
  fonts-inter fonts-jetbrains-mono fonts-noto-color-emoji fonts-dejavu-core
  plymouth plymouth-label plymouth-themes xdg-user-dirs xdg-utils mate-polkit at-spi2-core gnome-keyring libpam-gnome-keyring dbus-user-session
  # reseau, son, bluetooth
  network-manager network-manager-gnome wpasupplicant wireless-regdb blueman
  pipewire pipewire-pulse wireplumber pipewire-alsa libspa-0.2-bluetooth pavucontrol alsa-utils
  # applications
  epiphany-browser gstreamer1.0-plugins-good gstreamer1.0-libav gstreamer1.0-plugins-bad
  mousepad ristretto xarchiver evince galculator synaptic gnome-disk-utility
  libreoffice-writer libreoffice-calc libreoffice-impress libreoffice-gtk3 libreoffice-l10n-fr hunspell-fr
  gimp gimp-help-common vlc vlc-plugin-base vlc-l10n simplescreenrecorder keepassxc geany git
  gnome-2048 gnome-mines quadrapassel aisleriot gnome-chess gnome-sudoku
  # personnalisation et outils maison
  python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-vte-2.91 python3-cairo python3-psutil librsvg2-common pkexec
  apt-utils xcape plank conky-std xsnow picom redshift xfce4-clipman-plugin xfce4-screensaver libcanberra-gtk3-module sound-theme-freedesktop
  # creation
  blender krita inkscape kdenlive obs-studio audacity lmms darktable
  # jeux
  supertuxkart extremetuxracer minetest openttd xmoto neverball gcompris-qt godot3
  # developpement et compatibilite
  build-essential gdb cmake openjdk-21-jdk nodejs npm python3-pip python3-venv idle3 wine
  # polices du monde, materiel, medias
  fonts-noto-cjk fonts-noto-core linux-firmware-nvidia-graphics transmission-gtk flameshot mpv
  socat libnotify-bin
  # entretien, securite, materiel, jeu
  timeshift gufw flatpak zram-tools earlyoom fwupd ubuntu-drivers-common gamemode mangohud
  cups cups-filters system-config-printer simple-scan sane-airscan ipp-usb
  # machines virtuelles
  virtualbox-guest-utils virtualbox-guest-x11 open-vm-tools-desktop spice-vdagent qemu-guest-agent
)

# compatibilite : programmes 32 bits, Windows, AppImage ; energie et diagnostics
PKGS_PLUS=(
  wine32:i386 libgl1-mesa-dri:i386 mesa-vulkan-drivers:i386 libgl1:i386 libpulse0:i386
  libfuse2t64 winetricks zenity power-profiles-daemon mesa-utils vulkan-tools memtest86+
  # grands jeux
  0ad wesnoth hedgewars warzone2100 colobot teeworlds pingus frozen-bubble lincity-ng
  # apprendre et creer
  stellarium tuxpaint tuxpaint-stamps-default tuxmath scratch musescore3 scribus sweethome3d
  # voix et enregistrement
  espeak-ng slop
)

# troisieme couche (8.0) : simulateurs, livres, musique
PKGS_PLUS2=(flightgear torcs marble-qt mixxx hydrogen calibre qrencode)

inroot() { # environnement propre : rien de la machine hote n'entre dans l'image
  chroot "$R" /usr/bin/env -i HOME=/root PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive ${http_proxy:+http_proxy="$http_proxy"} "$@"
}
installer_paquets() { inroot apt-get install -y --no-install-recommends "$@"; }
monter_tout() {
  mount -t proc proc "$R/proc"; mount -t sysfs sys "$R/sys"
  mount --bind /dev "$R/dev"; mount --bind /dev/pts "$R/dev/pts"; mount -t tmpfs tmpfs "$R/run"
}
umount_all() { for m in run dev/pts dev sys proc; do mountpoint -q "$R/$m" && umount -l "$R/$m" || true; done; }

# --- depots et logiciels
paquets() {
  cat > "$R/etc/apt/sources.list" <<EOF
deb $MIRROR noble main universe restricted multiverse
deb $MIRROR noble-updates main universe restricted multiverse
deb http://security.ubuntu.com/ubuntu noble-security main universe restricted multiverse
EOF
  # seuls le francais et l'anglais sont gardes
  cat > "$R/etc/dpkg/dpkg.cfg.d/givre" <<EOF
path-exclude=/usr/share/locale/*
path-include=/usr/share/locale/fr*
path-include=/usr/share/locale/en*
path-include=/usr/share/locale/locale.alias
path-exclude=/usr/share/doc/*
path-include=/usr/share/doc/*/copyright
path-exclude=/usr/share/man/*
path-include=/usr/share/man/man*
path-include=/usr/share/man/fr*
path-exclude=/usr/share/help/*
path-include=/usr/share/help/fr*
EOF
  # pas de snap
  printf 'Package: snapd\nPin: release *\nPin-Priority: -10\n' > "$R/etc/apt/preferences.d/givre-sans-snap"
  printf '#!/bin/sh\nexit 101\n' > "$R/usr/sbin/policy-rc.d"; chmod +x "$R/usr/sbin/policy-rc.d"
  cp /etc/resolv.conf "$R/etc/resolv.conf"
  inroot dpkg --add-architecture i386
  inroot apt-get update
  inroot apt-get -y dist-upgrade
  # le chargeur est installe par givre-installer, sans ecrire dans la NVRAM
  printf 'grub-efi-amd64 grub2/update_nvram boolean false\n' | inroot debconf-set-selections
  installer_paquets "${PKGS[@]}" "${PKGS_PLUS[@]}" "${PKGS_PLUS2[@]}"
}

# --- identite, reglages et theme ; $OV = dossier overlay
personnaliser() {
rsync -a --chown=root:root "$OV/" "$R/"
chmod 755 "$R"/usr/local/bin/* "$R"/usr/local/sbin/*
inroot sh -c 'dpkg-divert --quiet --local --rename --add /usr/share/backgrounds/xfce/xfce-shapes.svg; ln -sf ../givre/givre.png /usr/share/backgrounds/xfce/xfce-shapes.svg'
cat > "$R/usr/lib/os-release" <<EOF
PRETTY_NAME="GivreOS $VERSION"
NAME="GivreOS"
VERSION_ID="$VERSION"
VERSION="$VERSION (Edelweiss)"
VERSION_CODENAME=noble
ID=givre
ID_LIKE="ubuntu debian"
UBUNTU_CODENAME=noble
LOGO=givre
EOF
printf 'GivreOS %s \\n \\l\n\n' "$VERSION" > "$R/etc/issue"
echo "GivreOS $VERSION" > "$R/etc/issue.net"
printf 'DISTRIB_ID=Givre\nDISTRIB_RELEASE=%s\nDISTRIB_CODENAME=noble\nDISTRIB_DESCRIPTION="GivreOS %s"\n' "$VERSION" "$VERSION" > "$R/etc/lsb-release"
rm -f "$R"/etc/update-motd.d/*
echo givre > "$R/etc/hostname"
printf '127.0.0.1 localhost\n127.0.1.1 givre\n::1 localhost ip6-localhost\n' > "$R/etc/hosts"
echo "Europe/Zurich" > "$R/etc/timezone"; ln -sf /usr/share/zoneinfo/Europe/Zurich "$R/etc/localtime"
printf 'fr_CH.UTF-8 UTF-8\nfr_FR.UTF-8 UTF-8\nen_US.UTF-8 UTF-8\n' > "$R/etc/locale.gen"
inroot locale-gen
echo 'LANG=fr_CH.UTF-8' | tee "$R/etc/default/locale" > "$R/etc/locale.conf"
printf 'XKBMODEL="pc105"\nXKBLAYOUT="ch"\nXKBVARIANT="fr"\nXKBOPTIONS=""\nBACKSPACE="guess"\n' > "$R/etc/default/keyboard"
rm -f "$R/usr/lib/NetworkManager/conf.d/10-globally-managed-devices.conf"

# compte de la session live (supprime a l'installation)
inroot sh -c '
  id live >/dev/null 2>&1 || useradd -m -s /bin/bash -c "Session live" live
  rm -rf /home/live; cp -rT /etc/skel /home/live; chown -R live:live /home/live; chmod 750 /home/live
  passwd -d live >/dev/null
  for g in sudo adm audio video plugdev netdev bluetooth; do getent group $g >/dev/null && adduser -q live $g; done
  passwd -l root >/dev/null
  echo "live ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/givre-live; chmod 440 /etc/sudoers.d/givre-live
  update-alternatives --set x-terminal-emulator /usr/bin/xfce4-terminal.wrapper >/dev/null 2>&1 || true
  update-alternatives --set x-session-manager /usr/bin/startxfce4 >/dev/null 2>&1 || true
  update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth /usr/share/plymouth/themes/givre/givre.plymouth 300
  update-alternatives --set default.plymouth /usr/share/plymouth/themes/givre/givre.plymouth
  rm -f /etc/xdg/autostart/xscreensaver.desktop
  [ ! -e /usr/share/applications/org.flightgear.FlightGear.desktop ] || { grep -q NoDisplay /usr/share/applications/flightgear.desktop || echo NoDisplay=true >> /usr/share/applications/flightgear.desktop; }
  chmod -x /etc/grub.d/20_memtest86+ 2>/dev/null || true # deja dans le menu de l ISO
  [ ! -f /etc/default/zramswap ] || sed -i "s/^#\?PERCENT=.*/PERCENT=50/;s/^#\?ALGO=.*/ALGO=zstd/" /etc/default/zramswap
  for t in hicolor GivreOS GivreOS-Base GivreOS-Clair; do gtk-update-icon-cache -qf /usr/share/icons/$t || true; done
  update-alternatives --install /usr/share/icons/default/index.theme x-cursor-theme /usr/share/icons/GivreOS-Cursors/cursor.theme 200
  update-alternatives --set x-cursor-theme /usr/share/icons/GivreOS-Cursors/cursor.theme
  glib-compile-schemas /usr/share/glib-2.0/schemas
  systemctl enable givre-clavier.service givre-live.service NetworkManager.service lightdm.service systemd-resolved.service >/dev/null 2>&1
  systemctl set-default graphical.target >/dev/null 2>&1
  update-initramfs -u -k all
'
}

nettoyer() {
inroot apt-get clean
rm -rf "${R:?}"/var/lib/apt/lists/* "$R"/var/log/*.log "$R"/var/log/apt/* "$R"/tmp/* "$R"/root/.cache "$R"/usr/sbin/policy-rc.d
rm -f "$R"/etc/ssh/ssh_host_* "$R"/var/lib/dbus/machine-id
: > "$R/etc/machine-id"
umount_all
ln -sf ../run/systemd/resolve/stub-resolv.conf "$R/etc/resolv.conf"
}

# --- faire_iso dossier fichier.iso taille-esp-en-Kio : image demarrable BIOS, UEFI 64/32 bits, Secure Boot
faire_iso() {
local D=$1 ISO=$2 ESP=$3 W=$PWD/work G=$R/usr/lib/grub SHIM t m
cp overlay/usr/share/givre/grub-fond.png $D/boot/grub/fond.png
cp /usr/share/grub/unicode.pf2 $D/boot/grub/unicode.pf2
mkdir -p $D/boot/grub/givre; cp overlay/usr/share/givre/grub-theme/* $D/boot/grub/givre/
mkdir -p $D/.disk; echo "GivreOS $VERSION" > $D/.disk/info
for t in i386-pc x86_64-efi i386-efi; do
  mkdir -p $D/boot/grub/$t
  if [ "${LEGER:-}" = 1 ] && [ $t != i386-pc ]; then # mini-ISO : le chargeur UEFI a deja presque tout
    cp $G/$t/*.lst $D/boot/grub/$t/
    for m in efifwsetup halt acpi png bufio gfxterm_background gettext terminal; do cp $G/$t/$m.mod $D/boot/grub/$t/ 2>/dev/null || true; done
  else cp $G/$t/*.mod $G/$t/*.lst $D/boot/grub/$t/; fi
done
# demarrage BIOS
grub-mkimage -d $G/i386-pc -O i386-pc-eltorito -p /boot/grub -o $D/boot/grub/i386-pc/eltorito.img biosdisk iso9660
# demarrage UEFI : 64 bits signe (Secure Boot) et 32 bits
cat > $W/efi.cfg <<EOF
search --file --set=root /.disk/info
set prefix=(\$root)/boot/grub
EOF
grub-mkimage -d $G/i386-efi -O i386-efi -p /boot/grub -c $W/efi.cfg -o $W/bootia32.efi \
  part_gpt part_msdos fat iso9660 search search_fs_file normal configfile linux all_video gfxterm gfxmenu png font echo test
SHIM=$R/usr/lib/shim/shimx64.efi.signed.latest
rm -f $W/efi.img; mkfs.fat -C -F 12 -n GIVRE-EFI $W/efi.img $ESP >/dev/null
mmd -i $W/efi.img ::EFI ::EFI/BOOT
mcopy -i $W/efi.img "$SHIM" ::EFI/BOOT/BOOTX64.EFI
mcopy -i $W/efi.img $G/x86_64-efi-signed/gcdx64.efi.signed ::EFI/BOOT/grubx64.efi
mcopy -i $W/efi.img "$R/usr/lib/shim/mmx64.efi" ::EFI/BOOT/mmx64.efi
mcopy -i $W/efi.img $W/bootia32.efi ::EFI/BOOT/BOOTIA32.EFI
# copie lisible par Rufus et les outils qui recopient les fichiers sur la cle
mkdir -p $D/EFI/BOOT; cp "$SHIM" $D/EFI/BOOT/BOOTX64.EFI; cp $G/x86_64-efi-signed/gcdx64.efi.signed $D/EFI/BOOT/grubx64.efi
cp "$R/usr/lib/shim/mmx64.efi" $D/EFI/BOOT/mmx64.efi; cp $W/bootia32.efi $D/EFI/BOOT/BOOTIA32.EFI
rm -f "$ISO"
xorriso -as mkisofs -r -V GIVRE -J -joliet-long -o "$ISO" \
  --grub2-mbr $G/i386-pc/boot_hybrid.img -partition_offset 16 --mbr-force-bootable \
  -append_partition 2 28732ac11ff8d211ba4b00a0c93ec93b $W/efi.img -appended_part_as_gpt \
  -iso_mbr_part_type a2a0d0ebe5b9334487c068b6b72699c7 \
  -c boot.catalog -b boot/grub/i386-pc/eltorito.img \
  -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
  -eltorito-alt-boot -e --interval:appended_partition_2:all:: -no-emul-boot $D
sha256sum "$ISO" | sed 's# .*/#  #' > "$ISO.sha256"
ls -lh "$ISO"
}
