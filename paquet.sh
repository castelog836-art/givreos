#!/bin/bash
# Fabrique la mise a jour de GivreOS : paquet givreos-systeme et depot APT.   ./paquet.sh DOSSIER-DU-DEPOT
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"; . ./commun.sh
S=$(mktemp -d); trap 'rm -r "${S:?}"' EXIT; D=$1; mkdir -p "$D" $S/DEBIAN; chmod 755 $S
rsync -a --relative --exclude __pycache__ overlay/./usr/lib/givre overlay/./usr/local overlay/./usr/share/givre/{guide,catalogue.json,nouveautes.txt} overlay/./usr/share/applications \
  overlay/./etc/apt overlay/./etc/apparmor.d/givre-warzone2100 overlay/./etc/sysctl.d/90-givre.conf $S/
# la session live a ses propres outils, retires a l'installation
rm $S/usr/share/applications/givre-installer.desktop
find $S -type d -exec chmod 755 {} +; find $S -type f -exec chmod 644 {} +; chmod 755 $S/usr/local/bin/* $S/usr/local/sbin/* $S/usr/lib/givre/*.sh
( cd $S && find etc -type f | sed 's#^#/#' | sort ) > $S/DEBIAN/conffiles
cat > $S/DEBIAN/control <<EOF
Package: givreos-systeme
Version: $VERSION
Architecture: all
Maintainer: GivreOS <castelog836-art@users.noreply.github.com>
Section: misc
Priority: optional
Installed-Size: $(du -sk $S | cut -f1)
Depends: python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, libnotify-bin, ca-certificates, espeak-ng, slop, qrencode, unattended-upgrades
Homepage: https://castelog836-art.github.io/givreos/
Description: Applis, outils et correctifs de GivreOS
 Centre GivreOS, commande givre, jeux et reglages du systeme.
EOF
cat > $S/DEBIAN/postinst <<EOF
#!/bin/sh
set -e
if [ "\$1" = configure ]; then
  /usr/lib/givre/identite.sh $VERSION
  update-desktop-database -q || true
  if [ -d /run/systemd/system ]; then
    sysctl -q -p /etc/sysctl.d/90-givre.conf || true
    apparmor_parser -r /etc/apparmor.d/givre-warzone2100 2>/dev/null || true
  fi
  /usr/lib/givre/amorce.sh || true
fi
EOF
chmod 755 $S/DEBIAN/postinst
rm -f "$D"/givreos-systeme_*.deb
dpkg-deb --root-owner-group -Zxz -b $S "$D/givreos-systeme_${VERSION}_all.deb"
cd "$D"; dpkg-scanpackages -m . 2>/dev/null > Packages; gzip -9nkf Packages
{ printf 'Origin: GivreOS\nLabel: GivreOS\nSuite: stable\nCodename: stable\nArchitectures: all amd64 i386\nDate: %s\nSHA256:\n' "$(date -Ru)"; for f in Packages Packages.gz; do printf ' %s %s %s\n' "$(sha256sum $f | cut -d' ' -f1)" "$(stat -c %s $f)" $f; done; } > Release
ls -la
