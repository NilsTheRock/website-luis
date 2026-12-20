/**
 * Mobiles Menü. Öffnen und Schließen übernimmt das native Popover-API
 * (funktioniert ohne JavaScript). Hier wird nur ergänzt, dass sich das Menü
 * nach dem Antippen eines Links schließt.
 */
export function initMenu(): void {
  const menu = document.getElementById("site-menu");
  if (!menu || typeof menu.hidePopover !== "function") {
    return;
  }

  menu.addEventListener("click", (event) => {
    const target = event.target;
    if (target instanceof Element && target.closest("a")) {
      menu.hidePopover();
    }
  });
}
