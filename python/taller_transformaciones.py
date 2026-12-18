"""Estudia transformaciones entre espacios reales de dimensión finita."""

import ast
import re
from fractions import Fraction
from math import prod

from modulos.modulo_matrices import gauss_jordan_inversa, identidad, producto
from espacios_lineales import (
    aplicar, base, bloque_ecuaciones, columnas, dimension, familia, ficha, filas,
    grafica_vectores, lineal, mat, num, numero, producto_verificado,
    registrar_reduccion, resultado, suma_productos, trazo, validar_base, vec, vector,
)
from taller_matrices import registrar_producto
from operaciones_matrices import multiplicar_matrices


def multiplicar_polinomios(P, Q, grado=5, lineal_desde=None):
    R = {}
    for a, x in P.items():
        for b, y in Q.items():
            exponente = tuple(i + j for i, j in zip(a, b))
            if lineal_desde is not None and sum(exponente[lineal_desde:]) > 1:
                raise ValueError("Usa una definición lineal en los parámetros.")
            if sum(exponente) > grado:
                raise ValueError(f"Las fórmulas polinómicas admiten hasta grado {grado}.")
            R[exponente] = R.get(exponente, 0) + x * y
    return {p: c for p, c in R.items() if c}


def leer_polinomio(texto, n, grado=5, lineal_desde=None):
    """Interpreta expresiones polinómicas sin evaluar código ni usar aritmética flotante."""
    cero = (0,) * n
    entrada = texto.strip().lower().translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉−", "0123456789-"))
    entrada = re.sub(r"x_(\d+)", r"x\1", entrada.replace("^", "**").replace("×", "*").replace("÷", "/").replace(",", "."))
    patron = r"\d+(?:\.\d*)?(?:e[+-]?\d+)?|\.\d+(?:e[+-]?\d+)?|x\d*|[yz]|\*\*|[()+*/-]"
    tokens = re.findall(patron, entrada)
    if "".join(tokens) != re.sub(r"\s+", "", entrada) or len(tokens) > 100:
        raise ValueError("Usa componentes polinómicas con x1, x2, etc., como 2x1−x2.")
    partes = []
    for i, token in enumerate(tokens):
        if i and (tokens[i-1] == ")" or re.match(r"[\d.xyz]", tokens[i-1])) and (token == "(" or re.match(r"[xyz]", token)):
            partes.append("*")
        partes.append(token)
    fuente = "".join(partes)

    def evaluar(nodo):
        if isinstance(nodo, ast.Constant) and type(nodo.value) in (int, float):
            c = numero(ast.get_source_segment(fuente, nodo))
            return {cero: c} if c else {}
        if isinstance(nodo, ast.Name):
            j = {"x": 1, "y": 2, "z": 3}.get(nodo.id)
            j = int(nodo.id[1:]) if j is None else j
            if not 1 <= j <= n:
                raise ValueError(f"La variable {nodo.id} queda fuera de la dimensión del dominio.")
            monomio = tuple(int(i == j) for i in range(1, n + 1))
            return {monomio: Fraction(1)}
        if isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, (ast.UAdd, ast.USub)):
            signo = -1 if isinstance(nodo.op, ast.USub) else 1
            return {p: signo * c for p, c in evaluar(nodo.operand).items()}
        if isinstance(nodo, ast.BinOp):
            P, Q = evaluar(nodo.left), evaluar(nodo.right)
            if isinstance(nodo.op, (ast.Add, ast.Sub)):
                signo = -1 if isinstance(nodo.op, ast.Sub) else 1
                return {p: c for p in P.keys() | Q.keys() if (c := P.get(p, 0) + signo * Q.get(p, 0))}
            if isinstance(nodo.op, ast.Mult):
                return multiplicar_polinomios(P, Q, grado, lineal_desde)
            if isinstance(nodo.op, ast.Div):
                if len(Q) != 1 or not Q.get(cero):
                    raise ValueError("Usa divisores constantes distintos de cero.")
                return {p: c / Q[cero] for p, c in P.items()}
            if isinstance(nodo.op, ast.Pow):
                exponente = Q.get(cero, 0)
                if set(Q) - {cero} or exponente != int(exponente) or not 0 <= exponente <= grado:
                    raise ValueError(f"Usa exponentes enteros entre 0 y {grado}.")
                R = {cero: Fraction(1)}
                for _ in range(int(exponente)):
                    R = multiplicar_polinomios(R, P, grado, lineal_desde)
                return R
        raise ValueError("Usa una expresión polinómica por componente.")

    try:
        return evaluar(ast.parse(fuente, mode="eval").body)
    except SyntaxError:
        raise ValueError("Revisa los operadores y paréntesis de cada componente.") from None


