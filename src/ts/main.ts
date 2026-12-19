/**
 * Einstiegspunkt für alle Seiten.
 *
 * Die Seite muss ohne JavaScript vollständig benutzbar bleiben. Skripte
 * ergänzen nur (Progressive Enhancement).
 */

/**
 * Markiert das Dokument als „JS aktiv“, damit CSS gezielt
 * Verbesserungen nur dann anwenden kann (Selektor `.js`).
 */
function markJavaScriptAvailable(root: HTMLElement): void {
  root.classList.add("js");
}

markJavaScriptAvailable(document.documentElement);
