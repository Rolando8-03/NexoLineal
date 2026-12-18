import json
import os
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

URL = os.environ.get("NEXO_URL", "http://127.0.0.1:8124/").rstrip("/") + "/"
DESTINO = Path(os.environ.get("NEXO_EVIDENCIAS", "evidencias/refactorizacion"))
ANCHOS = (320, 390, 768, 1440, 1920)


def navegacion(page, selector):
    if page.viewport_size["width"] <= 760 and page.locator("#nexo-menu-movil").get_attribute("aria-expanded") == "false":
        page.locator("#nexo-menu-movil").click()
    page.locator("#nexo-sidebar").locator(selector).click()


def comprobar_ancho(page, contexto):
    fallos = page.evaluate("""() => {
      const elementos = document.querySelectorAll('#nexo-trabajo,.sis-result-panel,.sis-result-card,.sis-step,.alg-panel,.num-tarjeta');
      return [...elementos].filter(e => e.getClientRects().length).filter(e => {
        const r=e.getBoundingClientRect();
        return r.width > innerWidth + 1 || r.left < -1 || r.right > innerWidth + 1;
      }).map(e => [e.id,e.className,e.getBoundingClientRect().width]);
    }""")
    assert not fallos, (contexto, fallos)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), contexto
    if page.locator("html").get_attribute("data-interfaz") == "taller":
        marco = page.locator("#mesa").bounding_box()
        assert abs(marco["y"]) <= 1, (contexto, marco)
        assert page.locator("#contenido-mesa").evaluate("e => e.scrollHeight >= e.clientHeight && e.clientHeight > 100"), contexto
    if page.viewport_size["width"] <= 760 and page.locator("html").get_attribute("data-interfaz") == "consola":
        menu = page.locator("#nexo-menu-movil").bounding_box()
        marca = page.locator("#inicio-marca").bounding_box()
        assert menu["y"] >= marca["y"] + marca["height"], (contexto, "El menú tapa el logotipo")
    assert not page.locator(".katex-error:visible").count(), contexto


def comprobar_temas_y_tamanos(page, piel, modulo):
    for ancho in ANCHOS:
        page.set_viewport_size({"width": ancho, "height": 900 if ancho > 760 else 844})
        for tema in ("oscuro", "claro"):
            if page.locator("html").get_attribute("data-tema") != tema:
                navegacion(page, '[data-accion-nexo="tema"]')
                expect(page.locator("html")).to_have_attribute("data-tema", tema)
                if ancho <= 760:
                    page.locator("#nexo-menu-movil").click()
            comprobar_ancho(page, (piel, modulo, ancho, tema))
            tarjetas = page.locator(".sis-result-card:visible,.num-tarjeta:visible")
            if tarjetas.count():
                contraste = tarjetas.first.evaluate("""e => {
                  const canales = color => color.match(/[\d.]+/g).map(Number);
                  const luminancia = color => canales(color).slice(0,3).map(v => v/255)
                    .map(v => v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4)
                    .reduce((s,v,i) => s+v*[.2126,.7152,.0722][i],0);
                  let fondo = getComputedStyle(e).backgroundColor;
                  let padre = e;
                  while (canales(fondo)[3] === 0) {
                    const gradiente = getComputedStyle(padre).backgroundImage.match(/rgba?\([^)]+\)/);
                    if (gradiente) {fondo = gradiente[0];break;}
                    if (!padre.parentElement) break;
                    padre = padre.parentElement;
                    fondo = getComputedStyle(padre).backgroundColor;
                  }
                  const a = luminancia(getComputedStyle(e).color), b = luminancia(fondo);
                  return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
                }""")
                assert contraste >= 4.5, (piel, tema, modulo, contraste)
        if ancho in (390, 1440):
            page.screenshot(path=str(DESTINO / f"{piel}-{modulo}-{ancho}.png"))
    page.set_viewport_size({"width":390,"height":844})
    print(piel, modulo, "5 anchos y ambos temas", flush=True)


def comprobar_sistemas(page, piel):
    page.goto(URL + "#sistemas")
    page.wait_for_function("typeof pythonEstaListo === 'function' && pythonEstaListo()", timeout=120000)
    metodos = ("gauss", "gauss-jordan", "inversa", "cramer", "lu", "igualacion", "sustitucion", "reduccion", "jacobi", "gauss-seidel")
    for metodo in metodos:
        otro = page.get_by_role("button", name="Resolver otro ejercicio", exact=True)
        if otro.is_visible():
            otro.click()
            confirmacion = page.get_by_role("button", name="Resolver otro", exact=True)
            if confirmacion.is_visible():
                confirmacion.click()
        page.locator("#sistema-metodo").select_option(metodo)
        page.locator("#btn-ejemplo-sistema").click()
        page.locator("#btn-resolver-sistema").click()
        expect(page.locator("#sistema-configuracion")).to_be_hidden(timeout=120000)
        expect(page.locator(".swal2-popup")).to_be_hidden(timeout=120000)
        assert not page.locator("#resultado-sistema .katex-error").count(), (piel, metodo)
        comprobar_ancho(page, (piel, metodo))
        if piel == "taller":
            page.locator("#contenido-mesa").evaluate("e => e.scrollHeight")
            page.locator("#contenido-mesa").press("End")
            comprobar_ancho(page, (piel, metodo, "fin"))
    comprobar_temas_y_tamanos(page, piel, "sistemas")


