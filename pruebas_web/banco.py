"""Aceptación de las precargas y los cálculos en sus módulos habituales."""
import argparse
from fractions import Fraction
import os
from pathlib import Path

import pymupdf
from playwright.sync_api import expect, sync_playwright

from modulos.banco_examen import catalogo, formar_sistema
from modulos.operaciones_web import ejecutar_operacion
from espacios_lineales import mat, num, vec
from pruebas_banco import _matriz, _vector, contrastar, esperado


URL = os.environ.get("NEXO_URL", "http://127.0.0.1:8123/").rstrip("/") + "/"
DESTINO = Path(os.environ.get("NEXO_EVIDENCIAS", "evidencias/refactorizacion"))
MUESTRA_PDF = {7, 10, 14, 16, 56, 97, 108, 109, 130, 131}
RUTAS = {
    "sistema": "sistemas", "lu": "sistemas", "balance": "sistemas", "flujos": "sistemas", "economia": "sistemas",
    "iterativos": "iterativos", "raices": "raices", "posicional": "posicional",
    "propagacion": "errores", "comparacion": "errores", "maclaurin": "errores",
    "sumas": "vectores", "parametro": "vectores", "independencia": "vectores", "polinomios": "vectores",
    "distributiva": "matrices", "formas": "matrices", "pivotes": "matrices", "producto_vector": "matrices",
    "expresiones": "matrices", "determinante": "matrices", "det_producto": "matrices",
}
RESULTADOS = {
    "sistemas": "#resultado-sistema", "iterativos": "#iter-resultados",
    "raices": "#num-resultados", "errores": "#num-resultados", "posicional": "#num-resultados",
    "vectores": "#vista-vectores .alg-resultados", "matrices": "#vista-matrices .alg-resultados",
}


def buscar(page, n, consulta=None):
    e = catalogo()[n]
    ruta = RUTAS[e["operacion"]]
    page.keyboard.press("Control+k")
    campo = page.get_by_role("searchbox")
    campo.fill(consulta if consulta is not None else str(n))
    expect(page.locator(".nexo-resultados-locales")).to_have_text("")
    campo.press("Enter")
    expect(page.locator("html")).to_have_attribute("data-pagina", ruta)
    expect(campo).to_have_count(0)
    assert page.url.endswith("#" + ruta)
    assert not page.locator("#vista-examen").count()
    return ruta


def valores(page, selector):
    return page.locator(selector).evaluate_all("inputs => inputs.map(el => el.value)")


