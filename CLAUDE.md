# CLAUDE.md

Statische Firmenwebsite für einen Waldservice (Baumfällung, Waldarbeiten). Inhalte, Seitenstruktur, Design und Features werden separat abgestimmt – nichts davon ohne Rückfrage festlegen oder erfinden.

## Leitprinzip
- Cleanes, professionelles UI hat Priorität: ruhiges Layout, klare Typografie, konsistente Abstände, gute Lesbarkeit, mobile first.
- Lieber weniger Elemente sauber umgesetzt als viele halbfertige.
- Barrierearm: semantisches HTML, sinnvolle `alt`-Texte, ausreichende Kontraste, Tastaturbedienbarkeit.

## Tech-Stack
- HTML, CSS und TypeScript. Kein Framework, kein Bundler. Einzige devDependency ist `typescript`, einziger Build-Step ist `npm run build` (`tsc` übersetzt `src/ts/` nach `public/js/`).
- Skripte nur, wo sie echten Mehrwert bringen; die Seite muss ohne JS benutzbar bleiben. Der Selektor `.js` auf `<html>` (gesetzt in `main.ts`) ist der Hook für JS-abhängige Styles.
- TypeScript im `strict`-Modus. Skripte werden als ES-Module geladen (`<script type="module">`). Relative Imports deshalb mit `.js`-Endung schreiben (`import { x } from "./menu.js"`), sonst findet der Browser die Datei nicht.
- Design-Tokens (Farben, Abstände, Schriftgrößen) als CSS Custom Properties zentral definieren.
- Alle internen Links und Asset-Pfade relativ.
- Bilder als WebP, passend skaliert, mit `width`/`height` und `loading="lazy"` unterhalb des sichtbaren Bereichs.
- Fonts lokal einbinden (WOFF2, `@font-face`), keine Google Fonts oder andere CDNs.

## Datenschutz und Recht
- Kein Tracking, keine Analytics, keine eingebetteten Drittanbieter-Inhalte (Maps, Videos, Social-Widgets, externe Skripte). Ziel: kein Cookie-Banner nötig.
- Kontakt ausschließlich per `mailto:`-Link und Telefonnummer (`tel:`). Kein Kontaktformular, kein PHP.
- Impressum nach § 5 DDG und Datenschutzerklärung sind Pflichtseiten und von jeder Seite aus verlinkt (z. B. im Footer).
- Rechtstexte nicht selbst erfinden: Platzhalter setzen, Inhalte liefert der Nutzer. Rechtliche Hinweise sind Orientierung, keine Rechtsberatung.

## Projektstruktur
```
src/ts/            TypeScript-Quellen (main.ts = Einstiegspunkt, menu.ts, tree-fall.ts)
public/            Webroot – genau dieser Ordner wird deployt
  *.html           Seiten (index = One-Pager, impressum, datenschutz)
  css/tokens.css   Design-Tokens, @font-face, hell/dunkel per prefers-color-scheme
  css/base.css     Reset, Grundtypografie, Layout-Grundgerüst, A11y-Helfer
  css/site.css     Seitenkomponenten (Header, Startbereich, Leistungen, Kontakt, Footer)
  js/              von tsc generiert, gitignored – nie von Hand bearbeiten
  assets/fonts/    lokale WOFF2-Schriften (Barlow, Barlow Condensed; OFL)
  assets/icons/    Favicons, App-Icons, ui.svg (Icon-Sprite)
  assets/images/   WebP-Bilder; tree-fall/ = Einzelbilder der Fäll-Sequenz
docs/              Rohmaterial (Fotos, Videos, Logo-Originale) – gitignored, nur lokal
```
- Bilder werden mit `npm run images` (`scripts/build-images.sh`, ImageMagick/ffmpeg) aus den Originalen in `docs/` erzeugt und an die Hintergrundfarben angeglichen (`+level-colors`); Dunkelmodus-Varianten sind invertiert. Nach Austausch eines Originals einfach neu ausführen.
- Fäll-Sequenz: 60 Graustufenbilder aus `docs/FullSizeRender.MP4` (22–25 s, 20 fps, 540×960). Hochformat = fester Seitenhintergrund, Querformat = neben den Leistungen. Ohne JS / bei „Bewegung reduzieren“ / Datensparmodus bleibt das Standbild.
- Neue Seiten übernehmen das Gerüst aus `index.html` (Skip-Link, Header, `main#main-content`, Footer mit Links zu Impressum und Datenschutz).
- Konfiguration, `node_modules` und Quellen liegen außerhalb von `public/` und landen nie auf dem Server.

