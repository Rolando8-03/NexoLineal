"""Verifica las explicaciones de las fichas y la limpieza después de resolver."""
import os
from playwright.sync_api import expect, sync_playwright

URL = os.environ.get("NEXO_URL", "http://127.0.0.1:8123/").rstrip("/") + "/"
FICHAS = ("[data-sis-help], .sis-result-card, .sis-step, .num-tarjeta, .num-metricas > div, "
          ".iter-superficie, .iter-aproximacion, .iter-desplegable, "
          ".iter-paso-orden, .raiz-sustituciones details, .calc-identidad-ficha")


def abrir(page, ruta):
    page.goto(URL + "#" + ruta)
    page.wait_for_function("typeof pythonEstaListo === 'function' && pythonEstaListo()", timeout=120000)


def comprobar_ayudas(page, panel, interaccion=True):
    fichas = panel.locator(FICHAS)
    assert fichas.count(), "No hay fichas para comprobar"
    faltantes = fichas.evaluate_all("els => els.filter(e => !e.dataset.sisHelp?.trim()).map(e => e.textContent.slice(0,80))")
    assert not faltantes, faltantes
    if not interaccion:
        return
    visibles = fichas.filter(visible=True)
    ficha = visibles.first
    if ficha.evaluate("e => e.tagName === 'DETAILS'"):
        ficha = ficha.locator("summary")
    anterior = ficha.get_attribute("aria-describedby")
    page.mouse.move(0, 0)
    ficha.focus()
    tooltip = page.locator("#nexo-explicacion-resultado")
    expect(tooltip).to_be_visible()
    assert tooltip.inner_text().strip()
    assert "nexo-explicacion-resultado" in ficha.evaluate("e => (e.closest('[data-sis-help]') || e).getAttribute('aria-describedby')")
    caja = tooltip.bounding_box()
    assert caja["x"] >= 0 and caja["x"] + caja["width"] <= page.viewport_size["width"] + 1
    ficha.press("Escape")
    expect(tooltip).to_be_hidden()
    assert ficha.get_attribute("aria-describedby") == anterior
    page.mouse.move(0, 0)
    ficha.hover(position={"x": 5, "y": 5})
    expect(tooltip).to_be_visible()
    page.mouse.move(0, 0)
    expect(tooltip).to_be_hidden()


def vaciar_algebra(page, ruta, grupo=None):
    abrir(page, ruta)
    base = page.locator("#vista-" + ruta)
    if grupo:
        selector = base.locator('[name="grupo"]')
        opciones = selector.locator("option").evaluate_all("els => els.map(e => e.value)")
        if grupo in opciones:
            selector.select_option(grupo)
        else:
            base.get_by_text("Herramientas adicionales", exact=True).click()
            base.locator('[name="herramienta_' + ruta + '"]').select_option(grupo)
    base.locator("[data-ejemplo]").click()
    base.locator("[type=submit]").click()
    panel = base.locator(".alg-resultados")
    expect(panel).to_be_visible(timeout=120000)
    expect(base.locator("[type=submit]")).to_be_enabled(timeout=120000)
    comprobar_ayudas(page, panel)
    for tab in panel.locator("[role=tab]").all():
        tab.click()
        comprobar_ayudas(page, panel.locator('[role=tabpanel]:visible'), interaccion=False)
    if ruta == "transformaciones" and base.locator("[data-limpiar]").is_visible():
        base.locator("[data-limpiar]").click()
    else:
        panel.locator("[data-otro]").click()
        page.get_by_role("button", name="Cancelar", exact=True).click()
        expect(panel).to_be_visible()
        panel.locator("[data-otro]").click()
        page.get_by_role("button", name="Resolver otro", exact=True).click()
    expect(base.locator("form")).to_be_visible()
    expect(panel).to_be_hidden()
    controles = base.locator('form textarea, form input[type=text], form input[data-celda-matriz]')
    assert controles.count()
    assert controles.evaluate_all("els => els.every(e => !e.value.trim())"), (ruta, grupo, controles.evaluate_all("els => els.map(e => [e.name,e.value])"))
    # No debe reaparecer el borrador al reconstruir el formulario.
    if ruta in ("matrices", "transformaciones"):
        page.reload()
        expect(page.locator("#vista-" + ruta + " form")).to_be_visible()
        assert page.locator("#vista-" + ruta + " form textarea, #vista-" + ruta + " form input[type=text]").evaluate_all("els => els.every(e => !e.value.trim())")


def sistemas(page, metodo):
    abrir(page, "sistemas")
    page.locator("#sistema-metodo").select_option(metodo)
    page.locator("#btn-ejemplo-sistema").click()
    page.locator("#btn-resolver-sistema").click()
    expect(page.locator("#sistema-configuracion")).to_be_hidden(timeout=120000)
    expect(page.locator(".swal2-popup")).to_be_hidden(timeout=120000)
    panel = page.locator("#iter-resultados" if metodo in ("jacobi", "gauss-seidel", "sor") else "#resultado-sistema")
    comprobar_ayudas(page, panel)
    for tab in panel.locator("[role=tab]").all():
        tab.click()
        comprobar_ayudas(page, panel.locator('[role=tabpanel]:visible'), interaccion=False)
    panel.get_by_role("button", name="Resolver otro ejercicio", exact=True).click()
    page.get_by_role("button", name="Resolver otro", exact=True).click()
    expect(page.locator("#sistema-configuracion")).to_be_visible()
    expect(panel).to_be_hidden()
    assert not page.locator("#sistema-texto").input_value()
    celdas = page.locator("#sistema-configuracion input.matrix-grid-input:visible")
    assert celdas.evaluate_all("els => els.every(e => !e.value || Number(e.value) === 0)")


