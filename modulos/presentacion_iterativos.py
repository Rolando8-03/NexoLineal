"""Prepara la notación LaTeX compartida por la pantalla y la exportación PDF.

Los cálculos permanecen en metodos_iterativos. Aquí se usan sus filas registradas
para explicar exactamente qué valores leyó cada método.
"""
import math
from fractions import Fraction

from entrada_datos import convertir_numero
from formato_latex import numero_latex, matriz_latex, sistema_latex


def numero(valor):
    """Escribe fracciones exactas y aproximaciones con diez cifras significativas."""
    if valor is None:
        return r"\mathrm{no\ definido}"
    if isinstance(valor, Fraction):
        return numero_latex(valor)
    if not isinstance(valor, float):
        return numero_latex(convertir_numero(valor))
    if not math.isfinite(valor):
        return r"\mathrm{no\ finito}"
    texto = format(valor, ".10g")
    if "e" in texto:
        mantisa, exponente = texto.split("e")
        return rf"{mantisa}\times 10^{{{int(exponente)}}}"
    return texto


def vector(valores):
    return r"\left(" + r",\;".join(numero(x) for x in valores) + r"\right)"


def matriz(valores):
    return r"\begin{pmatrix}" + r"\\".join(
        "&".join(numero(v) for v in fila) for fila in valores
    ) + r"\end{pmatrix}"


def _numerador(fila, b, i, variables):
    """Evita dobles signos al mover los términos fuera de la diagonal."""
    texto = numero(b)
    for j, coef in enumerate(fila):
        if j == i or coef == 0:
            continue
        signo = "-" if coef > 0 else "+"
        factor = "" if abs(coef) == 1 else numero(abs(coef))
        texto += signo + factor + variables[j]
    return texto


def _resolver_inferior(A, b):
    """Sustitución hacia adelante sobre la parte inferior de A, con fracciones."""
    x = []
    for i, fila in enumerate(A):
        suma = sum(fila[j] * x[j] for j in range(i))
        x.append((b[i] - suma) / fila[i])
    return x


def formas_matriciales(A, b):
    """Obtiene T y c de ambos métodos por los despejes y sustitución triangular."""
    n = len(A)
    tj = [[Fraction(0) if i == j else -A[i][j] / A[i][i]
           for j in range(n)] for i in range(n)]
    cj = [b[i] / A[i][i] for i in range(n)]
    columnas_gs = [_resolver_inferior(A, [-A[i][j] if j > i else Fraction(0)
                                         for i in range(n)]) for j in range(n)]
    tgs = [[columnas_gs[j][i] for j in range(n)] for i in range(n)]
    cgs = _resolver_inferior(A, b)
    resultados = []
    for nombre, t, c in [("Jacobi", tj, cj), ("Gauss-Seidel", tgs, cgs)]:
        resultados.append({
            "metodo": nombre, "T": [[str(v) for v in fila] for fila in t],
            "c": [str(v) for v in c],
            "latex": r"\mathbf{x}^{(k+1)}=\underbrace{" + matriz(t)
                     + r"}_{T}\mathbf{x}^{(k)}+\underbrace{" + matriz([[v] for v in c])
                     + r"}_{\mathbf{c}}",
        })
    return resultados


def resumen_matematico(A, b, orden):
    """Describe los datos originales, los intercambios y los despejes usados."""
    original = [fila + [valor] for fila, valor in zip(A, b)]
    filas = list(range(len(A)))
    pasos = []
    for i, deseada in enumerate(orden):
        j = filas.index(deseada)
        if i != j:
            filas[i], filas[j] = filas[j], filas[i]
            pasos.append({
                "operacion": rf"F_{{{i + 1}}}\leftrightarrow F_{{{j + 1}}}",
                "matriz": matriz_latex([original[f] for f in filas], len(A)),
            })
    usada = [A[i] for i in orden]
    busada = [b[i] for i in orden]
    pruebas, despejes = [], []
    for i, fila in enumerate(usada):
        suma = sum(abs(v) for j, v in enumerate(fila) if j != i)
        terminos = "+".join(numero(abs(v)) for j, v in enumerate(fila) if j != i) or "0"
        relacion = ">" if abs(fila[i]) > suma else (r"\leq")
        pruebas.append(rf"|a_{{{i+1}{i+1}}}|=|{numero(fila[i])}|={numero(abs(fila[i]))}"
                       + relacion + terminos + "=" + numero(suma))
        variables = [rf"x_{{{j+1}}}" for j in range(len(A))]
        despejes.append(rf"x_{{{i+1}}}=\frac{{{_numerador(fila, busada[i], i, variables)}}}"
                        + rf"{{{numero(fila[i])}}}")
    return {
        "ecuaciones": sistema_latex(A, b),
        "coeficientes": matriz(A), "vector_b": matriz([[v] for v in b]),
        "matriz_original": matriz_latex(original, len(A)),
        "matriz_ordenada": matriz_latex([original[i] for i in orden], len(A)),
        "pasos_orden": pasos, "pruebas": pruebas, "despejes": despejes,
        "formas": formas_matriciales(usada, busada),
        "formulas": [
            {"titulo": "Gauss-Seidel",
             "latex": r"x_i^{(k)}=\frac{b_i-\sum_{j<i}a_{ij}x_j^{(k)}-\sum_{j>i}a_{ij}x_j^{(k-1)}}{a_{ii}}"},
            {"titulo": "Jacobi",
             "latex": r"x_i^{(k)}=\frac{b_i-\sum_{j\ne i}a_{ij}x_j^{(k-1)}}{a_{ii}}"},
            {"titulo": "Norma infinito del cambio",
             "latex": r"\|\Delta\mathbf{x}^{(k)}\|_\infty=\max_i|x_i^{(k)}-x_i^{(k-1)}|"},
            {"titulo": "Norma euclidiana",
             "latex": r"\|\Delta\mathbf{x}^{(k)}\|_2=\sqrt{\sum_i(x_i^{(k)}-x_i^{(k-1)})^2}"},
            {"titulo": "Residuo",
             "latex": r"\|A\mathbf{x}^{(k)}-\mathbf{b}\|_\infty=\max_i|\sum_j a_{ij}x_j^{(k)}-b_i|"},
        ],
    }


