"""Recorrido con Chromium. Inicia Programa8_Grupo4.py --sin-abrir antes de ejecutarlo."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

url = os.environ.get("NEXO_URL","http://127.0.0.1:8123/")
destino = Path(os.environ.get("NEXO_EVIDENCIAS","evidencias/refactorizacion"))
destino.mkdir(parents=True,exist_ok=True)

def recorrer(browser, ancho):
    page = browser.new_page(viewport={"width":ancho,"height":860},has_touch=ancho<500)
    errores = []
    page.on("pageerror", lambda error: errores.append(str(error)))
    page.goto(url+"#vectores")
    page.wait_for_function("typeof pythonEstaListo === 'function' && pythonEstaListo()")
    form = page.locator("#vista-vectores form")
    def activar(boton):
        if ancho <= 760 and boton.evaluate("e => Boolean(e.closest('#nexo-sidebar'))"):
            if page.locator("#nexo-menu-movil").get_attribute("aria-expanded") == "false":
                page.locator("#nexo-menu-movil").click()
        boton.tap() if ancho<500 else boton.press("Enter")
    form.get_by_text("Herramientas adicionales", exact=True).click()
    form.locator("[name=herramienta_vectores]").select_option("expresion")
    expect(form.locator('[name=cantidadEscalares]')).to_have_value("0")
    form.locator('[name=cantidadEscalares]').fill("1")
    for nombre,valor in (("v1","(1,2,3)"),("v2","(2,0,3)"),("expresion","c1v1")):
        form.locator(f'[name={nombre}]').fill(valor)
    activar(form.locator('button[type=submit]'))
    expect(form.locator('[role=alert]')).to_contain_text("c1")
    form.locator('[name=expresion]').fill("v1+v2")
    page.keyboard.press("Control+k")
    expect(page.locator("#nexo-dialogo")).to_be_visible()
    form.locator('[name=v2]').click()
    expect(form.locator('[name=v2]')).to_be_focused()
    expect(page.locator("#nexo-dialogo")).not_to_be_visible()
    activar(form.locator('button[type=submit]'))
    pane = page.locator("#vista-vectores [data-panel=solucion]")
    expect(pane).to_be_visible()
    assert "3 \\\\ 2 \\\\ 6" in pane.locator("annotation").first.text_content()
    page.locator("#vista-vectores [data-tab=analisis]").click()
    expect(page.locator("#vista-vectores [data-panel=analisis]")).to_contain_text("Linealmente independientes")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"Desborde a {ancho}px"
    page.screenshot(path=str(destino/f"vectores-{ancho}.png"))
    activar(page.locator("#nexo-sidebar [data-accion-nexo=historial]"))
    page.locator("[data-historial]").first.click()
    expect(pane).to_be_visible()
    expect(page.locator("#nexo-modulos-nav button")).to_have_count(6)
    for ruta in ("matrices","transformaciones","sistemas","basica","numericos"):
        activar(page.locator(f"#nexo-sidebar [data-ruta={ruta}]"))
        destino_ruta = "raices" if ruta == "numericos" else ruta
        expect(page.locator(f'[data-vista~="{destino_ruta}"]')).to_be_visible()
    if ancho < 500:
        activar(page.locator("#num-calcular"))
        activar(page.locator("#num-tab-grafica"))
        page.wait_for_function("document.querySelector('#num-traza')?.data?.length")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.wait_for_function("""
            () => {
                const grafica = document.querySelector("#num-traza");
                return grafica?._fullLayout.width === grafica?.clientWidth;
            }
        """)
    activar(page.locator("#nexo-numericos-tabs [data-ruta=errores]"))
    expect(page.locator("#numericos-titulo")).to_contain_text("Errores")
    activar(page.locator("#nexo-numericos-tabs [data-ruta=iterativos]"))
    expect(page.locator("#sistema-metodo")).to_have_value("iterativos")
    page.keyboard.press("Control+k")
    buscador = page.get_by_role("searchbox")
    buscador.fill("De Morgan")
    activar(page.get_by_role("button", name="Leyes de De Morgan", exact=False))
    activar(page.get_by_role("button", name="Abrir módulo"))
    expect(page.locator("#vista-conjuntos")).to_be_visible()
    expect(page.locator("#nexo-sidebar [data-ruta=basica]")).to_have_attribute("aria-current","page")
    page.go_back()
    expect(page.locator("#nexo-sidebar [data-ruta=numericos]")).to_have_attribute("aria-current","page")
    if errores:
        raise AssertionError(errores)
    page.close()

def controles_compartidos(browser):
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    errores = []
    page.on("pageerror", lambda error: errores.append(str(error)))
    page.goto(url + "#sistemas")
    page.wait_for_function("pythonEstaListo()")
    estilo = """el => {
        const control = getComputedStyle(el);
        const menu = getComputedStyle(el, '::picker(select)');
        return [control.appearance, control.backgroundColor, control.borderRadius, control.fontWeight,
                menu.backgroundColor, getComputedStyle(el.selectedOptions[0]).backgroundColor];
    }"""
    page.set_viewport_size({"width": 1120, "height": 860})
    sistema = page.locator("#sistema-metodo")
    referencia = sistema.evaluate(estilo)
    cabe = "el => el.scrollWidth <= el.clientWidth"
    assert sistema.locator("selectedcontent").evaluate(cabe)
    assert referencia[0] == "base-select"
    assert referencia[1] != referencia[4] != referencia[5]

    rutas = [
        ("sistemas", "#sistema-metodo", "#btn-resolver-sistema", "resolver-sistema"),
        ("iterativos", "#iter-criterio", "#btn-resolver-sistema", "iterar"),
        ("raices", "#num-metodo", "#num-calcular", "raices"),
        ("posicional", "#num-base", "#num-calcular", "base-numerica"),
        ("conjuntos", "#conjuntos-form select", "#conjuntos-form [type=submit]", "conjuntos"),
        ("vectores", "#vista-vectores select:visible", "#vista-vectores [type=submit]", "vectores"),
        ("matrices", "#vista-matrices select:visible", "#vista-matrices [type=submit]", "matrices"),
        ("transformaciones", "#vista-transformaciones select:visible", "#vista-transformaciones [type=submit]", "transformaciones"),
    ]
    for ruta, selector, boton, icono in rutas:
        page.goto(url + "#" + ruta)
        if ruta == "transformaciones":
            page.get_by_text("Bases, preimagen y composición", exact=True).click()
        campo = page.locator(selector).first
        expect(campo).to_be_visible()
        assert campo.evaluate(estilo) == referencia, ruta
        accion = page.locator(boton)
        expect(accion).to_have_attribute("data-icon", icono)
        assert accion.evaluate("(el) => getComputedStyle(el, '::before').maskImage").endswith(f'/{icono}.svg")'), ruta
        assert not page.locator("select:not(.select-nexo)").count(), ruta

    page.goto(url + "#raices")
    metodo = page.locator("#num-metodo")
    metodo.focus()
    page.keyboard.press("Space")
    expect(page.locator("#num-metodo:open")).to_have_count(1)
    page.keyboard.press("ArrowDown")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    expect(metodo).to_have_value("newton")
    expect(metodo).to_be_focused()
    assert metodo.locator("selectedcontent").evaluate(cabe)
    expect(page.locator("#num-calcular")).to_have_attribute("data-icon", "tangente")
    metodo.click()
    expect(page.locator("#num-metodo:open")).to_have_count(1)
    page.screenshot(path=str(destino / "selector-newton.png"))
    page.keyboard.press("Escape")
    expect(page.locator("#num-metodo:open")).to_have_count(0)
    expect(metodo).to_have_value("newton")

    assert not errores, errores
    page.close()

    page = browser.new_page(viewport={"width": 390, "height": 820}, has_touch=True, is_mobile=True)
    page.goto(url + "#raices")
    page.wait_for_function("pythonEstaListo()")
    page.locator("#num-metodo").select_option("newton")
    page.locator('#nexo-menu-movil').tap()
    page.locator('#nexo-sidebar [data-accion-nexo="tema"]').tap()
    page.locator('#nexo-menu-movil').tap()
    expect(page.locator("html")).to_have_attribute("data-tema", "claro")
    expect(page.locator(".swal2-toast")).to_have_count(0)
    criterio = page.locator("#num-criterio")
    criterio.tap()
    expect(page.locator("#num-criterio:open")).to_have_count(1)
    assert criterio.evaluate(estilo)[4] == "rgb(255, 255, 255)"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=str(destino / "selector-claro-celular.png"))
    criterio.locator('option[value="fijo"]').tap()
    expect(criterio).to_have_value("fijo")
    page.close()



if __name__ == "__main__":
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None,args=["--no-sandbox","--enable-unsafe-swiftshader"])
        controles_compartidos(browser)
        for ancho in (1280,390,320):
            recorrer(browser,ancho)
        browser.close()