def comprobar_entrada(page, e, ruta):
    op = e["operacion"]
    campos = {f["id"]: f["valor"] for f in e["campos"]}
    if op in {"sistema", "iterativos"}:
        matriz = [f.split() for f in campos["M"].splitlines()]
        if op == "sistema":
            assert valores(page, "#sistema-grid input") == [x for f in matriz for x in f]
            metodo = "cramer" if e["seleccion"] == "cramer" else "gauss-jordan"
            expect(page.locator("#sistema-metodo")).to_have_value(metodo)
        else:
            assert valores(page, "#iter-matriz input") == [x for f in matriz for x in f]
            assert valores(page, "#iter-inicial input") == campos["x0"].split()
            expect(page.locator("#iter-criterio")).to_have_value("porcentual")
            expect(page.locator("#iter-tolerancia")).to_have_value(campos["tolerancia"])
            expect(page.locator("#iter-maximo")).to_have_value(campos["maximo"])
            vista = "jacobi" if e["seleccion"] == "Jacobi" else "gauss-seidel"
            expect(page.locator("#sistema-metodo")).to_have_value(vista)
    elif op == "lu":
        expect(page.locator("#sistema-metodo")).to_have_value("lu")
        expect(page.locator("#sistema-usar-factores")).to_be_checked()
        for k in ("L", "U"):
            assert valores(page, f'#sistema-factores input[data-factor="{k}"]') == campos[k].split()
        assert valores(page, "#sistema-grid input") == [
            x for fila, b in zip(campos["A"].splitlines(), campos["b"].split()) for x in [*fila.split(), b]
        ]
    elif op in {"balance", "flujos", "economia"}:
        expect(page.locator("#sistema-metodo")).to_have_value("gauss-jordan")
        sistema = formar_sistema({"numero": e["numero"]})
        assert e["sistema"] == sistema
        assert valores(page, "#sistema-grid input") == [
            x for fila, b in zip(sistema["textos_A"], sistema["textos_b"]) for x in [*fila, b]
        ]
        if op == "flujos":
            expect(page.locator("#sistema-minimos")).to_be_checked()
    elif ruta in {"raices", "errores"}:
        for nombre, valor in campos.items():
            expect(page.locator(f"#num-{nombre}")).to_have_value(valor)
        if ruta == "raices":
            expect(page.locator("#num-metodo")).to_have_value(e["seleccion"])
            expect(page.locator("#num-criterio")).to_have_value(e["criterio"])
    elif ruta == "posicional":
        for i, (valor, base) in enumerate(zip(campos.values(), e["bases"])):
            sufijo = "2" if i else ""
            expect(page.locator("#num-numero" + sufijo)).to_have_value(valor)
            expect(page.locator("#num-base" + sufijo)).to_have_value(str(base))
    else:
        panel = page.locator(f"#vista-{ruta}")
        incisos = panel.locator("[data-inciso]")
        if op == "formas":
            assert incisos.locator("[name=A]").evaluate_all("xs => xs.map(x => x.value)") == list(campos.values())
            return
        if op == "sumas":
            expect(incisos).to_have_count(2)
            for i, k in enumerate("ab"):
                for nombre in "uv":
                    expect(incisos.nth(i).locator(f"[name={nombre}]")).to_have_value(campos[nombre + k])
                expect(incisos.nth(i).locator("[name=coeficientes]")).to_have_value("1 1\n1 -2")
            return
        if e.get("pares"):
            assert incisos.locator("[name=vectores]").evaluate_all("xs => xs.map(x => x.value)") == [
                "\n".join(campos[k] for k in par) for par in e["pares"]
            ]
            return
        if op == "parametro":
            expect(panel.locator("[name=vectores]")).to_have_value(campos["V"])
            expect(panel.locator("[name=objetivo_h]")).to_have_value(campos["y"])
            return
        if op == "polinomios":
            expect(panel.locator("[name=polinomios]")).to_have_value(campos["P"])
            return
        if op == "expresiones" and len(e["expresiones"]) > 1:
            expect(panel.locator("[name=expresion_matricial]")).to_have_value("\n".join(e["expresiones"]))
        for nombre, valor in campos.items():
            adaptado = panel.locator(f"[name={nombre}]")
            if adaptado.count():
                expect(adaptado).to_have_value(valor)
            elif nombre in {"A", "B", "C"}:
                assert valores(page, f'#vista-{ruta} [data-editor-matriz="{nombre}"] [data-celda-matriz]') == valor.split()
            elif nombre in {"u", "v"}:
                expect(panel.locator(f"[name=vector_{nombre}]")).to_have_value(valor)
            elif nombre == "V":
                for i, fila in enumerate(valor.splitlines(), 1):
                    expect(panel.locator(f"[name=v{i}]")).to_have_value(fila)
            elif nombre == "c":
                expect(panel.locator("[name=c1]")).to_have_value(valor)
            else:
                raise AssertionError((e["numero"], nombre, "Control para la entrada"))


def resolver(page, ruta, n):
    selector = "#btn-resolver-sistema" if ruta in {"sistemas", "iterativos"} else (
        "#num-calcular" if ruta in {"raices", "errores", "posicional"} else f"#vista-{ruta} [type=submit]"
    )
    page.locator(selector).click()
    resultado = page.locator(RESULTADOS[ruta])
    expect(resultado.get_by_role("button", name="Exportar a PDF")).to_be_visible(timeout=12000)
    assert not resultado.locator(".katex-error").count(), (n, "Fórmula")
    assert not page.locator(".swal2-icon-error:visible").count(), (n, page.locator(".swal2-html-container").all_text_contents())
    if ruta == "iterativos":
        expect(resultado.get_by_role("tab", selected=True)).to_have_text(catalogo()[n]["seleccion"])
    return resultado