## Befehle
- `npm install`: einmalig, installiert TypeScript lokal
- `npm run build`: TypeScript übersetzen
- `npm run watch`: beim Entwickeln laufend neu übersetzen
- `npm run images`: Website-Bilder aus `docs/` neu erzeugen
- `npm run preview`: Vorschau mit Testvarianten nach `_site/` bauen (vorher `npm run build`)
- `npm run serve`: lokaler Server auf http://localhost:8000 (nötig, weil ES-Module über `file://` nicht laden)

## Vorschau-Phase (GitHub Pages)
- Bis zum Umzug auf netcup läuft die Seite als Vorschau unter https://nilstherock.github.io/website-luis/ (Repo öffentlich). Workflow `.github/workflows/pages.yml` baut bei jedem Push auf `main` und veröffentlicht den Ordner `_site/` (Kopie von `public/` plus Testvarianten).
- Testvarianten (vorübergehend, bis Luis entschieden hat): `/0/` = aktueller Stand (Zeichnung im Startbereich, Video hell 80 % mit Textboxen). `/1/`–`/3/` = im Hochformat Startbereich als Textabschnitt über dem Video (`preview/hero-text.css`), im hellen Modus jeweils ohne Boxen: `/1/` Video 40 %, `/2/` Video abgedunkelt mit weißer Schrift, `/3/` Video 80 % mit weich auslaufenden Flächen (`preview/variant-N.css`). Querformat überall wie `/0/`. Erzeugt von `scripts/build-preview.sh` (`npm run preview`); nichts davon gehört nach `public/`.
- Sichtbarkeit des Videos im Hochformat (`--color-video-veil` in `tokens.css`): dunkel 40 % festgelegt, hell noch offen (hängt an der Variante).
- In der Vorschau gilt: Telefon und E-Mail sind Platzhalter (`0123 4567890`, `mail@example.com`), Impressum und Datenschutz enthalten nur Platzhalter plus Hinweis „privates Hobby- und Testprojekt“, alle Seiten haben `noindex`. Keine echten Kontakt- oder Adressdaten einsetzen.
- Checkliste Livegang netcup: echte Nummer/Mail einsetzen (alle `tel:`/`mailto:`-Stellen, Kommentar `PLATZHALTER`), Impressum/Datenschutz mit gelieferten Texten füllen, Hinweis entfernen, `noindex` entfernen.

## Hosting und Deployment
- Hosting: netcup Webhosting 1000, .de-Domain inklusive. Laut netcup mit SSH-Zugang (ohne Root), Verwaltung über Plesk (Customer Control Panel → „WCP Auto-Login“).
- Deployment: erst `npm run build`, dann Inhalt von `public/` per `rsync` über SSH ins Webroot (unter Plesk üblicherweise `httpdocs/`). Zugangsdaten nie ins Repo schreiben.
- Ob rsync auf dem netcup-Server verfügbar ist, ist noch unbestätigt: beim ersten Deployment testen. Fallback ist SFTP (z. B. `lftp mirror -R`).
- **Niemals selbstständig deployen**: kein `rsync`, kein SFTP-Upload, keine SSH-Verbindung zum Server, keine Änderungen am Hosting. Deployment wird erst angegangen, wenn der Nutzer im Chat ausdrücklich danach fragt.
- Vor jedem Kauf oder jeder Änderung am Hosting immer erst fragen.

## Git
- Bis zum ersten Deployment wird direkt auf `main` gearbeitet, ohne Feature-Branches.
- Fertige, geprüfte Änderungen direkt committen und auf `main` pushen, ohne nachzufragen (aktualisiert die GitHub-Pages-Vorschau). Gilt nicht für das Deployment auf netcup.

## Arbeitsweise
- Vor größeren Änderungen an Struktur oder Design kurz den Plan nennen und Rückmeldung abwarten.
- HTML und CSS valide halten; vor Abschluss im Browser auf Mobile- und Desktop-Breite prüfen.
- Sprechende Klassen- und Dateinamen, Kommentare nur an nicht offensichtlichen Stellen.
