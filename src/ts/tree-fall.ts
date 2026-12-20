/**
 * Fäll-Sequenz: spielt Einzelbilder einer Baumfällung passend zur
 * Scrollposition ab – vorwärts beim Runter-, rückwärts beim Hochscrollen.
 *
 * Hochformat: Das Bild liegt fest im Seitenhintergrund, der Fall läuft vom
 * Ende des Startbereichs bis zum Kontakt-Abschnitt.
 * Querformat: Das Bild steht neben den Leistungen, der Fall läuft, während
 * dieser Abschnitt durchscrollt wird.
 *
 * Ohne JavaScript, bei „Bewegung reduzieren“ oder aktivem Datensparmodus
 * bleibt das erste Bild als Standbild stehen.
 */

const FRAME_COUNT = 60;
const MAX_PIXEL_RATIO = 2;

interface NetworkInformationLike {
  saveData?: boolean;
}

function framePath(index: number): string {
  return `assets/images/tree-fall/f${String(index).padStart(3, "0")}.webp`;
}

/**
 * Ladereihenfolge: erst grob verteilte Bilder, dann die Lücken füllen.
 * So ist schon früh der ganze Bewegungsablauf grob abspielbar.
 */
function progressiveLoadOrder(count: number): number[] {
  const order: number[] = [];
  const seen = new Set<number>();
  for (const step of [12, 6, 3, 1]) {
    for (let index = 0; index < count; index += step) {
      if (!seen.has(index)) {
        seen.add(index);
        order.push(index);
      }
    }
  }
  if (!seen.has(count - 1)) {
    order.splice(1, 0, count - 1);
  }
  return order;
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function shouldAnimate(): boolean {
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const connection = (navigator as Navigator & { connection?: NetworkInformationLike }).connection;
  return !prefersReducedMotion && connection?.saveData !== true;
}

interface TreeFallElements {
  container: HTMLElement;
  servicesSection: HTMLElement;
  hero: HTMLElement;
  contactSection: HTMLElement;
  canvas: HTMLCanvasElement;
  context: CanvasRenderingContext2D;
}

/** Sucht alle benötigten Elemente; `null`, wenn eines fehlt. */
function queryElements(): TreeFallElements | null {
  const container = document.querySelector<HTMLElement>(".tree-fall");
  const servicesSection = document.querySelector<HTMLElement>(".services");
  const hero = document.querySelector<HTMLElement>(".hero");
  const contactSection = document.querySelector<HTMLElement>(".contact");
  const canvas = document.createElement("canvas");
  const context = canvas.getContext("2d");
  if (!container || !servicesSection || !hero || !contactSection || !context) {
    return null;
  }
  return { container, servicesSection, hero, contactSection, canvas, context };
}

export function initTreeFall(): void {
  const elements = shouldAnimate() ? queryElements() : null;
  if (!elements) {
    return;
  }
  const { container, servicesSection, hero, contactSection, canvas, context } = elements;

  canvas.className = "tree-fall-canvas";
  container.append(canvas);
  document.documentElement.classList.add("tree-fall-active");

  const portraitQuery = window.matchMedia("(orientation: portrait)");
  const frames: (HTMLImageElement | undefined)[] = new Array(FRAME_COUNT);
  let drawnFrame: HTMLImageElement | undefined;
  let renderScheduled = false;

  /** Fortschritt 0…1 des Falls, abhängig von Ausrichtung und Scrollposition. */
  function scrollProgress(): number {
    const viewportHeight = window.innerHeight;
    if (portraitQuery.matches) {
      const start = hero.getBoundingClientRect().bottom - viewportHeight * 0.5;
      const end = contactSection.getBoundingClientRect().top - viewportHeight * 0.4;
      return clamp(-start / (end - start), 0, 1);
    }
    const rect = servicesSection.getBoundingClientRect();
    const start = rect.top - viewportHeight * 0.6;
    const end = rect.bottom - viewportHeight;
    return clamp(-start / (end - start), 0, 1);
  }

  /** Nächstgelegenes bereits geladenes Bild zum gewünschten Index. */
  function nearestLoadedFrame(targetIndex: number): HTMLImageElement | undefined {
    for (let distance = 0; distance < FRAME_COUNT; distance++) {
      const before = frames[targetIndex - distance];
      if (before) return before;
      const after = frames[targetIndex + distance];
      if (after) return after;
    }
    return undefined;
  }

  function resizeCanvas(): boolean {
    const pixelRatio = Math.min(window.devicePixelRatio || 1, MAX_PIXEL_RATIO);
    const width = Math.round(container.clientWidth * pixelRatio);
    const height = Math.round(container.clientHeight * pixelRatio);
    if (canvas.width === width && canvas.height === height) {
      return false;
    }
    canvas.width = width;
    canvas.height = height;
    return true;
  }

  /** Zeichnet das Bild wie `object-fit: cover`. */
  function drawCover(image: HTMLImageElement): void {
    const scale = Math.max(canvas.width / image.naturalWidth, canvas.height / image.naturalHeight);
    const drawWidth = image.naturalWidth * scale;
    const drawHeight = image.naturalHeight * scale;
    context.imageSmoothingQuality = "high";
    context.drawImage(
      image,
      (canvas.width - drawWidth) / 2,
      (canvas.height - drawHeight) / 2,
      drawWidth,
      drawHeight,
    );
  }

  function render(): void {
    renderScheduled = false;
    const resized = resizeCanvas();
    const targetIndex = Math.round(scrollProgress() * (FRAME_COUNT - 1));
    const frame = nearestLoadedFrame(targetIndex);
    if (frame && (frame !== drawnFrame || resized)) {
      drawCover(frame);
      drawnFrame = frame;
    }
  }

  function scheduleRender(): void {
    if (!renderScheduled) {
      renderScheduled = true;
      requestAnimationFrame(render);
    }
  }

  function loadFrames(): void {
    for (const index of progressiveLoadOrder(FRAME_COUNT)) {
      const image = new Image();
      image.decoding = "async";
      image.src = framePath(index);
      image
        .decode()
        .then(() => {
          frames[index] = image;
          scheduleRender();
        })
        .catch(() => {
          // Fehlendes Bild: Es wird einfach das nächstgelegene gezeigt.
        });
    }
  }

  window.addEventListener("scroll", scheduleRender, { passive: true });
  window.addEventListener("resize", scheduleRender);
  portraitQuery.addEventListener("change", scheduleRender);

  // Erst nach dem Startbild laden, damit der erste Eindruck nicht leidet.
  if (document.readyState === "complete") {
    loadFrames();
  } else {
    window.addEventListener("load", loadFrames, { once: true });
  }
}
