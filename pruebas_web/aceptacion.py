"""Comprueba los ejercicios de clase y abre los ocho informes descargados por Chromium."""
import math
import os
import time
from pathlib import Path
import pymupdf
from playwright.sync_api import expect, sync_playwright

URL = os.environ.get("NEXO_URL", "http://127.0.0.1:8123/").rstrip("/") + "/"
DESTINO = Path(os.environ.get("NEXO_EVIDENCIAS", "evidencias/refactorizacion"))
RUTAS = ("vectores", "matrices", "transformaciones", "sistemas", "conjuntos", "basica", "errores", "raices")


def abrir(page, ruta):
    page.goto(URL + "#" + ruta)
    page.wait_for_function("typeof pythonEstaListo === 'function' && pythonEstaListo()", timeout=120000)
    expect(page.locator(f'[data-vista~="{ruta}"]')).to_be_visible()


def informe(page, boton, ruta):
    with page.expect_download(timeout=150000) as evento:
        boton.click()
    destino = DESTINO / (ruta + ".pdf")
    evento.value.save_as(destino)
    with pymupdf.open(destino) as pdf:
        assert len(pdf) > 0 and pdf.metadata["title"], ruta
        for i, hoja in enumerate(pdf, 1):
            assert f"{i} / {len(pdf)}" in hoja.get_text()
            # El cuerpo de fórmulas y gráficas es una imagen, entre encabezado y pie.
            pix = hoja.get_pixmap(matrix=pymupdf.Matrix(.6, .6), colorspace=pymupdf.csGRAY,
                                  clip=pymupdf.Rect(30, 50, 565, 765))
            assert sum(v < 175 for v in pix.samples) > 80, (ruta, i, "Página sin contenido")
        print(ruta, len(pdf), "página(s)", flush=True)


def algebra(page, ruta):
    abrir(page, ruta)
    base = page.locator("#vista-" + ruta)
    base.locator("[data-ejemplo]").click()
    base.locator("button[type=submit]").click()
    panel = {"vectores": "componentes", "transformaciones": "linealidad"}.get(ruta, "solucion")
    expect(base.locator(f"[data-panel={panel}]")).to_be_visible(timeout=30000)
    informe(page, base.locator("[data-pdf]"), ruta)