def procedimiento_iteracion(respuesta, metodo, k):
    """Explica una fila guardada; usa valores nuevos solo donde corresponde."""
    tabla = respuesta["resultados"][metodo]["tabla"]
    if not isinstance(k, int) or not 0 <= k < len(tabla):
        raise ValueError("La iteración solicitada no está registrada.")
    A = [[convertir_numero(v) for v in fila] for fila in respuesta["A"]]
    b = [convertir_numero(v) for v in respuesta["b"]]
    orden = [i - 1 for i in respuesta["orden"]]
    x = tabla[k]["x"]
    anterior = tabla[k-1]["x"] if k else None
    variables, normas, residuos = [], [], []
    if k:
        for i, origen in enumerate(orden):
            usados = [x[j] if metodo in ("Gauss-Seidel", "SOR") and j < i else anterior[j]
                       for j in range(len(x))]
            reemplazos = [rf"\left({numero(v)}\right)" for v in usados]
            arriba = _numerador(A[origen], b[origen], i, reemplazos)
            calculo = rf"\frac{{{arriba}}}{{{numero(A[origen][i])}}}"
            if metodo == "SOR":
                w = numero(respuesta["omega"])
                calculo = rf"(1-{w})({numero(anterior[i])})+{w}\left({calculo}\right)"
            variables.append(rf"x_{{{i+1}}}^{{({k})}}=" + calculo + rf"\simeq {numero(x[i])}")
        diferencias = [v - previo for v, previo in zip(x, anterior)]
        for i, (nuevo, previo, delta) in enumerate(zip(x, anterior, diferencias)):
            normas.append(rf"\Delta x_{{{i+1}}}^{{({k})}}={numero(nuevo)}"
                          + rf"-\left({numero(previo)}\right)\simeq {numero(delta)}")
        if respuesta["porcentual"]:
            for i, (nuevo, previo, porcentaje) in enumerate(zip(x, anterior, tabla[k]["porcentajes"]), 1):
                prefijo = rf"\varepsilon_{{a,{i}}}="
                if nuevo == 0:
                    normas.append(prefijo + r"\mathrm{indefinido}\quad (x_i^{(k)}=0)")
                elif porcentaje is None:
                    normas.append(prefijo + r"\mathrm{fuera\ de\ rango}")
                else:
                    normas.append(prefijo + rf"100\left|\frac{{{numero(nuevo)}-({numero(previo)})}}{{{numero(nuevo)}}}\right|"
                                  + rf"\simeq {numero(porcentaje)}\%")
        absolutos = [rf"|{numero(v)}|" for v in diferencias]
        normas.append(r"\|\Delta\mathbf{x}\|_\infty=\max\left\{"
                      + r",\;".join(absolutos) + r"\right\}\simeq " + numero(tabla[k]["error"]))
        cuadrados = "+".join(rf"\left({numero(v)}\right)^2" for v in diferencias)
        normas.append(r"\|\Delta\mathbf{x}\|_2=\sqrt{" + cuadrados
                      + r"}\simeq " + numero(tabla[k]["error2"]))
    errores = []
    for i, (fila, termino) in enumerate(zip(A, b)):
        productos = [rf"\left({numero(a)}\right)\left({numero(v)}\right)"
                     for a, v in zip(fila, x) if a]
        valor = sum(float(a) * v for a, v in zip(fila, x)) - float(termino)
        errores.append(valor)
        residuos.append(rf"r_{{{i+1}}}=" + ("+".join(productos) or "0")
                        + rf"-\left({numero(termino)}\right)\simeq {numero(valor)}")
    residuos.append(r"\|A\mathbf{x}-\mathbf{b}\|_\infty=\max\left\{"
                    + r",\;".join(rf"|{numero(v)}|" for v in errores)
                    + r"\right\}\simeq " + numero(tabla[k]["residuo"]) if tabla[k]["residuo"] is not None
                    else r"\|A\mathbf{x}-\mathbf{b}\|_\infty=\mathrm{no\ finito}")
    return {"k": k, "variables": variables, "normas": normas, "residuos": residuos}
