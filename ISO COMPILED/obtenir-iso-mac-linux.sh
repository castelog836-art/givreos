#!/bin/sh
# GivreOS 3.1 : telecharge les morceaux manquants, recolle l'ISO et la verifie
set -e
cd "$(dirname "$0")"
N=givreos-3.1-amd64.iso
U="https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%20COMPILED"
H=789480d4d5f132d1c749a2749fc6fbe14b1368c5b36118bcee466b8c7f290fef
if [ ! -f "$N" ]; then
  for p in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37; do
    [ -f "$N.part$p" ] || { echo "Morceau $p sur 37..."; curl -fL --retry 5 -o "$N.part$p.tmp" "$U/$N.part$p"; mv "$N.part$p.tmp" "$N.part$p"; }
  done
  echo "Assemblage..."; cat "$N".part?? > "$N.tmp"; mv "$N.tmp" "$N"
fi
echo "Verification..."
S=$( (sha256sum "$N" 2>/dev/null || shasum -a 256 "$N") | cut -d' ' -f1)
[ "$S" = "$H" ] && echo "C'est pret : $PWD/$N" || { echo "ISO abimee : supprime $N et les fichiers .part, puis relance."; exit 1; }
