"""Comprueba el APK en el WebView del emulador sin conexión externa."""
import subprocess
import time

from playwright.sync_api import expect, sync_playwright


def adb(*args):
    return subprocess.check_output(("adb", *args), text=True).strip()


paquete = "ni.edu.nexolineal"
adb("shell", "svc", "wifi", "disable")
adb("shell", "svc", "data", "disable")
adb("shell", "am", "start", "-n", paquete+"/.MainActivity")
for _ in range(45):
    pid = adb("shell", "pidof", paquete) if paquete in adb("shell", "ps", "-A") else ""
    if pid and f"webview_devtools_remote_{pid}" in adb("shell", "cat", "/proc/net/unix"):
        break
    time.sleep(2)
else:
    raise RuntimeError("El WebView del APK no se inició.")
adb("forward", "tcp:9222", f"localabstract:webview_devtools_remote_{pid}")
with sync_playwright() as api:
    # El WebView no permite al depurador configurar las descargas del navegador.
    navegador = api.chromium.connect_over_cdp(
        "http://127.0.0.1:9222", no_defaults=True, timeout=30000
    )
    pagina = navegador.contexts[0].pages[0]
    pagina.goto("https://localhost/#basica")
    capacidades = pagina.evaluate("({agente:navigator.userAgent,popover:typeof HTMLElement.prototype.showPopover === 'function',selector:CSS.supports('selector(:popover-open)')})")
    print("WebView del emulador:", capacidades, flush=True)
    assert capacidades["popover"] and capacidades["selector"], "El WebView del emulador no admite el selector de interfaz existente."
    pagina.wait_for_function("typeof pythonEstaListo === 'function' && pythonEstaListo()", timeout=120000)
    pagina.locator("#basica-expresion").fill("2+2")
    pagina.locator("#basica-calcular").click()
    expect(pagina.locator("#basica-resultado annotation").first).to_have_text("4", timeout=120000)
    pagina.locator("#basica-limpiar").click()
    expect(pagina.locator("#basica-expresion")).to_have_value("")
    expect(pagina.locator("#basica-resultado .num-tarjeta")).to_have_count(0)
    # La activación con teclado evita depender del teclado virtual y sus coordenadas.
    pagina.locator("#basica-expresion").press("Tab")
    menu = pagina.locator("#nexo-menu-movil")
    if menu.is_visible() and menu.get_attribute("aria-expanded") == "false":
        menu.press("Enter")
    try:
        pagina.locator('#nexo-sidebar [data-accion-nexo="interfaces"]').press("Enter")
        expect(pagina.locator("#nexo-interfaces")).to_be_visible()
        pagina.locator('[data-interfaz-destino="taller"]').press("Enter")
    except Exception:
        if not pagina.is_closed():
            try:
                print(pagina.locator("body").inner_text(timeout=5000)[-6000:], flush=True)
                print(pagina.evaluate("({ancho:innerWidth,alto:innerHeight,foco:document.activeElement.id,interfaz:document.documentElement.dataset.interfaz})"), flush=True)
            except Exception as diagnostic_error:
                print(f"No se pudo consultar el estado del WebView: {diagnostic_error}", flush=True)
        raise
    expect(pagina.locator("#mesa")).to_be_visible()