def informe(page, resultado, numero):
    boton = resultado.get_by_role("button", name="Exportar a PDF")
    with page.expect_download(timeout=180000) as descarga:
        boton.click()
    assert descarga.value.suggested_filename.endswith(".pdf")
    ruta = DESTINO / "banco" / f"{numero:03}-{descarga.value.suggested_filename}"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    descarga.value.save_as(ruta)
    with pymupdf.open(ruta) as pdf:
        assert len(pdf) > 0 and pdf.metadata["title"]
        assert "NexoLineal" in pdf[0].get_text()
        for pagina in pdf:
            pix = pagina.get_pixmap(matrix=pymupdf.Matrix(.28, .28), colorspace=pymupdf.csGRAY,
                                     clip=pymupdf.Rect(31, 50, 565, 765))
            assert sum(valor < 170 for valor in pix.samples) > 13, (numero, pagina.number + 1, "Página sin contenido")
    expect(boton).to_be_enabled()
    expect(page.locator(".swal2-popup")).to_be_hidden()
    return ruta.name


def latex_matriz(filas):
    return mat([[Fraction(v) for v in fila] for fila in filas])


def comprobar_algebra(e, datos):
    op = e["operacion"]
    solucion = {f["titulo"]: f for f in datos["solucion"]}
    procedimiento = datos["procedimiento"]
    referencia = esperado(e)
    campos = {f["id"]: f["valor"] for f in e["campos"]}
    matriz_columna = lambda valores: latex_matriz([[v] for v in valores])
    if op == "formas":
        assert [f["titulo"].split(" · ")[-1] for f in datos["solucion"]] == referencia
    elif op == "pivotes":
        assert solucion["Forma escalonada reducida"]["formulas"] == [latex_matriz(referencia["rref"])]
        assert solucion["Columnas pivote"]["formulas"] == [r",\quad ".join(str(j + 1) for j in referencia["pivotes"])]
        marca = r"\htmlClass{sis-pivote}{"
        for titulo, matriz in (("Posiciones pivote en la matriz original", _matriz(campos["A"]).tolist()),
                               ("Posiciones pivote en la forma reducida", referencia["rref"])):
            posiciones = set(enumerate(referencia["pivotes"]))
            valores = [[num(Fraction(str(v))) for v in fila] for fila in matriz]
            for i, j in posiciones:
                valores[i][j] = marca + valores[i][j] + "}"
            assert solucion[titulo]["formulas"] == [mat(valores, simbolica=True)]
    elif op == "sumas":
        assert len(datos["solucion"]) == len(referencia)
        assert all(f["formulas"][0].endswith("=" + vec(list(map(Fraction, v))))
                   for f, v in zip(datos["solucion"], referencia))
    elif op == "parametro":
        assert datos["solucion"][0]["formulas"] == ["h=" + num(Fraction(referencia))]
    elif op == "polinomios" or e.get("pares"):
        estados = referencia if isinstance(referencia, list) else [referencia]
        for f, independiente in zip(datos["solucion"], estados, strict=True):
            assert f["nota"] == ("Linealmente independientes." if independiente else "Linealmente dependientes.")
    elif op == "independencia":
        titulo = "Linealmente independientes" if referencia else "Linealmente dependientes"
        assert any(f["titulo"] == titulo for f in datos["resumen"])
    elif op == "producto_vector":
        assert solucion["Producto matriz-vector"]["formulas"] == ["Av=" + matriz_columna(referencia)]
        assert any(f["titulo"] == "Combinación de columnas" for f in procedimiento)
    elif op == "distributiva":
        A, u, v = _matriz(campos["A"]), _vector(campos["u"]), _vector(campos["v"])
        for titulo, vector in (("Suma de los vectores", u+v), ("Producto matriz-vector con u", A*u),
                               ("Producto matriz-vector", A*v), ("Miembro izquierdo", referencia[0]),
                               ("Miembro derecho", referencia[1])):
            assert solucion[titulo]["formulas"][0].endswith("=" + matriz_columna(map(str, vector)))
        assert "Igualdad verificada" in solucion
    elif op == "expresiones":
        if e["numero"] in (66, 67):
            for lado, matriz in zip(("izquierdo", "derecho"), referencia):
                assert solucion["Miembro " + lado]["formulas"][0].endswith("=" + latex_matriz(matriz))
            assert "Igualdad verificada" in solucion
        else:
            matrices = referencia if e["numero"] == 68 else [referencia]
            calculadas = [f["formulas"][0] for f in datos["solucion"] if f["titulo"].endswith("Matriz resultante")]
            assert calculadas == ["R=" + latex_matriz(matriz) for matriz in matrices]
    elif op == "determinante":
        det = r"\det(A)=" + num(Fraction(referencia["det"]))
        if "inversa" not in referencia:
            assert solucion["Determinante"]["formulas"] == [det]
            if e["numero"] == 75:
                nota = "independientes" if Fraction(referencia["det"]) else "dependientes"
                assert solucion["Independencia de las columnas"]["nota"] == f"Las columnas son linealmente {nota}."
        else:
            pestanas = {id: fichas for id, _, fichas in datos["pestanas_matrices"]}
            assert det in next(f["formulas"] for f in pestanas["determinante-a"] if f["titulo"] == "Determinante de A")
            inversa = {f["titulo"]: f for f in pestanas["inversa-a"]}
            if referencia["inversa"] is None:
                assert inversa["Matriz singular"]["formulas"] == [det]
            else:
                assert inversa["Inversa de A"]["formulas"] == ["A^{-1}=" + latex_matriz(referencia["inversa"])]
    elif op == "det_producto":
        formulas = {f["formulas"][0] for f in procedimiento if f["titulo"] == "Determinante"}
        for simbolo, valor in zip(("A", "B", r"A\cdot B"), referencia):
            assert rf"\det\left({simbolo}\right)={num(Fraction(valor))}" in formulas
        assert "Igualdad verificada" in solucion
    else:
        raise AssertionError((e["numero"], op))