def matrices_paso04(page):
    def abrir_matrices():
        abrir(page, "matrices")
        page.reload()
        abrir(page, "matrices")
        return page.locator("#vista-matrices")

    def llenar(base, letra, valores):
        matriz = base.locator(f"[data-editor-matriz={letra}]")
        matriz.locator(f"[name=filas-{letra}]").fill(str(len(valores)))
        matriz.locator(f"[name=columnas-{letra}]").fill(str(len(valores[0])))
        for i, fila in enumerate(valores):
            for j, v in enumerate(fila):
                matriz.locator(f'[data-celda-matriz="{i},{j}"]').fill(str(v))

    def resolver(base):
        base.locator("[type=submit]").click()
        expect(base.locator(".alg-resultados")).to_be_visible()
        expect(base.locator("form")).to_be_hidden()
        assert not base.locator(".katex-error").count()

    base = abrir_matrices()
    selector = base.locator("[name=grupo]")
    assert selector.locator("option").all_text_contents() == [
        "Operaciones matriciales", "Determinante e inversa", "Producto matriz-vector"]
    expect(base.locator("[data-metodo-matriz]")).to_have_count(0)
    base.locator("[data-ejemplo]").click()
    caja = base.locator("[name=expresion_matricial]")
    caja.fill(r"(AB)^{\top} = A^\top B^\top")
    resolver(base)
    solucion = base.locator("[data-panel=solucion]")
    expect(solucion).to_contain_text("La igualdad no se cumple")
    expect(solucion).to_contain_text("fila 1 y columna 1")
    base.locator("[data-otro]").click()
    page.get_by_role("button", name="Resolver otro", exact=True).click()
    expect(caja).to_be_visible()
    expect(caja).to_have_value("")
    base.locator("[data-ejemplo]").click()
    caja.fill(r"(AB)^{\top} = B^\top A^\top")
    resolver(base)
    expect(solucion).to_contain_text("Igualdad verificada")

    base = abrir_matrices()
    caja.fill("A(B+C)=AB+AC")
    expect(base.locator("[data-editor-matriz=C]")).to_be_visible()
    llenar(base, "C", [[1,0],[0,1]])
    resolver(base)
    expect(solucion).to_contain_text("Igualdad verificada")

    base = abrir_matrices()
    llenar(base,"A",[[1,2,3],[4,5,6]])
    llenar(base,"B",[[1,0],[0,1]])
    caja.fill("AB=A")
    resolver(base)
    expect(solucion).to_contain_text("Miembro izquierdo no definido")
    expect(solucion).to_contain_text("Producto BA")
    expect(solucion).to_contain_text("Transpuesta de B")

    casos = [
        (61,[[3,-2],[4,1]],None,"A(u+v)=Au+Av","(2,-1)","(1,3)",""),
        (62,[["1/2","1/3"],["-1/3","1/2"]],None,"A(u+v)=Au+Av","(1,0)","(0,1)",""),
        (63,[[2,-1],[1,3]],None,"A(u+v)=Au+Av","(1,2)","(3,-1)",""),
        (66,[[2,-1],[0,3],[-4,5]],[[-1,4],[2,-2],[1,0]],"(r(A+B))ᵀ=r(Aᵀ+Bᵀ)","","","-2"),
        (67,[[1,-2],[3,4],[-1,2]],[[2,1],[-3,0],[5,-4]],r"(r(A+B))^T=r(A^T+B^T)","","","3"),
        (76,[[2,1,0],[1,3,1],[0,1,2]],[[1,0,2],[0,1,1],[1,1,0]],r"\det(AB)=\det(A)\cdot\det(B)","","",""),
    ]
    for numero, A, B, regla, u, v, c in casos:
        base = abrir_matrices()
        llenar(base,"A",A)
        if B:
            llenar(base,"B",B)
        else:
            for celda in base.locator("[data-editor-matriz=B] [data-celda-matriz]").all():
                celda.fill("")
        caja.fill(regla)
        if u:
            base.locator("[name=vector_u]").fill(u)
            base.locator("[name=vector_v]").fill(v)
        if c:
            base.locator("[name=c1]").fill(c)
        resolver(base)
        expect(solucion).to_contain_text("Igualdad verificada")
        print(f"Matrices · numeral {numero} comprobado", flush=True)

    base = abrir_matrices()
    selector.select_option("determinante_inversa")
    llenar(base,"A",[[3,4,1],[1,1,2],[2,2,1]])
    llenar(base,"B",[[1,2,0,0],[2,4,0,0],[0,0,1,0],[0,0,0,1]])
    base.locator("[name=incluirB]").uncheck()
    expect(base.locator("[data-editor-matriz=B]")).to_have_count(0)
    base.locator("[name=incluirB]").check()
    expect(base.locator('[data-editor-matriz=B] [data-celda-matriz="0,1"]')).to_have_value("2")
    expect(base.locator('[data-editor-matriz=A] [data-celda-matriz="0,1"]')).to_have_value("4")
    base.locator("[name=metodo_determinante]").select_option("sarrus")
    base.locator("[name=metodo_inversa]").select_option("adjunta")
    resolver(base)
    assert base.locator("[role=tab]").all_text_contents() == [
        "Determinante A", "Determinante B", "Propiedades de determinantes", "Inversa de A", "Inversa de B"]
    expect(base.locator("[data-panel=determinante-a]")).to_contain_text("Producto descendente 1")
    expect(base.locator("[data-panel=determinante-a]")).to_contain_text("Producto ascendente 3")
    base.locator("[data-tab=determinante-b]").click()
    expect(base.locator("[data-panel=determinante-b]")).to_contain_text("Expansión por")
    base.locator("[data-tab=inversa-b]").click()
    expect(base.locator("[data-panel=inversa-b]")).to_contain_text("Matriz singular")
    base.locator("[data-tab=inversa-a]").click()
    inversa = base.locator("[data-panel=inversa-a]")
    expect(inversa).to_contain_text("Adjunta por transposición")
    verificacion = inversa.locator("article",has=page.get_by_role("heading",name="Verificación de la inversa"))
    verificacion.locator("summary").click()
    expect(verificacion.locator("[data-desarrollo-pdf] > article")).to_have_count(3)
    verificacion.locator("summary").click()
    expect(verificacion.locator("[data-desarrollo-pdf] > article").first).to_be_hidden()
    informe(page, base.locator("[data-pdf]"), "matrices-determinante-inversa")

    base = abrir_matrices()
    selector.select_option("determinante_inversa")
    base.locator("[name=incluirB]").uncheck()
    base.locator("[name=metodo_inversa]").select_option("gauss")
    resolver(base)
    assert base.locator("[role=tab]").all_text_contents() == ["Determinante A","Inversa de A"]
    base.locator("[data-tab=inversa-a]").click()
    expect(inversa).to_contain_text("Matriz aumentada")

    base = abrir_matrices()
    selector.select_option("matriz_vector")
    base.locator("[data-ejemplo]").click()
    expect(base.locator("[data-editor-matriz]")).to_have_count(1)
    expect(base.locator("[name=vector_u]")).to_have_count(0)
    resolver(base)
    expect(solucion).to_contain_text("Homogeneidad con los datos")
    expect(solucion).to_contain_text("Aditividad con u simbólica")
    base = abrir_matrices()
    selector.select_option("matriz_vector")
    caja.fill(r"A(\vec{u}+v)=Au+Av")
    base.locator("[name=vector_u]").fill("(2,-1)")
    resolver(base)
    expect(solucion).to_contain_text("Igualdad verificada")