def polinomio_latex(P):
    partes = []
    for p, c in sorted(P.items(), key=lambda v: (-sum(v[0]), tuple(-e for e in v[0]))):
        variables = "".join(rf"x_{{{i}}}" + (rf"^{{{e}}}" if e > 1 else "")
                            for i, e in enumerate(p, 1) if e)
        termino = (num(abs(c)) if abs(c) != 1 or not variables else "") + variables
        partes.append(("-" if c < 0 else "+" if partes else "") + termino)
    return "".join(partes) or "0"


def evaluar_polinomio(P, v):
    return sum(c * prod(x**e for x, e in zip(v, m)) for m, c in P.items())


def testigo(P, n):
    """Encuentra un punto con P distinto de cero por especialización sucesiva."""
    v = []
    for j in range(n):
        for x in range(6):
            reducido = {}
            for m, c in P.items():
                exponente = m[:j] + (0,) + m[j + 1:]
                reducido[exponente] = reducido.get(exponente, 0) + c * x**m[j]
            if any(reducido.values()):
                P = {m: c for m, c in reducido.items() if c}
                v.append(x)
                break
    return v


def testigo_homogeneidad(P, n):
    """Encuentra un vector en el que T(2u) y 2T(u) difieren si T(0)=0."""
    for polinomio in P:
        diferencia = {p: (2**sum(p) - 2) * c for p, c in polinomio.items() if sum(p) > 1}
        if diferencia:
            return testigo(diferencia, n)
    return None


def comprobar_linealidad(P, n):
    """Obtiene la matriz estándar o un contraejemplo exacto de linealidad."""
    cero = (0,) * n
    origen = [p.get(cero, 0) for p in P]
    if any(origen):
        return None, ficha("Criterio del vector cero", "T(0)=" + vec(origen) + r"\ne 0",
            nota="La regla no es lineal. Una transformación lineal debe enviar el origen al origen.")
    v = testigo_homogeneidad(P, n)
    if v is not None:
        a = [evaluar_polinomio(p, [2 * x for x in v]) for p in P]
        b = [2 * evaluar_polinomio(p, v) for p in P]
        return None, ficha("Contraejemplo de homogeneidad", "v=" + vec(v),
            "T(2v)=" + vec(a) + r"\ne 2T(v)=" + vec(b), nota="La regla no es lineal.")
    monomios = [tuple(int(i == j) for i in range(n)) for j in range(n)]
    A = [[p.get(e, Fraction(0)) for e in monomios] for p in P]
    return A, ficha("Linealidad", r"T(\alpha u+\beta v)=\alpha T(u)+\beta T(v)",
        nota="Tras simplificar, cada componente es una combinación lineal de las coordenadas.")