def comprobar_evidencia_visible(e, resultado):
    n, op = e["numero"], e["operacion"]
    if op == "pivotes":
        expect(resultado.locator(".sis-pivote")).to_have_count(2 * len(esperado(e)["pivotes"]))
    elif 17 <= n <= 26:
        referencia = esperado(e)
        pivotes = len(referencia["rref"][0]) - 1 - len(referencia["libres"])
        expect(resultado.locator("#sis-panel-solucion .sis-pivote")).to_have_count(
            pivotes + (referencia["tipo"] == "inconsistente"))
    elif n in (10, 11, 49):
        expect(resultado.locator("#sis-panel-solucion")).to_contain_text("Una recta" if n == 49 else "Un punto")
        if n == 11:
            tab = resultado.get_by_role("tab", selected=True).get_attribute("id")
            resultado.get_by_role("tab", name="Gráfica").click()
            expect(resultado.locator("#sistema-grafica.js-plotly-plot")).to_be_visible()
            resultado.locator(f"#{tab}").click()
    elif op == "balance":
        expect(resultado.locator("#sis-panel-solucion")).to_contain_text("Generador entero positivo mínimo")
    elif op == "flujos":
        expect(resultado.locator("#sis-panel-solucion")).to_contain_text("Mínimos de las variables con x ≥ 0")
    elif op == "raices":
        procedimiento = resultado.locator("#num-panel-procedimiento")
        expect(procedimiento).to_contain_text("Verificación de la derivada inicial" if e["seleccion"] == "newton"
                                             else "continuidad en el intervalo original")
        assert procedimiento.locator("tbody tr").count() == esperado(e)["k"]


