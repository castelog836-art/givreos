#!/bin/sh
# GivreOS 1.1 : telecharge les morceaux manquants, recolle l'ISO et la verifie
set -e
cd "$(dirname "$0")"
N=givreos-1.1-amd64.iso
U="https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%20COMPILED"
H=32508ff18bb19e31cd513b345ddceb0046a0406ca267589069fb6de3819a2122
if [ ! -f "$N" ]; then
  for p in 01 02 03 04 05 06 07 08 09 10 11; do
    [ -f "$N.part$p" ] || { echo "Morceau $p sur 11..."; curl -fL --retry 5 -o "$N.part$p.tmp" "$U/$N.part$p"; mv "$N.part$p.tmp" "$N.part$p"; }
  done
  echo "Assemblage..."; cat "$N".part?? > "$N.tmp"; mv "$N.tmp" "$N"
fi
echo "Verification..."
S=$( (sha256sum "$N" 2>/dev/null || shasum -a 256 "$N") | cut -d' ' -f1)
[ "$S" = "$H" ] && echo "C'est pret : $PWD/$N" || { echo "ISO abimee : supprime $N et les fichiers .part, puis relance."; exit 1; }