def leer_transformacion(d):
    modo = d.get("modo")
    if modo == "matriz":
        return filas(d.get("A"), "la matriz de T"), None, None
    n = dimension(d.get("dimension"), "La dimensión del dominio")
    if modo == "formula":
        texto = d.get("formula", "")
        componentes = [l.strip() for l in texto.splitlines() if l.strip()]
        if len(texto) > 1200 or not 1 <= len(componentes) <= 6:
            raise ValueError("Escribe entre una y seis componentes, una por línea.")
        P = [leer_polinomio(l, n) for l in componentes]
        f = bloque_ecuaciones([rf"T(x)_{{{i}}}&={polinomio_latex(p)}" for i, p in enumerate(P, 1)])
        r = resultado(ficha("Regla ingresada", f),
                      ficha("Dominio y codominio", rf"T:\mathbb R^{{{n}}}\longrightarrow\mathbb R^{{{len(P)}}}"))
        A, criterio = comprobar_linealidad(P, n)
        if A is None:
            r["solucion"].append(criterio)
        return A, r, None
    if modo == "imagenes":
        imagenes = filas(d.get("imagenes"), "las imágenes de la base")
        if len(imagenes) != n:
            raise ValueError(f"Escribe una imagen por vector de la base del dominio ({n} filas).")
        B = base_opcional(d.get("base_imagenes", ""), n)
        Y = columnas(imagenes)
        return producto(Y, gauss_jordan_inversa(B)["inversa"]), None, (B, Y)
    raise ValueError("Elige cómo quieres ingresar la transformación.")


def base_opcional(texto, n):
    if not texto.strip():
        return identidad(n)
    B = columnas(filas(texto, "la base B"))
    validar_base(B, n, "La base B")
    return B


def es_transformacion(d):
    A, r, datos_base = leer_transformacion(d)
    if A is None:
        return r
    n, m = len(A[0]), len(A)
    if r is None:
        r = resultado(ficha("Dominio y codominio", rf"T:\mathbb R^{{{n}}}\longrightarrow\mathbb R^{{{m}}}"))
    r["resumen"].append(ficha("Matriz estándar de T", "A=" + mat(A)))
    if datos_base:
        B, Y = datos_base
        r["procedimiento"].append(ficha("Imágenes como columnas", "B=" + mat(B), "[T(b_1)\\ \\cdots\\ T(b_n)]=" + mat(Y),
            "A=[T(b_1)\\ \\cdots\\ T(b_n)] B^{-1}=" + mat(A)))
        r["comprobacion"].append(ficha("Imágenes recuperadas", "AB=" + mat(producto(A, B)) + "=" + mat(Y)))
    if d["grupo"] == "definir":
        r["solucion"].append(ficha("Transformación lineal", "T(x)=Ax",
            nota="La representación matricial conserva la suma y el producto por escalar."))
        r["comprobacion"].append(ficha("Criterios de linealidad",
            "A(u+v)=Au+Av", "A(cu)=c(Au)"))
        if d.get("v", "").strip():
            v = vector(d["v"], "v", n)
            agregar_evaluacion(r, A, v)
        return r

    op = d["opcion"]
    b = vector(d.get("b"), "b", m) if op == "preimagen" else None
    a = lineal(A, b)
    registrar_reduccion(r, a, n if b is not None else None)
    if b is None:
        agregar_analisis(r, A, a, op)
    else:
        agregar_preimagen(r, A, b, a)
    return r


def agregar_analisis(r, A, a, op="todo"):
    m, n = len(A), len(A[0])
    rango = len(a["pivotes"])
    if op in ("nucleo", "todo"):
        r["solucion"].append(ficha("Núcleo", r"\mathcal B_{\ker T}=" + base(a["nulo"]),
            rf"\operatorname{{nul}}(T)={n-rango}", ayuda="Las direcciones se obtienen de las variables libres de Ax=0."))
        if a["nulo"]:
            r["comprobacion"].append(ficha("Vectores del núcleo",
                *[f"T{vec(v)}={vec(aplicar(A, v))}" for v in a["nulo"]]))
    if op in ("imagen", "todo"):
        V = columnas(A)
        r["solucion"].append(ficha("Imagen", r"\mathcal B_{\operatorname{Im}T}=" + base([V[j] for j in a["pivotes"]]),
            rf"\operatorname{{rango}}(T)={rango}", ayuda="Se eligen las columnas originales asociadas a los pivotes de A."))
    if op in ("clasificacion", "todo"):
        conclusion = (["Inyectiva" if rango == n else "No inyectiva",
                       "sobreyectiva" if rango == m else "no sobreyectiva"])
        if rango == n == m:
            conclusion.append("biyectiva")
        r["solucion"].append(ficha("Clasificación",
            rf"\operatorname{{rango}}(T)={rango},\quad \dim(V)={n},\quad \dim(W)={m}",
            nota=", ".join(conclusion) + ".",
            ayuda="Inyectividad exige nulidad cero. Sobreyectividad exige rango igual a la dimensión del codominio."))
    r["comprobacion"].append(ficha("Teorema de rango y nulidad",
            rf"\dim(\ker T)+\dim(\operatorname{{Im}}T)={n-rango}+{rango}={n}=\dim(V)"))