def vectores_paso03(page):
    def abrir_vectores(grupo):
        abrir(page, "vectores")
        base = page.locator("#vista-vectores")
        if base.locator("form").is_hidden():
            page.reload()
            abrir(page, "vectores")
        base.locator("[name=grupo]").select_option(grupo)
        return base

    base = abrir_vectores("analisis_vectores")
    assert base.locator("[name=grupo] option").all_text_contents() == [
        "Propiedades algebraicas", "Independencia lineal", "Análisis de vectores", "Espacios vectoriales"]
    expect(base.locator("[name=dimension_comun]")).to_be_enabled()
    base.locator("[name=dimension_comun]").fill("4")
    base.locator("[name=v1]").fill("(0,0,0,0)")
    base.locator("[name=v2]").fill("(2,0,3,5)")
    base.locator("[type=submit]").click()
    expect(base.locator("form")).to_be_hidden()
    expect(base.locator("[data-panel=componentes]")).to_contain_text("unitario indefinidos")
    base.locator("[data-tab=solucion]").click()
    expect(base.locator("[data-panel=solucion]")).to_contain_text("Ángulo indefinido")
    assert r"2 \\ 0 \\ 3 \\ 5" in " ".join(base.locator("[data-panel=solucion] annotation").all_text_contents())
    base.locator("[data-tab=grafica]").click()
    expect(base.locator("[data-panel=grafica]")).to_contain_text("Proyección sobre los ejes x₁, x₂ y x₃")

    base = abrir_vectores("propiedades_algebraicas")
    expect(base.locator("[name=dimension_comun]")).to_have_count(0)
    base.locator("[data-ejemplo]").click()
    base.locator("[type=submit]").click()
    expect(base.locator("[role=tab]")).to_have_text("Resumen")
    expect(base.locator("[data-panel=resumen]")).to_contain_text("Vector unitario")
    expect(base.locator("[data-panel=resumen]")).to_contain_text("Vector cero")
    expect(base.locator("[data-panel=resumen]")).to_contain_text("Identidad escalar")

    base = abrir_vectores("independencia")
    base.locator("[data-ejemplo]").click()
    base.locator("[type=submit]").click()
    expect(base.locator("[data-panel=resumen]")).to_contain_text("Linealmente dependientes")
    relacion = base.locator("[data-panel=resumen] article", has_text="Linealmente dependientes")
    assert r"-1 \\ 1" in " ".join(relacion.locator("annotation").all_text_contents())

    base = abrir_vectores("espacio")
    expect(base.locator("[name=v1]")).to_have_count(0)
    base.locator("[name=variables]").fill("x y z")
    base.locator("[name=definicion]").fill("x=2y")
    base.locator("[type=submit]").click()
    resumen = base.locator("[data-panel=resumen]")
    expect(resumen).to_contain_text("Independencia de la base")
    for titulo in ("Espacio ambiente", "Elemento cero", "Cierre bajo suma", "Cierre bajo escalares"):
        expect(resumen).to_contain_text(titulo)
    formulas = " ".join(resumen.locator("annotation").all_text_contents())
    assert r"y\begin{bmatrix}2 \\ 1 \\ 0\end{bmatrix}" in formulas
    assert r"z\begin{bmatrix}0 \\ 0 \\ 1\end{bmatrix}" in formulas
    assert r"\dim(W)=2" in formulas

    base = abrir_vectores("espacio")
    base.locator("[name=variables]").fill("x y z")
    base.locator("[name=definicion]").fill("x=y^2\nz=0")
    base.locator("[type=submit]").click()
    expect(base.locator("[data-panel=resumen]")).to_contain_text("Contraejemplo de subespacio")


def transformaciones_paso03(page):
    abrir(page, "transformaciones")
    base = page.locator("#vista-transformaciones")
    base.locator("[data-limpiar]").click()
    regla = base.locator("[name=definicion]")
    vector = base.locator("[name=conjunto]")
    resolver = base.get_by_role("button", name="Resolver ejercicio")
    resultado = base.locator(".alg-resultados")
    linealidad = base.locator("[data-panel=linealidad]")
    base.locator("[name=dominio]").fill("2")
    regla.fill("T(x,y)=(1,y)")
    vector.fill("(2,3)")
    resolver.click()
    expect(linealidad).to_contain_text("La regla no es lineal")
    expect(base.locator("[data-tab=analisis]")).to_have_count(0)
    expect(base.locator("form")).to_be_visible()
    base.locator("[data-tab=solucion]").click()
    expect(base.locator("[data-panel=solucion]")).to_contain_text("Sustitución en la regla")
    assert r"1 \\ 3" in " ".join(base.locator("[data-panel=solucion] annotation").all_text_contents())

    regla.fill("T(x,y)=(x,0)")
    expect(resultado.locator("[data-estado-resultado]")).to_be_visible()
    expect(resultado.locator("[data-pdf]")).to_be_disabled()
    resolver.click()
    expect(linealidad).to_contain_text("Homogeneidad")
    expect(resultado.locator("[data-estado-resultado]")).to_be_hidden()
    base.locator("[data-tab=analisis]").click()
    expect(base.locator("[data-panel=analisis]")).to_contain_text("Sistema homogéneo del núcleo")
    base.locator("[data-tab=grafica]").click()
    expect(base.locator("[data-panel=grafica]")).to_contain_text("Proyección ortogonal", ignore_case=True)

    base.locator("[name=dominio]").fill("3")
    regla.fill("T(x)=(x1+2x3,x2-x3)")
    vector.fill("")
    resolver.click()
    expect(base.locator("[data-tab=solucion]")).to_be_enabled()
    expect(resultado.locator("[data-estado-resultado]")).to_be_hidden()
    base.locator("[data-tab=solucion]").click()
    representacion = base.locator("[data-panel=solucion]")
    expect(representacion).to_contain_text("Imágenes de los vectores canónicos")
    expect(representacion.get_by_text("Imagen de v1")).to_have_count(0)

    vector.fill("(1,2,3)")
    resolver.click()
    expect(resultado.locator("[data-estado-resultado]")).to_be_hidden()
    base.locator("[data-tab=solucion]").click()
    expect(representacion).to_contain_text("Sustitución en la regla para v1")
    expect(representacion).to_contain_text("Producto por filas para v1")
    assert r"7 \\ -1" in " ".join(representacion.locator("annotation").all_text_contents())
    assert not base.locator(".katex-error").count()

    base.locator("[name=dominio]").fill("2")
    regla.fill("B={(1,1),(1,0)}\nT(b2)=(1,0)\nT(b1)=(1,1)")
    vector.fill("")
    resolver.click()
    expect(resultado.locator("[data-estado-resultado]")).to_be_hidden()
    base.locator("[data-tab=solucion]").click()
    expect(representacion).to_contain_text("Imágenes recuperadas")
    assert r"1 & 0 \\ 0 & 1" in " ".join(representacion.locator("annotation").all_text_contents())


