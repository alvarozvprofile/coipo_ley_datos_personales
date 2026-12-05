"""v5.1: enlace directo ?u=<id>#<vista>, firmante de DP-2026-000111 y encabezado como <button>.
Uso: python -X utf8 pruebas/probar_v51.py"""
import sys, pathlib
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent; base = (R / "index.html").as_uri()
f = 0
def ok(c, m):
    global f; print(("OK   " if c else "FALLA"), m); f += (not c)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); err = []
    pg.on("pageerror", lambda e: err.append(str(e))); pg.on("console", lambda m: m.type == "error" and err.append(m.text))
    for u, v, sel in [("fis0", "casos", "tr"), ("dpo", "bitacora", "#vista"), ("fis3", "reportes", ".kpi"), ("u1", "mis", "#vista"), ("dir0", "casos", "#vista")]:
        pg.goto(f"{base}?u={u}#{v}"); pg.wait_for_timeout(200)
        ok(pg.locator("#login").is_hidden() and pg.evaluate("location.hash") == "#" + v and pg.locator(sel).count() > 0, f"enlace directo ?u={u}#{v}")
    pg.goto(f"{base}?u=noexiste#casos"); ok(pg.locator("#login").is_visible(), "id inexistente: queda en el ingreso")
    pg.goto(f"{base}?u=u1#acuse"); ok(pg.evaluate("location.hash") == "#inicio", "acuse sin caso: va al inicio")
    pg.goto(f"{base}?u=fis0#casos"); pg.locator("#btn-salir").click(); ok("u=" not in pg.url, "salir quita ?u")
    pg.goto(f"{base}?u=fis0#casos"); pg.get_by_text("DP-2026-000111").first.click(); pg.wait_for_timeout(200)
    t = pg.locator("body").inner_text(); ok("Director" in t and "Carta Oficial N° 18" in t, "DP-2026-000111 muestra el firmante")
    ok(pg.evaluate("document.querySelector('#app-home').tagName") == "BUTTON", "app-home es <button>")
    pg.goto(f"{base}?u=fis0#reportes"); pg.locator("#app-home").focus(); pg.keyboard.press("Enter"); pg.wait_for_timeout(100)
    ok(pg.evaluate("location.hash") == "#inicio", "app-home con Enter vuelve al inicio")
    ok(not err, "sin errores: " + " | ".join(err[:3]))
    b.close()
print(f"{f} fallas"); sys.exit(1 if f else 0)
