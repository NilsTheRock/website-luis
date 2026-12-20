/**
 * Einstiegspunkt für alle Seiten.
 *
 * Die Seite muss ohne JavaScript vollständig benutzbar bleiben. Skripte
 * ergänzen nur (Progressive Enhancement).
 */

import { initMenu } from "./menu.js";
import { initTreeFall } from "./tree-fall.js";

/**
 * Markiert das Dokument als „JS aktiv“, damit CSS gezielt
 * Verbesserungen nur dann anwenden kann (Selektor `.js`).
 */
function markJavaScriptAvailable(root: HTMLElement): void {
  root.classList.add("js");
}

markJavaScriptAvailable(document.documentElement);
initMenu();
initTreeFall();