def comprobar_sistema(e, datos, referencia):
    op = e["operacion"]
    if op == "balance":
        contrastar(list(map(int, datos["generador_entero"])), referencia)
        assert datos["generador_positivo"]
    elif op == "lu":
        detalle = datos["detalleMetodo"]
        contrastar({"y": detalle["y"], "x": detalle["solucion"]}, referencia)
        assert detalle["producto_LU"] == datos["A"] and detalle["solucion_verificada"]
    else:
        salida = dict(tipo=datos["tipo"], rref=datos["matriz_rref"],
                      x=datos.get("solucion_particular"), libres=datos["variables_libres"])
        if "det" in referencia:
            detalle = datos["detalleMetodo"]
            assert detalle["solucion"] == salida["x"]
            salida.update(det=detalle["determinante"], determinantes_cramer=detalle["determinantes_cramer"])
        if op == "flujos":
            salida["minimos"] = datos["minimos_no_negativos"]["valores"]
        contrastar(salida, referencia, str(e["numero"]))
    if datos["tipo"] != "inconsistente":
        assert all(c["cumple"] for c in datos["comprobaciones"])
        assert all(set(fila) <= {"0"} for fila in datos.get("comprobaciones_parametricas", []))


def comprobar_resultado(e, respuestas):
    op = e["operacion"]
    respuestas = [r for r in respuestas if r.request.post_data_json.get("accion") != "leer_ecuaciones"]
    primera = respuestas[0]
    accion = primera.request.post_data_json.get("accion")
    # Los endpoints de progreso emiten NDJSON. Se contrasta la misma entrada
    # enviada por el formulario con la operación normal del motor.
    datos = (primera.json()["resultado"] if primera.url.endswith("/api/calcular")
             else ejecutar_operacion(primera.request.post_data_json))
    if accion == "algebra":
        comprobar_algebra(e, datos)
        return
    referencia = esperado(e)
    if accion == "sistemas":
        comprobar_sistema(e, datos, referencia)
        return
    if op == "iterativos":
        salida = {}
        for nombre, r in datos["resultados"].items():
            fila = r["tabla"][-1]
            salida[nombre] = dict(k=fila["k"], x=fila["x"], porcentajes=fila["porcentajes"],
                                  residuo=fila["residuo"], cumple=fila["cumple_porcentaje"],
                                  primera=r["tabla"][1]["x"])
    elif op == "raices":
        salida = dict(x=datos["raiz"], k=datos["iteraciones"], estado=datos["estado"],
                      porcentaje=datos["porcentaje"], residuo=datos["residuo"])
    elif op == "posicional":
        salida = [r.json()["resultado"]["decimal"] for r in respuestas]
    elif op == "maclaurin":
        ultima = datos["filas"][-1]
        salida = dict(k=datos["primera"], suma=float(ultima["suma"]), error=float(ultima["aproximado"]))
    elif op == "comparacion":
        salida = [[float(m["signo"]), float(m["porcentual"])] for m in datos["mediciones"]]
    elif op == "propagacion":
        salida = [float(datos[k]) for k in ("aproximado", "real", "diferencia")]
        contrastar(float(datos["porcentual"]), 100 * referencia[2] / abs(referencia[1]))
    else:
        raise AssertionError((e["numero"], op))
    contrastar(salida, referencia, str(e["numero"]))


FORMULARIOS = {
    "sistemas": "#sistema-configuracion", "iterativos": "#sistema-configuracion",
    "raices": "#num-form", "errores": "#num-form", "posicional": "#num-form",
    "vectores": "#vista-vectores form", "matrices": "#vista-matrices form",
}


def captura_formulario(page, ruta):
    return page.locator(FORMULARIOS[ruta]).evaluate("""form => ({
        error: form.querySelector('[data-error-tab][aria-pressed=true]')?.dataset.errorTab,
        incisos: form.querySelectorAll('[data-inciso]').length,
        controles: [...form.querySelectorAll('input, select, textarea')]
            .filter(e => !e.disabled && e.offsetWidth)
            .map(e => ({id: e.id, nombre: e.name, tipo: e.type,
                        valor: e.type === 'checkbox' ? e.checked : e.value}))
    })""")


