#!/bin/sh
# Ecrit le nom et la version du systeme. identite.sh VERSION
V=${1:?version}
# une mise a jour d'Ubuntu (base-files) ne doit pas renommer GivreOS
[ "$(dpkg-divert --truename /usr/lib/os-release)" != /usr/lib/os-release ] || dpkg-divert --quiet --local --no-rename --divert /usr/lib/os-release.ubuntu --add /usr/lib/os-release
cat > /usr/lib/os-release <<EOF
PRETTY_NAME="GivreOS $V"
NAME="GivreOS"
VERSION_ID="$V"
VERSION="$V (Edelweiss)"
VERSION_CODENAME=noble
ID=givre
ID_LIKE="ubuntu debian"
UBUNTU_CODENAME=noble
LOGO=givre
HOME_URL="https://castelog836-art.github.io/givreos/"
EOF
printf 'GivreOS %s \\n \\l\n\n' "$V" > /etc/issue
echo "GivreOS $V" > /etc/issue.net
printf 'DISTRIB_ID=Givre\nDISTRIB_RELEASE=%s\nDISTRIB_CODENAME=noble\nDISTRIB_DESCRIPTION="GivreOS %s"\n' "$V" "$V" > /etc/lsb-release
