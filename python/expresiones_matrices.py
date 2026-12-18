"""Evalúa expresiones matriciales estructuradas con aritmética exacta."""

import re
from fractions import Fraction

from espacios_lineales import ficha, mat, num, numero, resultado, suma_productos
from modulos.modulo_matrices import escalar, identidad, producto, resta, suma, transpuesta
from taller_matrices import analizar_matriz, describir_entradas, desarrollar_determinante, desarrollar_inversa, tipo_matriz

MATRICES = "ABCDEFGHJKLM"
LIMITE_MATRIZ = 16
OPERACIONES = {
    "suma": (2, 1), "resta": (2, 1), "producto": (2, 2), "division": (2, 5),
    "negacion": (1, 3), "potencia": (1, 4), "transpuesta": (1, 4), "inv": (1, 4), "det": (1, 5),
}
NUMERO = r"(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?"
FRACCION_LATEX = re.compile(r"([+-]?)\s*\\[dt]?frac\s*\{\s*([+-]?\d+)\s*\}\s*\{\s*([+-]?\d+)\s*\}")


class OperandoInvalido(ValueError):
    """Un dato faltante o mal escrito debe corregirse en el formulario."""


def leer_vector_columna(texto, nombre, longitud=None):
    from expresiones_vectores import evaluar_expresion, leer_componentes

    if not isinstance(texto, str) or not texto.strip() or len(texto) > 1600:
        raise OperandoInvalido(f"Ingresa el vector {nombre}.")
    try:
        celdas = leer_componentes(texto)
        if not 1 <= len(celdas) <= LIMITE_MATRIZ:
            raise ValueError(f"Admite de 1 a {LIMITE_MATRIZ} componentes.")
        if longitud is not None and len(celdas) != longitud:
            raise ValueError(f"Requiere {longitud} componentes para las columnas de A y se ingresaron {len(celdas)}.")
        valores = [evaluar_expresion(c, {})[0] for c in celdas]
        if any(not isinstance(v, Fraction) for v in valores):
            raise ValueError("Usa componentes racionales.")
        return [[v] for v in valores]
    except ValueError as error:
        raise OperandoInvalido(f"Vector {nombre}. {error}") from None


def leer_numero(valor):
    texto = str(valor).strip().replace("−", "-")
    validar = NUMERO + r"|\d+\s*/\s*[+-]?\d+"
    if len(texto) > 80:
        raise ValueError("Cada entrada admite hasta 80 caracteres en LaTeX.")
    m = FRACCION_LATEX.fullmatch(texto)
    signo = -1 if m and m[1] == "-" else 1
    if m:
        texto = f"{m[2]}/{m[3]}"
    if not re.fullmatch(r"[+-]?(?:" + validar + ")", texto):
        raise ValueError("Escribe un entero, decimal o fracción.")
    if "/" in texto:
        a, b = texto.split("/")
        b = numero(b.strip())
        if not b:
            raise ValueError("El denominador debe ser distinto de cero.")
        return signo * numero(a.strip()) / b
    return numero(texto)


def forma(A):
    return len(A), len(A[0])


def medida(valor):
    return " × ".join(map(str, forma(valor))) if isinstance(valor, list) else "escalar"


def valor_latex(valor):
    return mat(valor) if isinstance(valor, list) else num(valor)


def agrupar(latex):
    return r"\left(" + latex + r"\right)"


def limitar_valor(valor):
    valores = (v for fila in valor for v in fila) if isinstance(valor, list) else (valor,)
    if any(max(v.numerator.bit_length(), v.denominator.bit_length()) > 4096 for v in valores):
        raise ValueError("Los números de la expresión son demasiado grandes para mostrar el procedimiento.")


def leer_matriz(dato, nombre):
    if not isinstance(dato, list) or not 1 <= len(dato) <= LIMITE_MATRIZ or not isinstance(dato[0], list):
        raise ValueError(f"Ingresa una matriz {nombre} de 1 a {LIMITE_MATRIZ} filas y columnas.")
    n = len(dato[0])
    if not 1 <= n <= LIMITE_MATRIZ or any(not isinstance(f, list) or len(f) != n for f in dato):
        raise ValueError(f"Las filas de {nombre} deben tener la misma cantidad de columnas.")
    A = []
    for i, fila in enumerate(dato, 1):
        convertida = []
        for j, valor in enumerate(fila, 1):
            try:
                convertida.append(leer_numero(valor))
            except ValueError as error:
                raise ValueError(f"Matriz {nombre}, fila {i}, columna {j}. {error}") from None
        A.append(convertida)
    return A


def validar_cuadrada(A, operacion):
    if not isinstance(A, list):
        raise ValueError(f"{operacion} requiere una matriz cuadrada.")
    m, n = forma(A)
    if m != n:
        raise ValueError(f"{operacion} requiere una matriz cuadrada; el argumento es de {m} × {n}.")