def numericos(page, ruta, sub=None):
    abrir(page, ruta)
    if sub:
        page.locator(f'[data-error-tab="{sub}"]').click()
    if ruta == "raices":
        page.locator("#num-metodo").select_option("newton")
        page.locator("#num-funcion").fill("x^2-2")
        page.locator("#num-a").fill("1")
    page.locator("#num-calcular").click()
    panel = page.locator("#num-resultados")
    expect(panel.locator(".num-tarjeta").first).to_be_visible(timeout=120000)
    comprobar_ayudas(page, panel)
    for tab in panel.locator("[role=tab]").all():
        tab.click()
        comprobar_ayudas(page, panel.locator('[role=tabpanel]:visible'), interaccion=False)
    page.locator("#num-limpiar").click()
    expect(panel.locator(".num-tarjeta")).to_have_count(0)
    assert page.locator("#num-form input:not([type=checkbox])").evaluate_all("els => els.filter(e => !/tolerancia|max_iter|h$|decimales/.test(e.id)).every(e => !e.value)")
    if ruta == "raices":
        expect(page.locator("#num-metodo")).to_have_value("newton")
        expect(page.locator("#num-criterio")).to_have_value("porcentual")


def calculadora(page):
    abrir(page, "basica")
    for modo, expresion in (("", "d/dx(x^2) @ 2"), ("edo_numerica", "y'=x+y")):
        page.locator("#basica-modo").select_option(modo)
        page.locator("#basica-expresion").fill(expresion)
        if modo:
            for campo, valor in (("edo_x0", "0"), ("edo_y0", "1"), ("edo_xf", "1"), ("edo_paso", "4")):
                page.locator("#" + campo).fill(valor)
        page.locator("#basica-calcular").click()
        panel = page.locator("#basica-resultado")
        expect(panel.locator(".num-tarjeta").first).to_be_visible(timeout=120000)
        comprobar_ayudas(page, panel)
        page.locator("#basica-limpiar").click()
        expect(panel.locator(".num-tarjeta")).to_have_count(0)
        expect(page.locator("#basica-expresion")).to_have_value("")
        assert page.locator("#basica-datos input, #basica-ajustes input").evaluate_all("els => els.every(e => !e.value)")
    page.locator("#basica-modo").select_option("")
    page.locator("#calc-identidades > summary").click()
    for familia in ("cocientes", "reciprocas", "cofunciones", "pitagoricas", "productos"):
        page.locator(f'[data-familia="{familia}"]').click()
        selector = '[data-triangulo="0"]' if familia == "pitagoricas" else '[data-vertice="sin"]'
        page.locator(selector).press("Enter")
        comprobar_ayudas(page, page.locator("#calc-identidad"))


def conjuntos(page):
    abrir(page, "conjuntos")
    form = page.locator("#conjuntos-form")
    for modo in ("elementos", "cantidades"):
        form.locator("[name=modo]").select_option(modo)
        page.locator("#conjuntos-ejemplo").click()
        form.locator("[type=submit]").click()
        panel = page.locator("#conjuntos-resultado")
        expect(panel).to_be_visible(timeout=120000)
        comprobar_ayudas(page, panel)
        page.locator("#conjuntos-limpiar").click()
        expect(panel).to_be_hidden()
        assert form.locator("input:not([type=checkbox]), textarea").evaluate_all("els => els.every(e => !e.value)")


if __name__ == "__main__":
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None,
                                      args=["--no-sandbox", "--enable-unsafe-swiftshader"])
        for piel in ("planos", "consola", "taller"):
            page = browser.new_page(viewport={"width":1280, "height":900}, reduced_motion="reduce")
            page.add_init_script("localStorage.setItem('nexolineal.interfaz', JSON.stringify(" + repr(piel) + "))")
            errores = []
            page.on("pageerror", lambda error: errores.append(str(error)))
            for ruta, grupo in (("vectores", None), ("vectores", "expresion"), ("vectores", "espacio"),
                                ("matrices", None), ("matrices", "determinante_inversa"), ("transformaciones", None)):
                vaciar_algebra(page, ruta, grupo)
                print(piel, ruta, grupo or "principal", flush=True)
            for metodo in ("gauss", "gauss-jordan", "inversa", "cramer", "lu", "igualacion", "sustitucion", "reduccion", "jacobi", "gauss-seidel"):
                sistemas(page, metodo)
                print(piel, metodo, flush=True)
            for ruta, sub in (("raices", None), ("errores", None), ("errores", "comparacion"),
                              ("errores", "propagacion"), ("errores", "maclaurin"), ("posicional", None), ("graficador", None)):
                numericos(page, ruta, sub)
                print(piel, ruta, sub or "principal", flush=True)
            calculadora(page)
            conjuntos(page)
            assert not errores, (piel, errores)
            page.close()
            print(piel, "ayudas y limpieza verificadas", flush=True)
        browser.close()