def transcribir(page, ruta, datos):
    """Usa los controles normales y sus eventos de edición, desde una página nueva."""
    page.locator(FORMULARIOS[ruta]).evaluate("""(form, datos) => {
        const formulario = () => form.id ? document.getElementById(form.id) : form;
        const visibles = () => [...formulario().querySelectorAll('input, select, textarea')]
            .filter(e => !e.disabled && e.offsetWidth);
        function cambiar(e, valor) {
            if (e.type === 'checkbox') {
                if (e.checked !== valor) e.click();
            } else if (e.value !== valor) {
                e.value = valor;
                e.dispatchEvent(new Event('input', {bubbles: true}));
                if (e.tagName === 'SELECT') e.dispatchEvent(new Event('change', {bubbles: true}));
            }
        }
        const buscar = d => [...formulario().querySelectorAll('input, select, textarea')]
            .find(e => d.id ? e.id === d.id : d.nombre && e.name === d.nombre);
        if (datos.error) formulario().querySelector(`[data-error-tab="${datos.error}"]`).click();
        const segundo = datos.controles.find(c => c.id === 'num-segundo');
        if (segundo) cambiar(buscar(segundo), segundo.valor);
        const prioridad = d => ['grupo', 'herramienta_vectores', 'herramienta_matrices'].includes(d.nombre) ? 0
            : d.nombre === 'opcion' ? 1 : 2;
        const selectores = datos.controles.filter(c => c.tipo === 'select-one' && c.valor)
            .sort((a, b) => prioridad(a) - prioridad(b));
        for (const d of selectores) {
            const e = buscar(d);
            if (!e) throw new Error('Control ausente: ' + (d.id || d.nombre));
            const detalle = e.closest('details:not([open])');
            if (detalle) detalle.querySelector('summary').click();
            cambiar(e, d.valor);
        }
        for (const d of datos.controles.filter(c => c.tipo === 'checkbox')) cambiar(buscar(d), d.valor);
        const expresion = datos.controles.find(c => c.nombre === 'expresion_matricial');
        if (expresion) cambiar(buscar(expresion), expresion.valor);
        for (const d of datos.controles.filter(c => c.tipo === 'number')) cambiar(buscar(d), d.valor);
        while (formulario().querySelectorAll('[data-inciso]').length < datos.incisos) {
            formulario().querySelector('[data-anadir-inciso]').click();
        }
        const controles = visibles();
        if (controles.length !== datos.controles.length) {
            throw new Error('Controles diferentes: ' + JSON.stringify(controles.map(e => e.id || e.name)));
        }
        datos.controles.forEach((d, i) => {
            const e = visibles()[i];
            if (e.id !== d.id || e.name !== d.nombre || e.type !== d.tipo) {
                throw new Error('Control diferente: ' + (d.id || d.nombre) + ' / ' + (e.id || e.name));
            }
            cambiar(e, d.valor);
        });
    }""", datos)


def firma(resultado):
    return resultado.evaluate("""el => [...el.querySelectorAll('[role=tab], h2, h3, annotation, .num-metricas strong, tbody tr')]
        .filter(n => !n.closest('.js-plotly-plot')).map(n => [n.textContent, n.getAttribute('aria-selected')])""")


def recorrido(browser, inicio, fin, pdfs, manual=False):
    page = browser.new_page(viewport={"width": 1280, "height": 860}, accept_downloads=True)
    otra = browser.new_page(viewport={"width": 1280, "height": 860}) if manual else None
    errores, peticiones, respuestas = [], [], []
    page.on("pageerror", lambda error: errores.append(str(error)))
    page.on("request", lambda req: peticiones.append(req) if "/api/" in req.url and req.method == "POST" else None)
    page.on("response", lambda res: respuestas.append(res) if res.request in peticiones else None)
    page.goto(URL + "#basica")
    page.wait_for_function("pythonEstaListo()", timeout=120000)
    for n in range(inicio, fin + 1):
        e = catalogo()[n]
        peticiones.clear()
        respuestas.clear()
        ruta = buscar(page, n)
        comprobar_entrada(page, e, ruta)
        assert not peticiones, (n, "Precarga sin cálculo")
        datos = captura_formulario(page, ruta) if manual else None
        resultado = resolver(page, ruta, n)
        assert peticiones and all(r.ok for r in respuestas), (n, "Solicitud de cálculo")
        assert all(r.post_data_json["accion"] in {"sistemas", "iterativos", "algebra", "numericos"}
                   for r in peticiones), (n, "Motor habitual")
        comprobar_resultado(e, respuestas)
        assert not errores, (n, errores)
        if otra:
            otra.goto(URL + f"?manual={n}#{ruta}", wait_until="domcontentloaded")
            otra.wait_for_function("pythonEstaListo()", timeout=120000)
            transcribir(otra, ruta, datos)
            assert captura_formulario(otra, ruta) == datos, (n, "Paridad en la entrada")
            normal = resolver(otra, ruta, n)
            assert firma(normal) == firma(resultado), (n, "Paridad en la salida")
        comprobar_evidencia_visible(e, resultado)
        pdf = informe(page, resultado, n) if pdfs == "todos" or pdfs == "muestra" and n in MUESTRA_PDF else ""
        print(f"Ejercicio {n} · {ruta} · verificado" + (" por ambos recorridos" if manual else "") +
              (f" · {pdf}" if pdf else ""), flush=True)
    if otra:
        otra.close()
    page.close()