def operar_binaria(op, X, Y):
    x, y = isinstance(X, list), isinstance(Y, list)
    if op in ("suma", "resta"):
        if x != y:
            raise ValueError("La suma y la resta deben combinar dos matrices o dos escalares.")
        if x:
            if forma(X) != forma(Y):
                raise ValueError(f"La suma y la resta requieren el mismo orden. Se ingresaron {medida(X)} y {medida(Y)}.")
            return suma(X, Y) if op == "suma" else resta(X, Y)
        return X + Y if op == "suma" else X - Y
    if op == "division":
        if y:
            raise ValueError("La división requiere un divisor escalar.")
        if not Y:
            raise ValueError("El divisor de la expresión debe ser distinto de cero.")
        return escalar(X, 1 / Y) if x else X / Y
    if x and y:
        if len(X[0]) != len(Y):
            raise ValueError(f"Producto de {medida(X)} por {medida(Y)}. Las {len(X[0])} columnas del primer factor deben coincidir con las {len(Y)} filas del segundo.")
        return producto(X, Y)
    if x or y:
        return escalar(X, Y) if x else escalar(Y, X)
    return X * Y


def potencia(A, n):
    if not isinstance(A, list):
        if not A and n < 0:
            raise ValueError("Una potencia negativa exige una base distinta de cero.")
        return A ** n
    resultado = identidad(len(A))
    for _ in range(n):
        resultado = producto(resultado, A)
        limitar_valor(resultado)
    return resultado


def comparar_miembros(izquierdo, derecho):
    if izquierdo is None or derecho is None:
        return [ficha("Igualdad sin verificar", nota="Para comparar, ambos miembros deben estar definidos.")]
    if medida(izquierdo) != medida(derecho):
        return [ficha("Miembros de distinto tipo u orden",
                      nota=f"El miembro izquierdo es de {medida(izquierdo)} y el derecho de {medida(derecho)}. No pueden ser iguales.")]
    if izquierdo == derecho:
        return [ficha("Igualdad verificada", nota="Los dos miembros coinciden exactamente con estos datos. "
                      "Para una identidad general hace falta una demostración simbólica.")]
    if isinstance(izquierdo, list):
        i, j, a, b = next((i, j, a, b) for i, (f,g) in enumerate(zip(izquierdo,derecho),1)
                          for j,(a,b) in enumerate(zip(f,g),1) if a != b)
        return [ficha("La igualdad no se cumple", rf"\mathrm{{izq}}_{{{i},{j}}}={num(a)}\ne {num(b)}=\mathrm{{der}}_{{{i},{j}}}",
                      nota=f"La entrada de la fila {i} y columna {j} da un contraejemplo.")]
    return [ficha("La igualdad no se cumple", num(izquierdo) + r"\ne " + num(derecho))]


