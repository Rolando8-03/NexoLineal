"""Lectura exacta y reducción compartida por vectores, matrices y transformaciones."""

from fractions import Fraction
from math import isqrt
import re

from entrada_datos import convertir_numero, validar_numero_sistema
from formato_latex import numero_latex as num
from operaciones_matrices import reducir_a_rref, _serializar
from relaciones_vectoriales import multiplicar_matriz_vector as aplicar


def numero(texto):
    """Lee un dato exacto con los mismos límites numéricos que Sistemas lineales."""
    validar_numero_sistema(texto)
    return convertir_numero(texto)


def filas(texto, nombre):
    """Lee filas de hasta seis componentes y conserva las fracciones."""
    if not isinstance(texto, str) or len(texto) > 1800:
        raise ValueError(f"Revisa el tamaño de {nombre}.")
    celdas = [linea.split() for linea in texto.splitlines() if linea.strip()]
    if not 1 <= len(celdas) <= 6 or not 1 <= len(celdas[0]) <= 6:
        raise ValueError(f"{nombre} admite de 1 a 6 filas y de 1 a 6 componentes por fila.")
    if any(len(fila) != len(celdas[0]) for fila in celdas):
        raise ValueError(f"Todas las filas de {nombre} deben tener la misma longitud.")
    return [[numero(v) for v in fila] for fila in celdas]


def vector(texto, nombre, n=None):
    """Lee un solo vector y comprueba su dimensión cuando se conoce."""
    lista = filas(texto, nombre)
    if len(lista) != 1 or (n is not None and len(lista[0]) != n):
        cantidad = f" con {n} componentes" if n is not None else ""
        raise ValueError(f"Escribe {nombre} en una sola fila{cantidad}.")
    return lista[0]


def columnas(vectores):
    """Construye una matriz con los vectores suministrados como columnas."""
    return [list(fila) for fila in zip(*vectores)]


def mat(A, corte=None, *, simbolica=False):
    """Formatea una matriz, con una barra opcional antes de las columnas aumentadas."""
    if not A:
        return r"\varnothing"
    formato_celda = str if simbolica else num
    contenido = r" \\ ".join(" & ".join(formato_celda(v) for v in fila) for fila in A)
    if corte is None:
        return rf"\begin{{bmatrix}}{contenido}\end{{bmatrix}}"
    formato = "c" * corte + "|" + "c" * (len(A[0]) - corte)
    return rf"\left[\begin{{array}}{{{formato}}}{contenido}\end{{array}}\right]"


def vec(v):
    return mat([[x] for x in v])


def base(vectores):
    return r"\left\{" + r",\quad ".join(vec(v) for v in vectores) + r"\right\}" if vectores else r"\varnothing"


def punto(u, v):
    return sum(a * b for a, b in zip(u, v))


def restar(u, v):
    return [a - b for a, b in zip(u, v)]


def cruz(u, v):
    return [u[i - 2] * v[i - 1] - u[i - 1] * v[i - 2] for i in range(3)]


def raiz(q):
    """Presenta raíces exactas y simplifica las que son racionales."""
    q = Fraction(q)
    n, d = isqrt(q.numerator), isqrt(q.denominator)
    if n * n == q.numerator and d * d == q.denominator:
        return num(Fraction(n, d))
    return rf"\sqrt{{{num(q)}}}"


def suma_productos(u, v):
    return " + ".join(rf"\left({num(a)}\right)\left({num(b)}\right)" for a, b in zip(u, v))


def combinacion_latex(coeficientes, terminos):
    """Combina coeficientes exactos y términos ya formateados como LaTeX."""
    return "".join(("-" if c < 0 else "+") + (num(abs(c)) if abs(c) != 1 else "") + t
                   for c, t in zip(coeficientes, terminos) if c).lstrip("+") or "0"


