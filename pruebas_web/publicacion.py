"""Verifica los recursos y el motor Pyodide de la versión estática de NexoLineal."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

URL = os.environ.get("NEXO_URL", "http://127.0.0.1:8124/").rstrip("/") + "/"
DESTINO = Path(os.environ.get("NEXO_EVIDENCIAS", "evidencias/refactorizacion"))


def portada(browser):
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.goto(URL)
    portada = page.frame_locator("#nexo-portada")
    enlaces = portada.locator(".modulos a")
    expect(enlaces).to_have_count(6)
    expect(portada.locator(".planos")).to_be_in_viewport()
    expect(page.locator("#figura-comando")).to_have_count(0)
    page.screenshot(path=str(DESTINO / "portada-1280.png"))

    portada.locator("#consulta").fill("Newton")
    portada.locator("#coincidencias a").first.click()
    expect(page.locator("#num-metodo")).to_be_visible()
    expect(page).to_have_url(URL + "#raices")
    assert len(page.context.pages) == 1
    page.go_back()
    expect(page.locator("#nexo-portada")).to_be_visible()
    enlaces.first.click()
    expect(page.locator("#vista-sistemas")).to_be_visible()
    page.locator("#nexo-home").click()
    expect(page.locator("#nexo-portada")).to_be_visible()
    page.close()

    page = browser.new_page(viewport={"width": 320, "height": 640}, has_touch=True, reduced_motion="reduce")
    page.goto(URL)
    portada = page.frame_locator("#nexo-portada")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    expect(portada.locator(".planos")).to_be_visible()
    expect(portada.locator(".modulos a").last).to_be_in_viewport(ratio=1)
    page.screenshot(path=str(DESTINO / "portada-320.png"))
    portada.locator(".modulos a").first.tap()
    expect(page.locator("#vista-sistemas")).to_be_visible()
    page.close()


def motor_web(browser):
    page = browser.new_page(reduced_motion="reduce")
    page.goto(URL + "#vectores")
    page.wait_for_function("typeof pythonEstaListo === 'function' && pythonEstaListo()", timeout=120000)
    vectores = page.locator("#vista-vectores")
    page.keyboard.press("Alt+Shift+I")
    expect(vectores.locator("[name=v1]")).to_be_focused()
    page.keyboard.press("2")
    expect(vectores.locator("[name=v1]")).to_have_value("2")
    vectores.locator("[name=v1]").fill("(1,2,3)")
    vectores.locator("[name=v2]").fill("(2,0,3)")
    page.keyboard.press("Control+Enter")
    vectores.locator("[data-tab=solucion]").click(timeout=90000)
    expect(vectores.locator("[data-panel=solucion] annotation").first).to_contain_text(r"3 \\ 2 \\ 6", timeout=90000)

    page.goto(URL + "#transformaciones")
    transformaciones = page.locator("#vista-transformaciones")
    transformaciones.locator("[name=definicion]").fill("T(x)=(x1+2x3,x2-x3)")
    transformaciones.locator("[name=conjunto]").fill("(1,2,3)")
    transformaciones.get_by_role("button", name="Resolver ejercicio").click()
    transformaciones.locator("[data-tab=solucion]").click(timeout=90000)
    representacion = transformaciones.locator("[data-panel=solucion]")
    expect(representacion).to_contain_text("Sustitución en la regla para v1")
    assert r"7 \\ -1" in " ".join(representacion.locator("annotation").all_text_contents())

    page.goto(URL + "#matrices")
    matrices = page.locator("#vista-matrices")
    page.keyboard.press("Alt+Shift+J")
    matrices.locator("[name=expresion_matricial]").fill(r"(AB)^T=A^TB^T")
    matrices.locator("[type=submit]").click()
    expect(matrices.locator("[data-panel=solucion]")).to_contain_text("La igualdad no se cumple", timeout=90000)

    page.goto(URL + "#conjuntos")
    form = page.locator("#conjuntos-form")
    form.locator("[name=modo]").select_option("cantidades")
    for k, v in {"U":"40", "A":"24", "B":"19", "AB":"8"}.items():
        form.locator(f"[name={k}]").fill(v)
    form.locator("button[type=submit]").click()
    expect(page.locator("#conjuntos-resultado")).to_contain_text("Ninguno 5", timeout=90000)

    page.goto(URL + "#basica")
    editor = page.locator("#basica-expresion")
    editor.fill(r"\int_{0}^{2} x\,dx")
    editor.press("Enter")
    expect(page.locator("#basica-resultado annotation").first).to_have_text(r"\int_{0}^{2}x\,dx=2", timeout=90000)
    page.locator("#basica-grafica").check()
    expect(page.locator("#basica-resultado .scatterlayer")).to_be_visible(timeout=90000)

    page.locator("#nexo-sidebar [data-ruta=numericos]").click()
    expect(page.locator("#nexo-numericos-tabs [data-ruta=raices]")).to_have_attribute("aria-current", "page")
    page.fill("#num-funcion", "x³ − 2x − 5")
    page.select_option("#num-metodo", "newton")
    page.click("#num-calcular")
    expect(page.locator("#num-panel-resumen")).to_contain_text("2.09455", timeout=90000)
    page.click("#num-tab-procedimiento")
    expect(page.locator("#num-panel-procedimiento tbody tr").first).to_be_visible()
    for n, consulta, ruta, campo, valor, boton, salida in (
        (1, "1", "sistemas", "#sistema-grid input", "1", "#btn-resolver-sistema", "#resultado-sistema"),
        (97, "#97", "sistemas", "#sistema-metodo", "lu", "#btn-resolver-sistema", "#resultado-sistema"),
        (108, "número 108", "errores", "#num-tolerancia", "0.05", "#num-calcular", "#num-resultados"),
        (130, "ejercicio 130", "iterativos", "#iter-tolerancia", "1", "#btn-resolver-sistema", "#iter-resultados"),
        (131, "131", "iterativos", "#iter-tolerancia", "1", "#btn-resolver-sistema", "#iter-resultados"),
    ):
        page.keyboard.press("Control+k")
        buscar = page.get_by_role("searchbox")
        buscar.fill(consulta)
        expect(page.locator(".nexo-resultados-locales")).to_have_text("")
        buscar.press("Enter")
        expect(page.locator("html")).to_have_attribute("data-pagina", ruta)
        expect(page.locator(campo).first).to_have_value(valor)
        expect(page.locator(salida).locator("h2:visible, h3:visible")).to_have_count(0)
        page.locator(boton).click()
        resultados = page.locator(salida)
        expect(resultados.get_by_role("button", name="Exportar a PDF")).to_be_visible(timeout=90000)
        if n in {130, 131}:
            expect(resultados.get_by_role("tab", selected=True)).to_have_text("Gauss-Seidel" if n == 130 else "Jacobi")
        elif n == 108:
            expect(resultados).to_contain_text("k = 5")
        elif n == 97:
            expect(resultados.get_by_role("tab", selected=True)).to_have_text("Factorización LU")
    assert not page.locator("#vista-examen").count()

    page.close()


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None,
                                   args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        portada(browser)
        motor_web(browser)
        browser.close()
    print("Portada, motor estático, Vectores, Transformaciones, Matrices, Conjuntos y Raíces verificados.")
