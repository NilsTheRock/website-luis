#!/usr/bin/env bash
# Baut den Vorschau-Ordner für GitHub Pages: public/ plus Testvariante.
#   /    und /0/  aktueller Stand
#   /1/           Handy: Startbereich als normaler Textabschnitt über dem Fäll-Video
# Voraussetzung: npm run build. Aufruf: npm run preview
set -euo pipefail
cd "$(dirname "$0")/.."

OUTPUT="_site"
# Leeres Bild, damit das Handy die dort ausgeblendete Zeichnung nicht lädt
EMPTY_IMAGE="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="

rm -rf "$OUTPUT"
cp -r public "$OUTPUT"
for number in 0 1; do
  cp -r public "$OUTPUT/$number"
done

cp preview/variant-1.css "$OUTPUT/1/css/variant-1.css"
sed -i \
  -e 's|</head>|  <link rel="stylesheet" href="css/variant-1.css">\n</head>|' \
  -e "/<section id=\"top\"/,/<\/section>/s|<picture>|<picture>\n        <source media=\"(orientation: portrait)\" srcset=\"$EMPTY_IMAGE\">|" \
  "$OUTPUT/1/index.html"
grep -q "css/variant-1.css" "$OUTPUT/1/index.html"
grep -q "$EMPTY_IMAGE" "$OUTPUT/1/index.html"

echo "Vorschau liegt in $OUTPUT/"