def lineal(A, b=None, registrar=True):
    """Reduce [A|b] una sola vez y obtiene los pivotes y un conjunto solución exacto."""
    n = len(A[0])
    ampliada = A if b is None else [fila + [v] for fila, v in zip(A, b)]
    escalonada, reducida, pasos = reducir_a_rref(ampliada, registrar)
    posiciones = [(i, j) for i, fila in enumerate(reducida)
                  for j in [next((k for k, v in enumerate(fila) if v), None)] if j is not None]
    pivotes = [(i, j) for i, j in posiciones if j < n]
    libres = [j for j in range(n) if all(j != p for _, p in pivotes)]
    direcciones = []
    for j in libres:
        v = [Fraction(k == j) for k in range(n)]
        for i, p in pivotes:
            v[p] = -reducida[i][j]
        direcciones.append(v)
    particular = None
    if len(pivotes) == len(posiciones):
        particular = [Fraction(0)] * n
        if b is not None:
            for i, j in pivotes:
                particular[j] = reducida[i][-1]
    return {"ref": escalonada, "rref": reducida, "pasos": pasos,
            "pivotes": [j for _, j in pivotes], "nulo": direcciones, "particular": particular}


def familia(a, direcciones, variable="x"):
    """Escribe un conjunto solución afín, con parámetros si hacen falta."""
    if a is None:
        return r"\mathcal S=\varnothing"
    terminos = ([vec(a)] if any(a) or not direcciones else [])
    if len(direcciones) == 1:
        terminos.append("t" + vec(direcciones[0]))
        parametros = r",\quad t\in\mathbb R"
    elif direcciones:
        terminos += [rf"t_{{{i}}}{vec(v)}" for i, v in enumerate(direcciones, 1)]
        parametros = r",\quad t_i\in\mathbb R"
    else:
        parametros = ""
    return variable + "=" + "+".join(terminos) + parametros


def producto_verificado(A, a, direcciones, b):
    ecuaciones = []
    if a is not None:
        ecuaciones.append(rf"A{vec(a)}={vec(aplicar(A, a))}={vec(b)}")
        ecuaciones += [rf"A{vec(v)}={vec(aplicar(A, v))}" for v in direcciones]
    return ecuaciones


def ficha(titulo, *formulas, nota="", ayuda=""):
    return {"titulo": titulo, "formulas": list(formulas), "nota": nota, "ayuda": ayuda}


def resultado(*resumen):
    return {"resumen": list(resumen), "procedimiento": [], "solucion": [], "comprobacion": []}


def reunir_incisos(resultados):
    """Conserva las secciones y gráficas habituales de cada cálculo."""
    if len(resultados) == 1:
        return resultados[0]
    total = resultado()
    graficas = []
    for i, parcial in enumerate(resultados, 1):
        prefijo = f"Inciso {i} · "
        for seccion in ("resumen", "procedimiento", "solucion", "comprobacion", "analisis", "propiedades"):
            if parcial.get(seccion):
                total.setdefault(seccion, []).extend(
                    {**f, "titulo": prefijo + f["titulo"]} for f in parcial[seccion]
                )
        if parcial.get("grafica"):
            grafica = parcial["grafica"]
            graficas.extend(
                {**panel, "titulo": prefijo + panel.get("titulo", "Gráfica")}
                for panel in grafica.get("paneles", [grafica])
            )
    if graficas:
        total["grafica"] = {"paneles": graficas}
    return total


def registrar_reduccion(r, datos, corte=None):
    r["procedimiento"] += [
        {**ficha(f"Paso {i}", mat(p["matriz"], corte)), "fila": _serializar(p)}
        for i, p in enumerate(datos["pasos"], 1)
    ]
    if not datos["pasos"]:
        r["procedimiento"].append(ficha("Reducción", mat(datos["rref"], corte),
                                        nota="La matriz ya está en forma escalonada reducida."))


def grafica_vectores(trazos, n):
    """Entrega puntos exactos para una gráfica en el espacio de entrada."""
    if n <= 3:
        return {"dimension": n, "trazos": _serializar(trazos)}


def trazo(nombre, *puntos, tipo="linea"):
    return {"nombre": nombre, "puntos": puntos, "tipo": tipo}


def validar_base(B, n, nombre):
    if len(B) != n or len(B[0]) != n or len(lineal(B)["pivotes"]) != n:
        raise ValueError(f"{nombre} debe tener {n} vectores linealmente independientes de dimensión {n}.")


def bloque_ecuaciones(ecuaciones):
    return r"\begin{aligned}" + r" \\ ".join(ecuaciones) + r"\end{aligned}"


def dimension(texto, nombre):
    if not re.fullmatch("[1-6]", str(texto)):
        raise ValueError(f"{nombre} debe ser un entero entre 1 y 6.")
    return int(texto)