def agregar_preimagen(r, A, b, a):
    r["resumen"].append(ficha("Vector objetivo", "b=" + vec(b)))
    p = a["particular"]
    nota = "No existe una preimagen." if p is None else "La preimagen es única." if not a["nulo"] else "Hay infinitas preimágenes."
    r["solucion"].append(ficha("Preimagen de b", familia(p, a["nulo"]), nota=nota))
    if p is not None:
        r["comprobacion"].append(ficha("Comprobación en Ax=b", *producto_verificado(A, p, a["nulo"], b)))
    else:
        fila = next(f for f in a["rref"] if not any(f[:-1]) and f[-1])
        r["comprobacion"].append(ficha("Fila contradictoria", f"0={num(fila[-1])}"))



def agregar_evaluacion(r, A, v):
    w = aplicar(A, v)
    r["solucion"].append(ficha("Imagen del vector", f"T(v)=A{vec(v)}={vec(w)}"))
    r["procedimiento"].append(ficha("Producto por filas", *[
        rf"T(v)_{{{i}}}={suma_productos(f, v)}={num(y)}" for i, (f, y) in enumerate(zip(A, w), 1)]))
    r["grafica"] = grafica_imagen(v, w)


def grafica_imagen(v, w):
    n, m = len(v), len(w)
    origen = trazo("v", [0] * n, v, tipo="vector")
    imagen = trazo("T(v)", [0] * m, w, tipo="vector")
    if n == m:
        return grafica_vectores([origen, imagen], n)
    if n <= 3 and m <= 3:
        return {"paneles": [{"titulo": "Dominio", **grafica_vectores([origen], n)},
                            {"titulo": "Codominio", **grafica_vectores([imagen], m)}]}


def coordenadas(d):
    op = d["opcion"]
    B = columnas(filas(d.get("base_b"), "la base B"))
    n = len(B)
    validar_base(B, n, "La base B")
    r = resultado(ficha("Base de origen", "B=" + mat(B)))
    if op == "coordenadas":
        v = vector(d.get("v"), "v", n)
        a = lineal(B, v)
        r["resumen"].append(ficha("Vector", "v=" + vec(v)))
        registrar_reduccion(r, a, n)
        w = a["particular"]
        r["solucion"].append(ficha("Coordenadas en B", "[v]_B=" + vec(w)))
        r["comprobacion"].append(ficha("Reconstrucción", f"B[v]_B={vec(aplicar(B,w))}=v"))
        return r
    C = columnas(filas(d.get("base_c"), "la base C"))
    m = len(C)
    if op == "cambio" and n != m:
        raise ValueError("Para cambiar las coordenadas de un vector ambas bases deben pertenecer al mismo espacio.")
    validar_base(C, m, "La base C")
    Ci = gauss_jordan_inversa(C)["inversa"]
    r["resumen"].append(ficha("Base de destino", "C=" + mat(C)))
    if op == "cambio":
        P = producto(Ci, B)
        r["procedimiento"].append(ficha("Matriz de cambio", r"P_{C\leftarrow B}=C^{-1}B=" + mat(P)))
        r["solucion"].append(ficha("Cambio de B a C", r"[v]_C=P_{C\leftarrow B}[v]_B"))
        r["comprobacion"].append(ficha("Reconstrucción de la base", r"CP_{C\leftarrow B}=" + mat(producto(C, P)) + "=B"))
        if d.get("coordenadas_b", "").strip():
            w = vector(d["coordenadas_b"], "las coordenadas en B", n)
            x = aplicar(P, w)
            r["solucion"].append(ficha("Coordenadas obtenidas", f"[v]_B={vec(w)},\\quad [v]_C={vec(x)}"))
            r["comprobacion"].append(ficha("Mismo vector en ambas bases", f"B[v]_B={vec(aplicar(B,w))}=C[v]_C"))
    else:
        A, evaluacion, _ = leer_transformacion(d)
        if A is None:
            return evaluacion
        if len(A) != m or len(A[0]) != n:
            raise ValueError(f"La matriz estándar debe ser de {m}×{n} para estas bases.")
        r["resumen"].append(ficha("Matriz estándar", "A=" + mat(A)))
        matriz_en_bases(r, A, B, C, Ci)
    return r


