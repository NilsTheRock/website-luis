#!/usr/bin/env bash
# Baut den Vorschau-Ordner für GitHub Pages: public/ plus Testvarianten.
#   /    und /0/  aktueller Stand
#   /1/ /2/ /3/   Handy: Startbereich als Textabschnitt über dem Video, dazu im hellen Modus:
#                 /1/ Video 40 %, /2/ Video abgedunkelt mit weißer Schrift, /3/ Video 80 % mit weichen Flächen
# Voraussetzung: npm run build. Aufruf: npm run preview
set -euo pipefail
cd "$(dirname "$0")/.."

OUTPUT="_site"
# Leeres Bild, damit das Handy die dort ausgeblendete Zeichnung nicht lädt
EMPTY_IMAGE="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="

rm -rf "$OUTPUT"
cp -r public "$OUTPUT"
for number in 0 1 2 3; do
  cp -r public "$OUTPUT/$number"
done

for number in 1 2 3; do
  target="$OUTPUT/$number"
  cp preview/hero-text.css "$target/css/hero-text.css"
  cp "preview/variant-$number.css" "$target/css/variant.css"
  sed -i \
    -e 's|</head>|  <link rel="stylesheet" href="css/hero-text.css">\n  <link rel="stylesheet" href="css/variant.css">\n</head>|' \
    -e "/<section id=\"top\"/,/<\/section>/s|<picture>|<picture>\n        <source media=\"(orientation: portrait)\" srcset=\"$EMPTY_IMAGE\">|" \
    "$target/index.html"
  grep -q "css/variant.css" "$target/index.html"
  grep -q "$EMPTY_IMAGE" "$target/index.html"
done

echo "Vorschau liegt in $OUTPUT/"