def sistemas(page):
    abrir(page, "sistemas")
    page.select_option("#sistema-metodo", "lu")
    page.click("#btn-ejemplo-sistema")
    page.click("#btn-resolver-sistema")
    panel = page.locator('[data-system-result-panel="metodo"]')
    expect(panel).to_contain_text("Pivotes y multiplicadores")
    expresiones = " ".join(panel.locator("annotation").all_text_contents())
    for v in (r"-7 \\ -2 \\ 6", r"3 \\ 4 \\ -6"):
        assert v in expresiones, expresiones
    informe(page, page.locator("#sistema-exportar"), "sistemas")

    page.click("#sistema-cambiar-b")
    nuevos = page.locator("#sistema-grid .matrix-b")
    for campo, valor in zip(nuevos.all(), (3,-3,6), strict=True):
        campo.fill(str(valor))
    page.click("#btn-resolver-sistema")
    expect(panel).to_be_visible()
    assert r"1 \\ 0 \\ 0" in " ".join(panel.locator("annotation").all_text_contents())
    page.reload()
    page.select_option("#sistema-metodo", "iterativos")
    page.fill("#sel-orden", "5")
    datos = [[5,-1,0,1,-1,-10], [1,-5,1,0,-1,1], [1,-1,5,-1,0,-2],
             [1,0,-1,5,-1,1], [1,-1,1,0,-5,-11]]
    for fila, valores in zip(page.locator("#iter-matriz tbody tr").all(), datos, strict=True):
        for campo, v in zip(fila.locator("input").all(), valores, strict=True):
            campo.fill(str(v))
    page.fill("#iter-maximo", "3")
    page.click("#btn-resolver-sistema")
    page.click("#iter-tab-seidel")
    filas = page.locator("#iter-tabpanel-seidel tbody tr")
    esperado = [[0]*5, [-2,-.6,-.12,.576,1.896], [-1.856,-.9744,-.10848,.928704,2.001984],
                [-1.980224,-1.018138,-.021842,.992073,2.003214]]
    expect(filas).to_have_count(4)
    for fila, vector in zip(filas.all(), esperado):
        valores = fila.locator("td annotation").all_text_contents()[:5]
        assert len(valores) == 5
        for a, b in zip(valores, vector):
            assert math.isclose(float(a), b, abs_tol=.00001), (a,b)
    page.screenshot(path=str(DESTINO / "sesion-21.png"))
    expect(page.locator("#sistema-configuracion")).to_be_hidden()
    with page.expect_download(timeout=90000) as descarga:
        page.locator(".iter-toolbar #iter-pdf").click()
    archivo = DESTINO / "sistemas-iterativos.pdf"
    descarga.value.save_as(archivo)
    with pymupdf.open(archivo) as pdf:
        assert len(pdf) and "Gauss-Seidel" in "".join(p.get_text() for p in pdf)
    page.click("#iter-otro")
    page.get_by_role("button", name="Cancelar", exact=True).click()
    expect(filas).to_have_count(4)
    page.click("#iter-otro")
    page.get_by_role("button", name="Resolver otro", exact=True).click()
    expect(page.locator("#sistema-configuracion")).to_be_visible()
    expect(page.locator("#iter-resultados")).to_be_hidden()
    expect(page.locator("#sel-orden")).to_have_value("3")


def regresion_gauss_jordan(page):
    """Protege el recorrido de Gauss-Jordan que precede al banco."""
    for nombre,ecuaciones,clase in [
        ("unica","x+y=3\nx-y=1","solución única"),
        ("infinitas","x+y=3\n2x+2y=6","infinitas soluciones"),
        ("inconsistente","x+y=3\n2x+2y=7","sin solución"),
    ]:
        page.goto(URL+"#sistemas")
        page.reload()
        abrir(page,"sistemas")
        page.select_option("#sistema-metodo","gauss-jordan")
        page.click("#sistema-modo")
        page.fill("#sistema-texto",ecuaciones)
        page.click("#btn-resolver-sistema")
        page.locator("#sis-tab-solucion").click()
        expect(page.locator("#sis-panel-solucion")).to_contain_text(clase,ignore_case=True)
        page.locator("#sis-tab-gauss-jordan").click()
        assert page.locator("#sis-panel-gauss-jordan annotation").count()
        page.locator("#sis-tab-grafica").click()
        page.wait_for_function("document.querySelector('#sis-panel-grafica .js-plotly-plot')?.data?.length")
        informe(page,page.locator("#sistema-exportar"),"gauss-jordan-"+nombre)


