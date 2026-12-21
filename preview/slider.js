/**
 * Einstell-Leiste für die Vorschau-Varianten. Welche Variante aktiv ist, steht
 * im Attribut data-preview auf <html> (gesetzt von scripts/build-preview.sh).
 */

const root = document.documentElement;
const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
const landscapeQuery = window.matchMedia("(orientation: landscape)");

const variants = {
  logo: {
    label: "Sichtbarkeit Logo",
    hint: () => "0 % = unsichtbar, 100 % = volle Zeichnung.",
    defaultValue: () => 30,
    isDisabled: () => false,
    apply: (value) => root.style.setProperty("--preview-logo-opacity", String(value / 100)),
  },
  video: {
    label: "Sichtbarkeit Video",
    hint: () =>
      landscapeQuery.matches
        ? "Wirkt nur im Hochformat: bitte am Handy öffnen und hochkant halten."
        : "Zum Testen zu den Leistungen scrollen.",
    // Gegenwert zum Schleier --color-video-veil in tokens.css (hell 0.78, dunkel 0.6)
    defaultValue: () => (darkQuery.matches ? 40 : 22),
    isDisabled: () => landscapeQuery.matches,
    apply: (value) =>
      root.style.setProperty(
        "--color-video-veil",
        `color-mix(in srgb, var(--color-background) ${100 - value}%, transparent)`,
      ),
  },
};

/** Baut die Leiste auf und verbindet sie mit der übergebenen Variante. */
function initPreviewBar(variant) {
  const bar = document.createElement("section");
  bar.className = "preview-bar";
  bar.setAttribute("aria-label", "Vorschau-Einstellung");
  bar.innerHTML = `
    <div class="preview-bar-inner">
      <div class="preview-bar-head">
        <label for="preview-slider">${variant.label}</label>
        <output for="preview-slider"></output>
        <button type="button">Zurücksetzen</button>
      </div>
      <input id="preview-slider" type="range" min="0" max="100" step="1">
      <p></p>
    </div>`;
  document.body.append(bar);

  const slider = bar.querySelector("input");
  const output = bar.querySelector("output");
  const hint = bar.querySelector("p");

  function update() {
    variant.apply(Number(slider.value));
    output.textContent = `${slider.value} % (${darkQuery.matches ? "dunkel" : "hell"})`;
    hint.textContent = variant.hint();
    slider.disabled = variant.isDisabled();
  }

  function reset() {
    slider.value = String(variant.defaultValue());
    update();
  }

  slider.addEventListener("input", update);
  bar.querySelector("button").addEventListener("click", reset);
  darkQuery.addEventListener("change", reset);
  landscapeQuery.addEventListener("change", update);
  reset();
}

const activeVariant = variants[root.dataset.preview];
if (activeVariant) {
  initPreviewBar(activeVariant);
}
