/**
 * Fäll-Sequenz: spielt Einzelbilder einer Baumfällung passend zur
 * Scrollposition ab – vorwärts beim Runter-, rückwärts beim Hochscrollen.
 *
 * Drei Darstellungen, je nach Bildschirm (Layout dazu in site.css):
 * - "background" (Hochformat): Bild liegt fest im Seitenhintergrund. Der Fall
 *   läuft auf der Bühne zwischen Startbereich und Leistungen ohne Schleier,
 *   danach blendet der Schleier für die Lesbarkeit ein.
 * - "pinned" (Querformat mit genug Höhe): Leistungen und Video bleiben stehen,
 *   während der Baum fällt.
 * - "still" (niedriges Querformat, z. B. Handy quer): nur Standbild.
 *
 * Ohne JavaScript, bei „Bewegung reduzieren“ oder aktivem Datensparmodus
 * bleibt überall das erste Bild als Standbild stehen.
 */

const FRAME_COUNT = 60;
const MAX_PIXEL_RATIO = 2;

type DisplayMode = "background" | "pinned" | "still";

interface NetworkInformationLike {
  saveData?: boolean;
}

interface TreeFallElements {
  container: HTMLElement;
  header: HTMLElement;
  hero: HTMLElement;
  servicesSection: HTMLElement;
  servicesLayout: HTMLElement;
  canvas: HTMLCanvasElement;
  context: CanvasRenderingContext2D;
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

/** Sucht alle benötigten Elemente; `null`, wenn eines fehlt. */
function queryElements(): TreeFallElements | null {
  const container = document.querySelector<HTMLElement>(".tree-fall");
  const header = document.querySelector<HTMLElement>(".site-header");
  const hero = document.querySelector<HTMLElement>(".hero");
  const servicesSection = document.querySelector<HTMLElement>(".services");
  const servicesLayout = document.querySelector<HTMLElement>(".services-layout");
  const canvas = document.createElement("canvas");
  const context = canvas.getContext("2d");
  if (!container || !header || !hero || !servicesSection || !servicesLayout || !context) {
    return null;
  }
  return { container, header, hero, servicesSection, servicesLayout, canvas, context };
}

export function initTreeFall(): void {
  const elements = shouldAnimate() ? queryElements() : null;
  if (!elements) {
    return;
  }
  const { container, header, hero, servicesSection, servicesLayout, canvas, context } = elements;

  canvas.className = "tree-fall-canvas";
  container.append(canvas);
  document.documentElement.classList.add("tree-fall-active");

  // Muss zu den Media Queries in site.css passen.
  const portraitQuery = window.matchMedia("(orientation: portrait)");
  const pinnedQuery = window.matchMedia("(orientation: landscape) and (min-height: 35rem)");
  const frames: (HTMLImageElement | undefined)[] = new Array(FRAME_COUNT);
  let framesRequested = false;
  let drawnFrame: HTMLImageElement | undefined;
  let veilOpacity = -1;
  let renderScheduled = false;

  function displayMode(): DisplayMode {
    if (portraitQuery.matches) return "background";
    if (pinnedQuery.matches) return "pinned";
    return "still";
  }

  /**
   * Hochformat: Fall beginnt, wenn der Startbereich zur Hälfte weggescrollt
   * ist, und endet, kurz bevor die Leistungen unten hereinkommen.
   */
  function backgroundProgress(viewportHeight: number): number {
    const heroBottom = hero.getBoundingClientRect().bottom;
    const servicesTop = servicesLayout.getBoundingClientRect().top;
    const start = viewportHeight * 0.6;
    const distance = servicesTop - heroBottom - viewportHeight * 0.4;
    return clamp((start - heroBottom) / distance, 0, 1);
  }

  /** Querformat: Fall läuft genau, solange der Abschnitt angeheftet ist. */
  function pinnedProgress(viewportHeight: number): number {
    const headerHeight = header.offsetHeight;
    const rect = servicesSection.getBoundingClientRect();
    const distance = rect.height - (viewportHeight - headerHeight);
    return clamp((headerHeight - rect.top) / distance, 0, 1);
  }

  /** Schleier erst einblenden, wenn die Leistungen ins Bild kommen. */
  function updateVeil(viewportHeight: number): void {
    const servicesTop = servicesLayout.getBoundingClientRect().top;
    const opacity = Math.round(clamp((viewportHeight - servicesTop) / (viewportHeight * 0.4), 0, 1) * 100) / 100;
    if (opacity !== veilOpacity) {
      veilOpacity = opacity;
      container.style.setProperty("--veil-opacity", String(opacity));
    }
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
    const mode = displayMode();
    if (mode === "still") {
      return;
    }
    loadFrames();

    const viewportHeight = window.innerHeight;
    let progress: number;
    if (mode === "background") {
      progress = backgroundProgress(viewportHeight);
      updateVeil(viewportHeight);
    } else {
      progress = pinnedProgress(viewportHeight);
    }

    const resized = resizeCanvas();
    const frame = nearestLoadedFrame(Math.round(progress * (FRAME_COUNT - 1)));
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

  /** Lädt alle Bilder einmalig, sobald eine animierte Darstellung gebraucht wird. */
  function loadFrames(): void {
    if (framesRequested || document.readyState !== "complete") {
      return;
    }
    framesRequested = true;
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
  pinnedQuery.addEventListener("change", scheduleRender);
  // Bilder erst nach dem Startbild laden, damit der erste Eindruck nicht leidet.
  window.addEventListener("load", scheduleRender, { once: true });
  scheduleRender();
}
