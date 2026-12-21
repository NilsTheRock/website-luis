#!/usr/bin/env bash
# Baut den Vorschau-Ordner für GitHub Pages: public/ plus Testvarianten.
#   /    und /0/  aktueller Stand
#   /1/           nur die Figur (ohne Wald) hinter dem Text, mit Slider für die Sichtbarkeit
#   /2/           mit Slider für die Sichtbarkeit des Videos (Hochformat)
# Voraussetzung: npm run build. Aufruf: npm run preview
set -euo pipefail
cd "$(dirname "$0")/.."

OUTPUT="_site"

rm -rf "$OUTPUT"
cp -r public "$OUTPUT"
for number in 0 1 2; do
  cp -r public "$OUTPUT/$number"
done

# Hängt die Einstell-Leiste in die Startseite einer Variante ein.
add_slider() {
  local target="$OUTPUT/$1" variant="$2"
  cp preview/slider.css "$target/css/preview-slider.css"
  cp preview/slider.js "$target/js/preview-slider.js"
  sed -i \
    -e "s|<html lang=\"de\">|<html lang=\"de\" data-preview=\"$variant\">|" \
    -e 's|</head>|  <link rel="stylesheet" href="css/preview-slider.css">\n  <script type="module" src="js/preview-slider.js"></script>\n</head>|' \
    "$target/index.html"
  grep -q "data-preview=\"$variant\"" "$target/index.html"
  grep -q "js/preview-slider.js" "$target/index.html"
}

# Variante 1: Startbild (Zeichnung mit Wald) durch die Figur allein ersetzen.
cp preview/images/figure-light.webp "$OUTPUT/1/assets/images/preview-figure-light.webp"
cp preview/images/figure-dark.webp "$OUTPUT/1/assets/images/preview-figure-dark.webp"
sed -i '/<section id="top"/,/<\/section>/{
  /<picture>/,/<\/picture>/{
    /<\/picture>/r preview/hero-figure.html
    d
  }
}' "$OUTPUT/1/index.html"
grep -q "preview-figure-light.webp" "$OUTPUT/1/index.html"

add_slider 1 logo
add_slider 2 video

echo "Vorschau liegt in $OUTPUT/"