def sistemas_paso02(page):
    def reiniciar():
        if page.url == URL + "#sistemas":
            page.reload()
        abrir(page, "sistemas")

    def entrada(metodo, ecuaciones):
        reiniciar()
        page.select_option("#sistema-metodo", metodo)
        page.click("#sistema-modo")
        page.fill("#sistema-texto", ecuaciones)

    def resolver():
        page.click("#btn-resolver-sistema")
        expect(page.locator("#sistema-configuracion")).to_be_hidden()
        expect(page.locator(".swal2-popup")).to_be_hidden()

    def latex(panel):
        assert not panel.locator(".katex-error").count()
        return " ".join(panel.locator("annotation").all_text_contents())

    panel = page.locator("#sis-panel-metodo")
    original = "x+2y-z=4\n2x-y+z=5\n3x+y+2z=11"
    entrada("reduccion", original)
    for campo in ("#sel-ecuaciones", "#sel-variables", "#sel-orden"):
        expect(page.locator(campo)).to_have_value("3")
        expect(page.locator(campo)).to_be_disabled()
    page.click("#sistema-modo")
    expect(page.locator("#sistema-grid .matrix-b").nth(2)).to_have_value("11")
    page.click("#sistema-modo")
    expect(page.locator("#sistema-texto")).to_have_value(original)
    resolver()
    reduccion = latex(panel)
    assert r"1E_{1}\;+\;1E_{2}" in reduccion
    assert r"2E_{1}\;+\;1E_{3}" in reduccion
    assert r"3x+y=9" in reduccion and r"5x+5y=19" in reduccion
    informe(page, page.locator("#sistema-exportar"), "reduccion")

    entrada("igualacion", "x+y=3\n2x+2y=6")
    resolver()
    expect(panel).to_contain_text("Ecuación redundante")
    page.click("#sis-tab-solucion")
    expect(page.locator("#sis-panel-solucion")).to_contain_text("Infinitas soluciones")
    entrada("sustitucion", "x+y=3\n2x+2y=7")
    resolver()
    expect(panel).to_contain_text("Contradicción")
    entrada("inversa", "x+y=3\n2x+2y=7")
    resolver()
    expect(panel).to_contain_text("Matriz singular")
    expect(panel).to_contain_text("inconsistente")

    entrada("lu", "x+y+z=6\n2x+2y+5z=19\n3x+5y=13")
    resolver()
    expect(panel).to_contain_text("Se requieren intercambios")
    assert r"F_{2}\leftrightarrow F_{3}" in latex(panel)
    assert r"[I\mid x]" in latex(panel)
    entrada("lu", "x+y=3\n2x+y=4\nx-y=-1")
    resolver()
    assert r"\operatorname{rref}([U\mid y])" in latex(panel)
    reiniciar()
    page.select_option("#sistema-metodo", "lu")
    page.locator("#sistema-avanzadas summary").click()
    page.check("#sistema-solo-lu")
    page.click("#btn-ejemplo-sistema")
    expect(page.locator("#sistema-grid .matrix-b").first).to_be_hidden()
    resolver()
    expect(panel).to_contain_text("Identidad de la factorización")
    expect(panel.get_by_text("Sustituciones triangulares")).to_have_count(0)

    reiniciar()
    page.select_option("#sistema-metodo", "lu")
    page.check("#sistema-usar-factores")
    page.click("#btn-ejemplo-sistema")
    coeficiente = page.locator('#sistema-grid [data-fila="0"][data-columna="0"]')
    coeficiente.fill("4")
    page.click("#btn-resolver-sistema")
    expect(page.locator(".swal2-html-container")).to_contain_text("(LU) en fila 1, columna 1 vale 3")
    page.locator(".swal2-confirm").click()
    expect(coeficiente).to_have_value("4")
    coeficiente.fill("3")
    resolver()
    assert r"x=\begin{pmatrix}3 \\ 4 \\ -6" in latex(panel)

    entrada("cramer", "2x1+x2+x3+x4=7\nx1+3x2+x3+2x4=6\nx1+2x2+4x3+x4=13\n2x1+x2+x3+5x4=20")
    resolver()
    expect(panel).to_contain_text("Expansión por")
    expect(panel).to_contain_text("Regla de Sarrus")
    assert r"\frac{D_{4}}{D}" in latex(panel)

    entrada("iterativos", "5y=10\n4x+y=6")
    page.click("#btn-resolver-sistema")
    expect(page.locator(".swal2-title")).to_have_text("División entre cero")
    page.get_by_role("button", name="Entendido").click()
    expect(page.locator("#sistema-texto")).to_have_value("5y=10\n4x+y=6")
    page.check("#iter-reordenar")
    resolver()
    expect(page.locator("#iter-tabpanel-resumen")).to_contain_text("Orden efectivo de las ecuaciones: 2, 1")

    entrada("iterativos", "x=0\ny=1")
    resolver()
    page.click("#iter-tab-jacobi")
    expect(page.locator("#iter-tabpanel-jacobi tbody tr").last).to_contain_text("Indefinido")
    expect(page.locator("#iter-tabpanel-jacobi .iter-fila-cumple")).to_have_count(0)

    ejemplos = [
        ("10x+2y-z=27\n-3x-6y+2z=-61.5\nx+y+5z=-21.5", 5, (5, 6)),
        ("15c₁-3c₂-c₃=3800\n-3c₁+18c₂-6c₃=1200\n-4c₁-c₂+12c₃=2350", 5, (4, 4)),
        ("4x-y+z=7\n4x-8y+z=-21\n-2x+y+5z=15", 1, (4, 6)),
    ]
    for ecuaciones, tolerancia, finales in ejemplos:
        entrada("iterativos", ecuaciones)
        page.fill("#iter-tolerancia", str(tolerancia))
        resolver()
        for id, final in zip(("seidel", "jacobi"), finales, strict=True):
            page.click("#iter-tab-" + id)
            iteraciones = page.locator("#iter-tabpanel-" + id + " tbody tr")
            expect(iteraciones).to_have_count(final + 1)
            expect(iteraciones.last).to_have_class("iter-fila-cumple")
            expect(iteraciones.locator("small", has_text="Cumple")).to_have_count(1)
            errores = iteraciones.last.locator("td annotation").all_text_contents()[3:6]
            assert len(errores) == 3 and all(float(error) < tolerancia for error in errores)

    with page.expect_download(timeout=90000) as descarga:
        page.click("#iter-pdf")
    archivo = DESTINO / "iterativos-porcentuales.pdf"
    descarga.value.save_as(archivo)
    with pymupdf.open(archivo) as pdf:
        contenido = "".join(pagina.get_text() for pagina in pdf)
        assert "Gauss-Jordan" in contenido and contenido.count("Cumple") >= 3

    viewport = page.viewport_size
    page.set_viewport_size({"width": 320, "height": 640})
    reiniciar()
    page.fill("#sel-ecuaciones", "12")
    page.fill("#sel-variables", "12")
    expect(page.locator("#sistema-grid tbody tr")).to_have_count(12)
    for selector in ("#sistema-grid", "#iter-matriz"):
        if selector == "#iter-matriz":
            page.select_option("#sistema-metodo", "iterativos")
            page.fill("#sel-orden", "12")
        assert page.locator(selector).evaluate(
            "e => e.clientWidth > 150 && e.scrollWidth > e.clientWidth && e.scrollHeight > e.clientHeight")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size(viewport)


