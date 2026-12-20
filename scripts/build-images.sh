#!/usr/bin/env bash
# Erzeugt alle Website-Bilder aus dem Rohmaterial in docs/ (nur lokal vorhanden).
# Benötigt ImageMagick 7 (magick) und ffmpeg. Aufruf: npm run images
set -euo pipefail
cd "$(dirname "$0")/.."

SOURCE_FOREST="docs/Logo Bleistift Wald.png"
SOURCE_FIGURE="docs/Logo Bleistift.png"
SOURCE_VIDEO="docs/FullSizeRender.MP4"
IMAGES="public/assets/images"
ICONS="public/assets/icons"
# Seitenfarben (tokens.css): dunkel/hell, damit die Bilder nahtlos in den Hintergrund übergehen
DARK="#111A15"
LIGHT="#F5F7F5"

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

echo "Startbild (hell/dunkel)"
for width in 960 1440 1840; do
  magick "$SOURCE_FOREST" -resize "${width}x${width}" +level-colors "$DARK,$LIGHT" -quality 72 "$IMAGES/hero-light-$width.webp"
  magick "$SOURCE_FOREST" -resize "${width}x${width}" -negate +level-colors "$DARK,#DCE4DE" -quality 72 "$IMAGES/hero-dark-$width.webp"
done

echo "Header-Figur"
magick "$SOURCE_FIGURE" -fuzz 4% -trim +repage "$work/figure.png"
magick "$work/figure.png" -level 0%,90% -resize x120 +level-colors "$DARK,$LIGHT" -quality 85 "$IMAGES/logo-figure-light.webp"
magick "$work/figure.png" -level 0%,90% -resize x120 -negate +level-colors "$DARK,$LIGHT" -quality 85 "$IMAGES/logo-figure-dark.webp"

echo "Icons"
# Große Icons: Zeichnung. Kleine (Tab-Icon): gefüllte Silhouette, sonst nur grauer Fleck.
magick "$work/figure.png" -level 0%,90% -resize 880x880 -background white -gravity center -extent 1024x1024 +level-colors "$DARK,$LIGHT" "$work/icon-drawing.png"
magick "$work/figure.png" -bordercolor white -border 20 -threshold 92% -negate -morphology Close Disk:5 -negate \
  -fill red -draw "color 0,0 floodfill" -fill black +opaque red -fill white -opaque red -shave 20x20 "$work/silhouette.png"
magick "$work/silhouette.png" -resize 900x900 -background white -gravity center -extent 1024x1024 +level-colors "$DARK,$LIGHT" "$work/icon-silhouette.png"
magick "$work/icon-drawing.png" -resize 512x512 -strip "$ICONS/icon-512.png"
magick "$work/icon-drawing.png" -resize 192x192 -strip "$ICONS/icon-192.png"
magick "$work/icon-drawing.png" -resize 180x180 -strip "$ICONS/apple-touch-icon.png"
magick "$work/icon-silhouette.png" -resize 32x32 -strip "$ICONS/favicon-32.png"
magick "$work/icon-silhouette.png" -define icon:auto-resize=48,32,16 "$ICONS/favicon.ico"

echo "Fäll-Sequenz (22–25 s, 20 fps, Graustufen)"
mkdir -p "$IMAGES/tree-fall"
rm -f "$IMAGES/tree-fall/"*.webp
ffmpeg -v error -ss 22 -t 3 -i "$SOURCE_VIDEO" \
  -vf "fps=20,scale=540:960,format=gray,eq=contrast=1.1,hqdn3d=3:3:4:4" -start_number 0 "$work/frame-%03d.png"
for frame in "$work"/frame-*.png; do
  name="$(basename "$frame" .png)"
  name="f${name#frame-}"
  magick "$frame" -quality 45 -define webp:method=6 "$IMAGES/tree-fall/$name.webp"
done

echo "Fertig."