def comprobar_algebra(page, piel, modulo):
    page.goto(URL + "#" + modulo)
    base = page.locator("#vista-" + modulo)
    base.locator("[data-ejemplo]").click()
    base.locator("button[type=submit]").click()
    expect(base.locator(".alg-resultados")).to_be_visible(timeout=120000)
    expect(base.locator("button[type=submit]")).to_be_enabled(timeout=120000)
    comprobar_temas_y_tamanos(page, piel, modulo)


def comprobar_calculadora(page, piel):
    page.goto(URL + "#basica")
    for expresion in ("e^(2x)", "exp(2x)", "e^(x^2-3x+2)", "d/dx(e^(2x)) @ 0", "integral(e^(2x),0,1)"):
        page.locator("#basica-expresion").fill(expresion)
        page.locator("#basica-calcular").click()
        expect(page.locator("#basica-calcular")).to_be_enabled(timeout=120000)
        expect(page.locator("#basica-resultado annotation").first).to_be_attached(timeout=120000)
        assert not page.locator(".swal2-popup:visible").count(), (piel, expresion)
    page.locator(".calc-teclado summary").click()
    page.locator("#basica-expresion").fill("")
    page.locator('[data-tecla="e^()"]').click()
    expect(page.locator("#basica-expresion")).to_have_value("e^()")
    assert page.locator("#basica-expresion").evaluate("e => e.selectionStart") == 3
    page.locator("#basica-expresion").press("2")
    page.locator("#basica-expresion").press("x")
    expect(page.locator("#basica-expresion")).to_have_value("e^(2x)")
    page.locator("#basica-calcular").click()
    expect(page.locator("#basica-calcular")).to_be_enabled(timeout=120000)
    comprobar_temas_y_tamanos(page, piel, "calculadora")
    page.goto(URL + "#graficador")
    page.locator("#num-funcion").fill("1/x")
    page.locator("#num-calcular").click()
    page.wait_for_function("document.querySelector('#num-resultados .calc-plot')?.data?.length === 2", timeout=120000)
    assert not page.locator("#num-resultados img.num-grafica").count()
    comprobar_temas_y_tamanos(page, piel, "graficadora")


def comprobar_selector(page, piel):
    navegacion(page, '[data-accion-nexo="interfaces"]')
    selector = page.locator("#nexo-interfaces")
    expect(selector).to_be_visible()
    assert not page.locator("#nexo-dialogo:modal").count()
    expect(selector.locator("iframe")).to_have_count(3)
    for frame in selector.locator("iframe").all():
        expect(frame).to_have_attribute("src", re.compile(r"assets/interfaces/(planos|taller|consola)\.html"))
    caja = selector.bounding_box()
    assert 0 <= caja["x"] and caja["x"] + caja["width"] <= page.viewport_size["width"] + 1
    for destino in ("planos", "consola", "taller", piel):
        page.locator(f'[data-interfaz-destino="{destino}"]').click()
        expect(page.locator("html")).to_have_attribute("data-interfaz", destino)
        navegacion(page, '[data-accion-nexo="interfaces"]')
    page.keyboard.press("Escape")
    if page.viewport_size["width"] <= 760 and page.locator("#nexo-menu-movil").get_attribute("aria-expanded") == "true":
        page.locator("#nexo-menu-movil").click()


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as api:
        browser = api.chromium.launch()
        for piel in ("planos", "taller", "consola"):
            context = browser.new_context(viewport={"width":390,"height":844}, has_touch=True, reduced_motion="reduce")
            context.add_init_script("if (window.top === window) {localStorage.setItem('nexolineal.interfaz', " + json.dumps(json.dumps(piel)) + ");}")
            page = context.new_page()
            errores = []
            page.on("pageerror", lambda e: errores.append(str(e)))
            comprobar_sistemas(page, piel)
            comprobar_selector(page, piel)
            for modulo in ("vectores", "matrices", "transformaciones"):
                comprobar_algebra(page, piel, modulo)
            comprobar_calculadora(page, piel)
            assert not errores, (piel, errores)
            context.close()
        browser.close()


if __name__ == "__main__":
    main()