def conjuntos(page):
    abrir(page, "conjuntos")
    form = page.locator("#conjuntos-form")
    form.locator("[name=modo]").select_option("cantidades")
    form.locator("[name=tres]").check()
    for k,v in dict(U=40,A=24,B=19,C=10,AB=8,AC=6,BC=5,ABC=3).items():
        form.locator(f"[name={k}]").fill(str(v))
    boton = form.locator("button[type=submit]")
    boton.click()
    salida = page.locator("#conjuntos-resultado")
    expect(salida).to_contain_text("Unión 37")
    valores = salida.locator("svg text").all_text_contents()
    assert valores == ["A","B","C","3","13","9","2","5","3","2","3"], valores
    informe(page, salida.locator("[data-descargar-panel]"), "conjuntos")
    form.locator("[name=ABC]").fill("")
    boton.click()
    expect(salida).to_contain_text("Indeterminado")
    form.locator("[name=AB]").fill("25")
    boton.click()
    expect(form.locator("[role=alert]")).to_contain_text("AB")
    expect(form.locator("[name=AB]")).to_be_focused()


def basica(page):
    abrir(page, "basica")
    caja = page.locator("#basica-expresion")
    resultado = page.locator("#basica-resultado")
    page.locator("#basica-grafica").check()
    for expresion, esperado in [
        ("1/3+1/6", r"\frac{1}{2}"), ("d/dx(x²) @ 3", "f'(3)=6"),
        ("∫ 2x dx", "+C"), (r"\int_{0}^{2}x\,dx", r"\int_{0}^{2}x\,dx=2"),
        ("lim(x->0+, 1/x)", r"0^{+}"), ("binario(1011)", "11 (base 10)"),
        ("basevec([2,3],[[1,0],[0,1]],[[1,1],[1,-1]])", r"-\frac{1}{2}"),
        ("log(8,2)", "Cambio de base del logaritmo"),
        ("sqrt(-1)", "dominio"), ("1/0", "cero"),
    ]:
        caja.fill(expresion)
        caja.press("Enter")
        page.wait_for_function("""() => !document.querySelector('#basica-calcular').disabled""")
        texto = resultado.text_content()
        assert esperado in texto, (expresion, esperado, texto)
        if expresion.startswith("d/dx"):
            traza = resultado.locator(".calc-plot")
            expect(traza.locator(".scatterlayer")).to_be_visible(timeout=30000)
            assert traza.evaluate("el => el.data.some(s => s.name === 'Tangente')")
            informe(page, resultado.locator("[data-descargar-panel]"), "basica")
        if expresion.startswith("lim"):
            traza = resultado.locator(".calc-plot")
            expect(traza.locator(".scatterlayer")).to_be_visible(timeout=30000)
            assert traza.evaluate("el => el.data.length") == 2
    page.locator("#basica-grafica").uncheck()
    page.locator("#basica-modo").select_option("parcial")
    caja.fill("x^2*y")
    page.locator("#punto_parcial").fill("2,3")
    caja.press("Enter")
    expect(resultado.locator("annotation").first).to_contain_text("f_{x}=12")
    expect(resultado.locator(".calc-grafica")).to_have_count(0)
    page.locator("#basica-modo").select_option("")
    identidades_trigonometricas(page)


def identidades_trigonometricas(page):
    seccion = page.locator("#calc-identidades")
    seccion.locator("summary").click()
    hexagono = seccion.locator(".calc-hexagono")
    fichas = seccion.locator(".calc-identidad-ficha")
    formulas = fichas.locator(".sis-formula annotation")

    def elegir(nombre):
        familia = seccion.get_by_role("button", name=nombre, exact=True)
        familia.click()
        expect(familia).to_have_attribute("aria-pressed", "true")
        expect(fichas).to_have_count(0)
        expect(hexagono.locator('[aria-pressed="true"]')).to_have_count(0)
        expect(hexagono.locator("[data-recorrido]")).to_have_count(0)

    def tocar(x, y):
        hexagono.scroll_into_view_if_needed()
        caja = hexagono.bounding_box()
        page.mouse.click(caja["x"] + caja["width"] * x, caja["y"] + caja["height"] * y)

    def funcion(n):
        return rf"\{n} \theta"

    elegir("Cocientes")
    cocientes = {
        "tan": (("sin", "cos"), ("sec", "csc")),
        "sin": (("cos", "cot"), ("tan", "sec")),
        "cos": (("cot", "csc"), ("sin", "tan")),
        "cot": (("csc", "sec"), ("cos", "sin")),
        "csc": (("sec", "tan"), ("cot", "cos")),
        "sec": (("tan", "sin"), ("csc", "cot")),
    }
    for vertice, cociente in cocientes.items():
        hexagono.get_by_role("button", name=f"{vertice} θ").click()
        expect(formulas).to_have_text([
            funcion(vertice) + rf"=\frac{{{funcion(a)}}}{{{funcion(b)}}}" for a, b in cociente
        ])
        expect(hexagono.locator('[aria-pressed="true"]')).to_have_count(1)
        expect(hexagono.locator("[data-recorrido]")).to_have_count(4)

    hexagono.get_by_role("button", name="tan θ").press("Enter")
    expect(fichas.nth(0).locator("p annotation")).to_have_text(r"\cos\theta\ne 0")
    expect(fichas.nth(1).locator("p annotation")).to_have_text(r"\sin\theta\ne 0,\;\cos\theta\ne 0")

    elegir("Recíprocas")
    tocar(.39, .31)
    expect(formulas).to_have_text([
        r"\sin \theta=\frac{1}{\csc \theta}", r"\csc \theta=\frac{1}{\sin \theta}",
    ])
    expect(hexagono.get_by_role("button", name="Diagonal sin y csc")).to_have_attribute("aria-pressed", "true")
    expect(hexagono.locator("[data-recorrido]")).to_have_count(2)
    hexagono.get_by_role("button", name="sec θ").click()
    expect(formulas).to_have_text([
        r"\cos \theta=\frac{1}{\sec \theta}", r"\sec \theta=\frac{1}{\cos \theta}",
    ])

    elegir("Cofunciones")
    tocar(.50, .19)
    complemento = r"(90^\circ-\theta)"
    expect(formulas).to_have_text([
        rf"\sin \theta=\cos {complemento}", rf"\cos \theta=\sin {complemento}",
    ])
    expect(hexagono.locator("[data-recorrido]")).to_have_count(1)
    tocar(.29, .50)
    expect(formulas).to_have_text([
        rf"\tan \theta=\cot {complemento}", rf"\cot \theta=\tan {complemento}",
    ])
    expect(fichas.nth(0).locator("p annotation")).to_have_text(r"\cos\theta\ne 0")
    expect(fichas.nth(1).locator("p annotation")).to_have_text(r"\sin\theta\ne 0")

    elegir("Pitagóricas")
    for (x, y), esperadas in [
        ((.50, .30), [r"\sin^2\theta+\cos^2\theta=1", r"\sin^2\theta=1-\cos^2\theta", r"\cos^2\theta=1-\sin^2\theta"]),
        ((.32, .61), [r"1+\tan^2\theta=\sec^2\theta", r"\tan^2\theta=\sec^2\theta-1", r"\sec^2\theta-\tan^2\theta=1"]),
        ((.68, .61), [r"1+\cot^2\theta=\csc^2\theta", r"\cot^2\theta=\csc^2\theta-1", r"\csc^2\theta-\cot^2\theta=1"]),
    ]:
        tocar(x, y)
        expect(formulas).to_have_text(esperadas)
        expect(hexagono.locator('.calc-triangulo[aria-pressed="true"]')).to_have_count(1)

    elegir("Productos")
    for vertice, (a, b) in {
        "sin": ("tan", "cos"), "cos": ("sin", "cot"), "cot": ("cos", "csc"),
        "csc": ("cot", "sec"), "sec": ("csc", "tan"), "tan": ("sec", "sin"),
    }.items():
        hexagono.get_by_role("button", name=f"{vertice} θ").click()
        expect(formulas).to_have_text([funcion(vertice) + "=" + funcion(a) + r"\," + funcion(b)])
    tocar(.39, .31)
    expect(formulas).to_have_text([r"\sin \theta\,\csc \theta=1"])
    expect(hexagono.locator("[data-recorrido]")).to_have_count(2)
    expect(seccion.locator(".katex-error")).to_have_count(0)