def casos_de_uso(browser):
    page = browser.new_page(viewport={"width": 390, "height": 860}, has_touch=True)
    page.goto(URL + "#ejercicio-1")
    page.wait_for_function("pythonEstaListo()", timeout=120000)
    expect(page.locator("#nexo-modulo-etiqueta")).to_have_text("SISTEMAS LINEALES")
    comprobar_entrada(page, catalogo()[1], "sistemas")
    expect(page.locator("#resultado-sistema")).to_be_hidden()
    assert page.url.endswith("#sistemas")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    resultado = resolver(page, "sistemas", 1)
    resultado.get_by_role("tab", name="Solución", exact=True).click()
    solucion = resultado.locator("#sis-panel-solucion")
    expect(solucion).to_contain_text("Solución única")
    formulas = " ".join(solucion.locator("annotation").all_text_contents())
    x = r",\;".join(esperado(catalogo()[1])["x"])
    assert x in formulas

    buscar(page, 108, "108")
    page.locator("#num-tolerancia").fill("3")
    resultado = resolver(page, "errores", 108)
    expect(resultado).to_contain_text("k = 3")
    page.locator("#nexo-menu-movil").click()
    page.locator('#nexo-sidebar [data-accion-nexo="historial"]').click()
    page.locator("[data-historial]").first.click()
    expect(page.locator("#num-tolerancia")).to_have_value("3")
    expect(resultado).to_contain_text("k = 3")

    valores_matriz = []
    for n, consulta in [(130, "#130"), (131, "131")]:
        buscar(page, n, consulta)
        valores_matriz.append(valores(page, "#iter-matriz input"))
        resolver(page, "iterativos", n)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert valores_matriz[0] == valores_matriz[1]

    page.keyboard.press("Control+k")
    page.get_by_role("searchbox").fill("132")
    page.get_by_role("searchbox").press("Enter")
    expect(page.locator(".nexo-resultados-locales")).to_have_text("Sin coincidencias.")
    page.keyboard.press("Escape")
    page.evaluate("""registrarEjercicio("sistemas", {numeroGuia: 58, campos: {precio: "125"}}, "Modelo guardado")""")
    page.locator("#nexo-menu-movil").click()
    page.locator('#nexo-sidebar [data-accion-nexo="historial"]').click()
    page.locator("[data-historial]").first.click()
    expect(page.locator("#sistema-grid input").last).to_have_value("125")
    expect(page.locator("#resultado-sistema")).to_be_hidden()
    page.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inicio", type=int, default=1)
    parser.add_argument("--fin", type=int, default=131)
    parser.add_argument("--pdf", choices=("todos", "muestra", "ninguno"), default="muestra")
    parser.add_argument("--casos", action="store_true")
    parser.add_argument("--manual", action="store_true", help="Repite cada cálculo desde los controles habituales")
    args = parser.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None,
                                   args=["--no-sandbox", "--enable-unsafe-swiftshader"])
        recorrido(browser, args.inicio, args.fin, args.pdf, args.manual)
        if args.casos:
            casos_de_uso(browser)
        browser.close()


if __name__ == "__main__":
    main()
