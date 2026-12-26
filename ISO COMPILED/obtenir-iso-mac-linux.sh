#!/bin/sh
# GivreOS 6.0 : telecharge les morceaux manquants, recolle l'ISO et la verifie
set -e
cd "$(dirname "$0")"
N=givreos-6.0-amd64.iso
U="https://raw.githubusercontent.com/castelog836-art/givreos/main/ISO%20COMPILED"
H=a95a5eda65eb861f25b364c0e0a242b0c65cc9025df3d8fa4f2a1d2c3f6d6f05
if [ ! -f "$N" ]; then
  for p in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67; do
    [ -f "$N.part$p" ] || { echo "Morceau $p sur 67..."; curl -fL --retry 5 -o "$N.part$p.tmp" "$U/$N.part$p"; mv "$N.part$p.tmp" "$N.part$p"; }
  done
  echo "Assemblage..."; cat "$N".part?? > "$N.tmp"; mv "$N.tmp" "$N"
fi
echo "Verification..."
S=$( (sha256sum "$N" 2>/dev/null || shasum -a 256 "$N") | cut -d' ' -f1)
[ "$S" = "$H" ] && echo "C'est pret : $PWD/$N" || { echo "ISO abimee : supprime $N et les fichiers .part, puis relance."; exit 1; }