def errores(page):
    abrir(page, "errores")
    page.click("[data-error-tab=propagacion]")
    for k,v in dict(funcion="x^2", x="2", dx="0.1").items():
        page.fill("#num-"+k, v)
    page.click("#num-calcular")
    resultado = page.locator("#num-resultados")
    metricas = resultado.locator(".num-metricas strong")
    expect(metricas).to_have_count(4)
    assert metricas.all_text_contents()[:3] == ["0.4", "0.41", "0.01"]
    expect(resultado).to_contain_text("Diferencia porcentual")
    porcentaje = float(metricas.last.inner_text().split()[0])
    assert math.isclose(porcentaje, 100 * 0.01 / 0.41)
    informe(page, resultado.locator("[data-descargar-panel]"), "errores")
    page.click("[data-error-tab=comparacion]")
    page.click("#num-calcular")
    page.click("#num-tab-comparacion")
    expect(page.locator("#num-panel-comparacion")).to_contain_text("segunda medición")
    page.click("[data-error-tab=maclaurin]")
    page.click("#num-calcular")
    expect(page.locator("#num-panel-resumen")).to_contain_text("k = 5")
    page.click("#num-tab-procedimiento")
    expect(resultado.locator("tbody tr")).to_have_count(6)


def raices(page):
    abrir(page, "raices")
    for metodo in ("biseccion","falsa","newton","secante"):
        page.select_option("#num-metodo", metodo)
        page.fill("#num-tolerancia", "0.000001")
        page.click("#num-calcular")
        page.click("#num-tab-grafica")
        page.wait_for_function("document.querySelector('#num-traza')?.data?.length", timeout=60000)
        filas = page.locator("#num-resultados tbody tr").all()
        columna = 4 if metodo == "newton" else 3
        for k, fila in enumerate(filas, 1):
            page.locator("#num-iteracion").fill(str(k))
            latex = fila.locator("td").nth(columna).locator("annotation").text_content()
            x = float(latex.replace(r"\times10^{", "e").replace("}", ""))
            trazas = page.locator("#num-traza").evaluate("(g) => Object.fromEntries(g.data.map(t=>[t.name,[t.x,t.y]]))")
            punto = trazas["Aproximación"]
            assert math.isclose(punto[0][0], x, abs_tol=5.01e-7)
            real = punto[0][0]
            assert abs(punto[1][0] - (real**3 - 2*real - 5)) < 1e-9
            if metodo in ("biseccion","falsa"):
                assert real in trazas["Intervalo conservado"][0]
            if metodo != "biseccion":
                xx, yy = trazas["Tangente" if metodo == "newton" else "Secante"]
                assert xx[-1] == real and yy[-1] == 0
        assert abs(x - 2.09455148) < 5.01e-7
        assert page.locator("#num-form").is_visible()
        informe(page, page.locator("#num-resultados [data-descargar-panel]"), "raices-"+metodo)

    page.select_option("#num-metodo", "biseccion")
    page.fill("#num-funcion", "1/x")
    page.fill("#num-a", "-1")
    page.fill("#num-b", "1")
    page.click("#num-calcular")
    expect(page.locator("#num-error")).to_contain_text("discontinuidad")
    page.fill("#num-funcion", "x^2-1")
    page.fill("#num-a", "1")
    page.fill("#num-b", "2")
    page.click("#num-calcular")
    expect(page.locator("#num-panel-resumen")).to_contain_text("Raíz verificada en un extremo")
    page.click("#num-tab-grafica")
    expect(page.locator("#num-traza .scatterlayer")).to_be_visible()

    page.select_option("#num-metodo", "newton")
    page.fill("#num-funcion", "x^2+1")
    page.fill("#num-a", "0")
    page.click("#num-calcular")
    expect(page.locator("#num-panel-resumen")).to_contain_text("Derivada nula")
    page.select_option("#num-metodo", "secante")
    page.fill("#num-a", "-1")
    page.fill("#num-b", "1")
    page.click("#num-calcular")
    expect(page.locator("#num-panel-resumen")).to_contain_text("Denominador cero")
    page.select_option("#num-metodo", "biseccion")
    page.select_option("#num-criterio", "fijo")
    page.fill("#num-funcion", "x^3-4*x-1")
    page.fill("#num-a", "2")
    page.fill("#num-b", "3")
    page.fill("#num-tolerancia", "0.01")
    page.fill("#num-max_iter", "5")
    page.click("#num-calcular")
    expect(page.locator("#num-panel-resumen")).to_contain_text("Se completó la cantidad fija")
    expect(page.locator("#num-panel-procedimiento tbody tr")).to_have_count(5)

    # Restaurar el ejercicio antes de las comprobaciones de aspecto e historial.
    page.select_option("#num-criterio", "porcentual")
    page.fill("#num-max_iter", "100")
    page.fill("#num-funcion", "x^3-2*x-5")
    page.click("#num-calcular")
    expect(page.locator("#num-panel-resumen")).to_contain_text("Bisección")