def matriz_en_bases(r, A, B, C, Ci):
    AB = producto(A, B)
    M = producto(Ci, AB)
    r["procedimiento"].append(ficha("Imágenes de la base del dominio", "AB=" + mat(AB)))
    r["solucion"].append(ficha("Matriz en las bases B y C", r"[T]_{C\leftarrow B}=C^{-1}AB=" + mat(M)))
    r["comprobacion"].append(ficha("Reconstrucción de imágenes", r"C[T]_{C\leftarrow B}=" + mat(producto(C,M)) + "=AB"))


def composicion(d):
    op = d["opcion"]
    if op == "componer":
        A, evaluacion, _ = leer_transformacion(d)
        if A is None:
            return evaluacion
        B = filas(d.get("B"), "la matriz de S")
        if len(A) != len(B[0]):
            raise ValueError("El codominio de T debe coincidir con el dominio de S.")
        M, pasos = multiplicar_matrices(B, A)
        n = len(A[0])
        v = vector(d.get("v"), "v", n) if d.get("v", "").strip() else [Fraction(i == 0) for i in range(n)]
        Tv = aplicar(A, v)
        w = aplicar(B, Tv)
        r = resultado(ficha("Primero T", "A=" + mat(A)), ficha("Después S", "B=" + mat(B)))
        registrar_producto(r, pasos)
        r["solucion"].append(ficha("Composición", "S\\circ T\\;:\\;BA=" + mat(M)))
        r["comprobacion"].append(ficha("Evaluación sucesiva", f"v={vec(v)},\\quad T(v)={vec(Tv)}",
                                      "S(T(v))=" + vec(w) + "=(S\\circ T)(v)"))
        r["grafica"] = grafica_imagen(v, w)
        return r

    v = vector(d.get("v"), "v")
    n = len(v)
    if n not in (2, 3):
        raise ValueError("Usa dos o tres componentes para visualizar la transformación.")
    A = identidad(n)
    if op == "rotacion":
        # Los giros de un cuarto de vuelta conservan las coordenadas exactas.
        angulo = d.get("angulo", "90")
        if angulo not in ("90", "180", "270"):
            raise ValueError("Elige un giro de 90°, 180° o 270°.")
        c, s = {"90": (0, 1), "180": (-1, 0), "270": (0, -1)}[angulo]
        A[0][:2], A[1][:2] = [Fraction(c), Fraction(-s)], [Fraction(s), Fraction(c)]
        titulo = f"Rotación de {angulo}°" + (" alrededor del eje z" if n == 3 else "")
    elif op in ("reflexion", "proyeccion"):
        eje = dimension(d.get("eje"), "El eje")
        if eje > n:
            raise ValueError("La coordenada elegida debe existir en el espacio.")
        A[eje-1][eje-1] = Fraction(-1 if op == "reflexion" else 0)
        titulo = f"{'Reflexión' if op == 'reflexion' else 'Proyección'} respecto de x{eje}=0"
    else:
        c = numero(d.get("c"))
        A = [[c * x for x in f] for f in A]
        titulo = "Escalamiento"
    r = resultado(ficha(titulo, "A=" + mat(A), "v=" + vec(v)))
    agregar_evaluacion(r, A, v)
    if n == 2:
        cuadrado = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
        r["grafica"]["trazos"] += grafica_vectores([
            trazo("Cuadrado original", *cuadrado, tipo="contorno"),
            trazo("Cuadrado transformado", *[aplicar(A, q) for q in cuadrado], tipo="contorno")], n)["trazos"]
    return r
