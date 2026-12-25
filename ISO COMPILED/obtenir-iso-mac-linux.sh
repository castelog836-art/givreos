#!/bin/sh
# GivreOS 2.0 : telecharge les morceaux manquants, recolle l'ISO et la verifie
set -e
cd "$(dirname "$0")"
N=givreos-2.0-amd64.iso
U="https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%20COMPILED"
H=ff30c06063949456502145de51e914dd14eccc8eff322c37c80b12f4c6ad77ae
if [ ! -f "$N" ]; then
  for p in 01 02 03 04 05 06 07 08 09 10 11 12 13 14; do
    [ -f "$N.part$p" ] || { echo "Morceau $p sur 14..."; curl -fL --retry 5 -o "$N.part$p.tmp" "$U/$N.part$p"; mv "$N.part$p.tmp" "$N.part$p"; }
  done
  echo "Assemblage..."; cat "$N".part?? > "$N.tmp"; mv "$N.tmp" "$N"
fi
echo "Verification..."
S=$( (sha256sum "$N" 2>/dev/null || shasum -a 256 "$N") | cut -d' ' -f1)
[ "$S" = "$H" ] && echo "C'est pret : $PWD/$N" || { echo "ISO abimee : supprime $N et les fichiers .part, puis relance."; exit 1; }