def historial(page):
    for ruta, datos, titulo in [
        ("vectores", dict(grupo="geometria", opcion="plano", p="1 0 0", q="0 1 0", punto_r="0 0 1"), "Ecuación cartesiana"),
        ("vectores", dict(grupo="propiedades", opcion="ax", A="1 0\n0 2", u="1 2", v="3 4", c="2"), "A(u + v) = Au + Av"),
        ("matrices", dict(grupo="determinante", opcion="inversa", metodo="gauss", A="1 2\n2 4"), "singular"),
        ("transformaciones", dict(grupo="definir", opcion="evaluar", modo="formula", dimension="3",
                                  formula="x1+2x3\nx2-x3", v="1 2 3"), "Imagen de v1")]:
        abrir(page, ruta)
        page.evaluate("""e => localStorage.setItem("nexolineal.ejercicios.v1",JSON.stringify([e]))""",
                      dict(vista=ruta, datos=datos, titulo=titulo, fecha=0))
        page.click("#nexo-sidebar [data-accion-nexo=historial]")
        page.click("[data-historial]")
        base = page.locator("#vista-" + ruta)
        if ruta == "transformaciones":
            base.locator("[data-tab=solucion]").click()
        expect(base.locator("[data-panel=solucion]")).to_contain_text(titulo, ignore_case=True)
        expect(base.locator("[data-tab=analisis]")).to_be_visible()


def matriz_grande(page):
    abrir(page, "matrices")
    n = 16
    # Tridiagonal invertible de determinante n+1.
    datos = dict(pagina="matrices", grupo="reduccion", opcion="todo",
                 A="\n".join(" ".join(str(2 if i == j else -1 if abs(i-j) == 1 else 0)
                                       for j in range(n)) for i in range(n)))
    page.evaluate("""e => localStorage.setItem("nexolineal.ejercicios.v1",JSON.stringify([e]))""",
                  dict(vista="matrices", datos=datos, titulo="Tridiagonal", fecha=0))
    page.click("#nexo-sidebar [data-accion-nexo=historial]")
    inicio = time.monotonic()
    page.click("[data-historial]")
    base = page.locator("#vista-matrices")
    base.locator("[data-tab=analisis]").click(timeout=90000)
    formulas = base.locator("[data-panel=analisis] annotation").all_text_contents()
    assert any(r"\det(A)=17" in f for f in formulas), [f[:35] for f in formulas]
    assert any(r"\operatorname{rango}(A)=16" in f for f in formulas)
    print(f"Matriz 16 × 16, cálculo y presentación: {time.monotonic()-inicio:.2f} s", flush=True)


def temas(page):
    abrir(page, "vectores")
    for tema in ("oscuro","claro"):
        if page.locator("html").get_attribute("data-tema") != tema:
            page.click("#nexo-sidebar [data-accion-nexo=tema]")
        for ruta in RUTAS:
            if ruta in ("errores", "raices"):
                page.click("#nexo-sidebar [data-ruta=numericos]")
                page.click(f"#nexo-numericos-tabs [data-ruta={ruta}]")
            elif ruta == "conjuntos":
                page.goto(URL + "#conjuntos")
            else:
                page.click(f"#nexo-sidebar [data-ruta={ruta}]")
            expect(page.locator(f'[data-vista~="{ruta}"]')).to_be_visible()
            expect(page.locator("html")).to_have_attribute("data-tema", tema)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (tema,ruta)
    page.screenshot(path=str(DESTINO / "raices-claro.png"))


if __name__ == "__main__":
    DESTINO.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None,
                                    args=["--no-sandbox","--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width":1280, "height":860}, reduced_motion="reduce")
        page.set_default_timeout(20000)
        for ruta in RUTAS[:3]:
            algebra(page, ruta)
        matrices_paso04(page)
        vectores_paso03(page)
        transformaciones_paso03(page)
        sistemas(page)
        regresion_gauss_jordan(page)
        sistemas_paso02(page)
        conjuntos(page)
        basica(page)
        errores(page)
        raices(page)
        historial(page)
        matriz_grande(page)
        temas(page)
        browser.close()