def ejecutar_expresion(datos):
    matrices, escalares = datos.get("matrices"), datos.get("escalares")
    if not isinstance(matrices, dict) or not isinstance(escalares, dict):
        raise ValueError("Revisa las matrices y los escalares ingresados.")
    r = resultado()
    leidos = {}
    mostrar_pasos = datos.get("mostrar_procedimiento") is not False
    visitas = 0
    detallar_entradas = datos.get("detalle_entradas") is True
    factores = set()

    def inversa(A, etiqueta):
        validar_cuadrada(A, "La inversa")
        metodo = datos.get("metodo_inversa", "gauss")
        if metodo not in ("gauss", "adjunta", "comparar"):
            raise ValueError("Elige un método válido para la inversa.")
        if metodo != "gauss" and len(A) > 6:
            raise ValueError("Para matrices de orden mayor que 6, usa Gauss-Jordan para la inversa.")
        detalle = resultado()
        valor = desarrollar_inversa(A, detalle, metodo, compacto=len(A) > 6, simbolo=etiqueta)
        if valor is None:
            raise ValueError("El argumento de la inversa es singular: su determinante es 0.")
        if mostrar_pasos:
            r["procedimiento"].extend(detalle["procedimiento"])
        r["comprobacion"].extend(detalle["comprobacion"])
        return valor

    def determinante(A, etiqueta):
        validar_cuadrada(A, "El determinante")
        metodo = datos.get("metodo_determinante", "reduccion")
        if metodo not in ("reduccion", "cofactores", "sarrus", "comparar"):
            raise ValueError("Elige un método válido para el determinante.")
        if metodo == "sarrus" and len(A) != 3:
            raise ValueError("La regla de Sarrus se aplica únicamente a matrices de 3 × 3.")
        if metodo in ("cofactores", "comparar") and len(A) > 6:
            raise ValueError("Para matrices de orden mayor que 6, usa reducción triangular.")
        detalle = resultado()
        valor = desarrollar_determinante(A, detalle, {}, metodo, compacto=len(A) > 6, simbolo=etiqueta)
        if mostrar_pasos:
            r["procedimiento"].extend(detalle["procedimiento"])
        r["comprobacion"].extend(detalle["comprobacion"])
        return valor

    def evaluar(a, nivel=0):
        nonlocal visitas
        visitas += 1
        if visitas > 100 or nivel > 60 or not isinstance(a, dict) or not isinstance(a.get("op"), str):
            raise ValueError("La expresión matricial está incompleta o es demasiado extensa.")
        op = a["op"]
        etiqueta = a.get("nombre")
        if op == "matriz" and isinstance(etiqueta, str) and len(etiqueta) == 1 and etiqueta in MATRICES:
            if etiqueta not in leidos:
                try:
                    leidos[etiqueta] = leer_matriz(matrices.get(etiqueta), etiqueta)
                except ValueError as error:
                    raise OperandoInvalido(str(error)) from None
            return leidos[etiqueta], etiqueta, 5
        if op == "vector" and etiqueta in ("u", "v"):
            if etiqueta not in leidos:
                leidos[etiqueta] = leer_vector_columna(datos.get("vectores", {}).get(etiqueta), etiqueta)
            return leidos[etiqueta], etiqueta, 5
        if op == "escalar" and isinstance(etiqueta, str) and re.fullmatch(r"c(?:[1-9]|1[0-2])", etiqueta):
            if etiqueta not in leidos:
                try:
                    leidos[etiqueta] = leer_numero(escalares.get(etiqueta, ""))
                except ValueError as error:
                    raise OperandoInvalido(f"Escalar {etiqueta}. {error}") from None
            simbolo = a.get("simbolo")
            return leidos[etiqueta], simbolo if simbolo in ("c", "r") else rf"c_{{{etiqueta[1:]}}}", 5
        if op == "numero":
            v = leer_numero(a.get("valor"))
            return v, num(v), 5
        if op == "identidad" and type(a.get("orden")) is int and 1 <= a["orden"] <= LIMITE_MATRIZ:
            return identidad(a["orden"]), rf"I_{{{a['orden']}}}", 5
        args = a.get("args")
        if op not in OPERACIONES or not isinstance(args, list) or len(args) != OPERACIONES[op][0]:
            raise ValueError("Revisa los operadores y argumentos de la expresión.")
        p = OPERACIONES[op][1]
        X, sx, px = evaluar(args[0], nivel + 1)
        izq = agrupar(sx) if px < p or (p == 4 and px == 4) else sx
        extra = []
        detalle = []
        if len(args) == 2:
            Y, sy, py = evaluar(args[1], nivel + 1)
            der = agrupar(sy) if py < p or (op in ("suma", "resta", "producto") and py == p) else sy
            v = operar_binaria(op, X, Y)
            nombre = {"suma": "Suma", "resta": "Resta", "producto": "Producto", "division": "División"}[op]
            if op == "division":
                latex = rf"\frac{{{sx}}}{{{sy}}}"
                extra = [rf"\frac{{{valor_latex(X)}}}{{{num(Y)}}}={valor_latex(v)}"]
            else:
                signo = {"suma": "+", "resta": "-", "producto": r"\cdot "}[op]
                latex = izq + signo + der
                extra = [agrupar(valor_latex(X)) + signo + agrupar(valor_latex(Y)) + "=" + valor_latex(v)]
            if op == "producto" and isinstance(X, list) != isinstance(Y, list):
                factores.add(Y if isinstance(X, list) else X)
            if detallar_entradas and isinstance(v, list):
                detalle = describir_entradas(op, X, Y, v)
            elif op == "producto" and isinstance(X, list) and isinstance(Y, list):
                extra.append(rf"r_{{11}}={suma_productos(X[0], [f[0] for f in Y])}={num(v[0][0])}")
        elif op == "det":
            v, latex, nombre = determinante(X, sx), rf"\det\left({sx}\right)", "Determinante"
        elif op == "inv":
            v, latex, nombre = inversa(X, izq), izq + "^{-1}", "Inversa"
        elif op == "negacion":
            v = operar_binaria("producto", Fraction(-1), X)
            latex, nombre = "-" + izq, "Opuesto"
        elif op == "transpuesta":
            if not isinstance(X, list):
                raise ValueError("La transpuesta requiere una matriz.")
            v, latex, nombre = transpuesta(X), izq + "^{T}", "Transpuesta"
            if detallar_entradas:
                detalle = describir_entradas("transpuesta", X, None, v)
        else:
            n = a.get("exponente")
            if type(n) is not int or not -10 <= n <= 10:
                raise ValueError("Usa un exponente entero entre −10 y 10.")
            if isinstance(X, list):
                validar_cuadrada(X, "La potencia")
                if n < 0:
                    X = inversa(X, izq)
                    v = potencia(X, -n)
                else:
                    v = potencia(X, n)
            else:
                v = potencia(X, n)
            latex, nombre = rf"{izq}^{{{n}}}", "Potencia"
        limitar_valor(v)
        if mostrar_pasos:
            r["procedimiento"].append(ficha(nombre, latex + "=" + valor_latex(v), *extra))
            r["procedimiento"].extend(detalle)
        return v, latex, p

    completo = datos.get("estudio_completo", False)
    arbol = datos.get("arbol")
    es_igualdad = isinstance(arbol, dict) and arbol.get("op") == "igualdad"
    if es_igualdad:
        miembros = arbol.get("args")
        if not isinstance(miembros, list) or len(miembros) != 2:
            raise ValueError("La igualdad requiere dos miembros.")
        calculados, expresiones = [], []
        for nombre, miembro in zip(("izquierdo", "derecho"), miembros):
            if mostrar_pasos:
                r["procedimiento"].append(ficha("Desarrollo del miembro " + nombre))
            try:
                valor, texto, _ = evaluar(miembro)
            except OperandoInvalido:
                raise
            except ValueError as error:
                r["solucion"].append(ficha("Miembro " + nombre + " no definido", nota=str(error)))
                valor, texto = None, ""
            else:
                r["solucion"].append(ficha("Miembro " + nombre, texto + "=" + valor_latex(valor),
                                           nota="Orden " + medida(valor) if isinstance(valor, list) else "Resultado escalar."))
            calculados.append(valor)
            expresiones.append(texto)
        expresion = "=".join(expresiones) if all(expresiones) else datos.get("interpretada", datos.get("expresion", ""))
        r["solucion"].extend(comparar_miembros(*calculados))
        v = None
    else:
        try:
            v, expresion, _ = evaluar(arbol)
        except OperandoInvalido:
            raise
        except ValueError as error:
            if not datos.get("informar_incompatibilidad") and (not completo or not leidos):
                raise
            v, expresion = None, datos.get("interpretada", datos.get("expresion", ""))
            r["solucion"].append(ficha("Operación no definida", nota=str(error)))
    if datos.get("incluir_valor") is True:
        from operaciones_matrices import _serializar
        r["valor"] = _serializar(calculados if es_igualdad else v)
    r["resumen"].append(ficha("Expresión interpretada", expresion))
    for etiqueta, valor in leidos.items():
        if isinstance(valor, list):
            tipo = "Vector" if etiqueta in ("u","v") else "Matriz"
            r["resumen"].append(ficha(tipo + " " + etiqueta, etiqueta + "=" + valor_latex(valor),
                                     nota="Orden " + medida(valor)))
        else:
            r["resumen"].append(ficha("Escalar " + etiqueta, rf"c_{{{etiqueta[1:]}}}=" + valor_latex(valor)))
    if detallar_entradas:
        r["factores_usados"] = [str(c) for c in sorted(factores)]
    if isinstance(v, list):
        m, n = forma(v)
        r["solucion"].append(ficha("Matriz resultante", "R=" + valor_latex(v), rf"R\in\mathbb R^{{{m}\times {n}}}", nota=tipo_matriz(v)))
        if datos.get("mostrar_analisis") is not False:
            detalle = analizar_matriz(v, resultado(), simbolo="R", pasos=mostrar_pasos)
            r["analisis"] = detalle["solucion"]
            r["procedimiento"].extend(detalle["procedimiento"])
            r["comprobacion"].extend(detalle["comprobacion"])
    elif v is not None:
        r["solucion"].append(ficha("Resultado escalar", expresion + "=" + num(v)))
    if completo:
        for nombre, celdas in matrices.items():
            if not any(str(x).strip() for fila in celdas for x in fila):
                continue
            A = leidos.get(nombre) or leer_matriz(celdas, nombre)
            detalle = analizar_matriz(A, resultado(), simbolo=nombre, pasos=False)
            m, n = forma(A)
            analisis = r.setdefault("analisis", [])
            analisis.append(ficha("Matriz " + nombre, rf"{nombre}\in\mathbb R^{{{m}\times {n}}}", nota=tipo_matriz(A)))
            if m == n:
                desarrollar_determinante(A, detalle, {}, "reduccion", compacto=True, simbolo=nombre)
                desarrollar_inversa(A, detalle, "gauss", compacto=True, simbolo=nombre)
            analisis.extend({**f, "titulo": nombre + " · " + f["titulo"]} for f in detalle["solucion"])
            r["comprobacion"].extend(detalle["comprobacion"])
    return r
