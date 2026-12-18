"""Eliminación exacta por igualación, sustitución y reducción."""
from formato_latex import numero_latex as num


def termino(coeficiente, variable):
    signo = "-" if coeficiente < 0 else "+"
    magnitud = abs(coeficiente)
    return signo + (num(magnitud) if magnitud != 1 else "") + variable


def lado(constante, coeficientes, variables):
    partes = [num(constante)] if constante else []
    partes += [termino(c, v) for c, v in zip(coeficientes, variables) if c]
    return "".join(partes).lstrip("+") or "0"


def ecuacion(fila, variables):
    return lado(0, fila[:-1], variables) + "=" + num(fila[-1])


def despejar(fila, j):
    termino_independiente = fila[-1] / fila[j]
    coeficientes = [0 if k == j else -c / fila[j] for k, c in enumerate(fila[:-1])]
    return termino_independiente, coeficientes


def letra(indice):
    partes = []
    while indice:
        indice, resto = divmod(indice - 1, 26)
        partes.append(chr(65 + resto))
    return "".join(reversed(partes))


def reduccion_alineada(p, f, nueva, signo, nombre, variables):
    activas = [k for k in range(len(variables)) if p[k] or f[k]]
    alineacion = "r" * (2 + len(activas)) + "l"

    def renglon(fila, operador="", etiqueta=""):
        celdas = [operador]
        primero = True
        for k in activas:
            c = fila[k]
            texto = termino(c, variables[k]) if c else ""
            celdas.append(texto.lstrip("+") if primero else texto)
            primero = primero and not c
        if primero:
            celdas[-1] = "0"
        return "&".join([*celdas, "=" + num(fila[-1]), etiqueta])

    return (rf"\begin{{array}}{{{alineacion}}}" + renglon(p) + r"\\"
            + renglon(f, signo) + r"\\ \hline "
            + renglon(nueva, etiqueta=rf"\quad(\text{{Ecuación {nombre}}})") + r"\end{array}")


def resolver_ecuaciones(A, b, metodo, columnas_pivote):
    n = len(A[0])
    variables = list("xyz") if metodo == "reduccion" and n == 3 else [rf"x_{{{j+1}}}" for j in range(n)]
    filas = [(f"E_{{{i}}}", fila[:] + [v]) for i, (fila, v) in enumerate(zip(A, b), 1)]
    pasos, pivotes = [], []
    numero_ecuacion = 0

    def paso(titulo, *formulas, nota=""):
        pasos.append({"titulo": titulo, "formulas": formulas, "nota": nota})

    recorrido = reversed(columnas_pivote) if metodo == "reduccion" else columnas_pivote
    for j in recorrido:
        k = next((i for i, (_, f) in enumerate(filas) if f[j]), None)
        if k is None:
            continue
        etiqueta_p, p = filas.pop(k)
        variable = variables[j]
        constante, coef = despejar(p, j)
        despeje = lado(constante, coef, variables)
        pivotes.append((j, p))
        if metodo == "igualacion":
            despejes = [(etiqueta_p, constante, coef)]
            despejes += [(nombre, *despejar(f, j)) for nombre, f in filas if f[j]]
            paso("Despejes de la misma incógnita", *[
                nombre + r":\quad " + variable + "=" + lado(c, a, variables) for nombre, c, a in despejes
            ])
        elif metodo == "sustitucion":
            paso("Despeje en la primera ecuación utilizable", etiqueta_p + r":\quad " + ecuacion(p, variables),
                 variable + "=" + despeje)
        for i, (etiqueta_f, f) in enumerate(filas):
            if not f[j]:
                continue
            numero_ecuacion += 1
            nombre = letra(numero_ecuacion)
            if metodo == "igualacion":
                otra_constante, otros_coef = despejar(f, j)
                nueva = [a-c for a, c in zip(coef, otros_coef)] + [otra_constante-constante]
                paso("Igualar y simplificar",
                     despeje + "=" + lado(otra_constante, otros_coef, variables),
                     rf"\left({lado(0, coef, variables)}\right)-\left({lado(0, otros_coef, variables)}\right)"
                     + "=" + num(otra_constante) + r"-\left(" + num(constante) + r"\right)",
                     nombre + r":\quad " + ecuacion(nueva, variables))
            elif metodo == "sustitucion":
                resto = f[:-1].copy()
                resto[j] = 0
                factor = f[j]
                distribuidos = [factor * c for c in coef]
                nueva = [a + c for a, c in zip(resto, distribuidos)] + [f[-1] - factor * constante]
                paso("Sustituir el despeje",
                     etiqueta_f + r":\quad " + ecuacion(f, variables),
                     num(factor) + r"\left(" + despeje + r"\right)+\left(" + lado(0, resto, variables) + r"\right)=" + num(f[-1]),
                     lado(factor * constante, distribuidos, variables) + r"+\left(" + lado(0, resto, variables) + r"\right)=" + num(f[-1]),
                     nombre + r":\quad " + ecuacion(nueva, variables))
            else:
                razon = abs(f[j] / p[j])
                m, q = razon.numerator, razon.denominator
                signo = "+" if p[j] * f[j] < 0 else "-"
                primera, segunda = [m*v for v in p], [q*v for v in f]
                nueva = [a + (b if signo == "+" else -b) for a, b in zip(primera, segunda)]
                paso("Eliminar " + variable.replace("_", "").replace("{", "").replace("}", ""),
                     rf"{m}{etiqueta_p}\;{signo}\;{q}{etiqueta_f}",
                     reduccion_alineada(primera, segunda, nueva, signo, nombre, variables))
            filas[i] = (nombre, nueva)
        if filas:
            paso("Sistema reducido", r"\begin{cases}" + r"\\".join(
                nombre + r":\quad " + ecuacion(f, variables) for nombre, f in filas) + r"\end{cases}")

    for _, f in filas:
        if f[-1]:
            paso("Contradicción", "0=" + num(f[-1]),
                 nota="Esta igualdad es imposible. El sistema es incompatible.")
        else:
            paso("Ecuación redundante", "0=0", nota="La identidad se cumple para cualquier valor y no impone otra condición.")
    if any(f[-1] for _, f in filas):
        return pasos

    libres = set(range(n)) - {j for j, _ in pivotes}
    valores = {j: [0] + [int(k == j) for k in range(n)] for j in sorted(libres)}
    for j in sorted(libres):
        paso("Incógnita libre", variables[j] + r"\in\mathbb R")
    for j, p in reversed(pivotes):
        v = [p[-1]] + [0] * n
        sustituciones = []
        for k, previa in valores.items():
            if p[k]:
                sustituciones.append(termino(p[k], r"\left(" + lado(previa[0], previa[1:], variables) + r"\right)"))
                v = [a-p[k]*z for a, z in zip(v, previa)]
        valores[j] = [a/p[j] for a in v]
        ver = termino(p[j], variables[j]).lstrip("+") + "".join(sustituciones) + "=" + num(p[-1])
        paso("Recuperar la incógnita", ver, variables[j] + "=" + lado(valores[j][0], valores[j][1:], variables))

    for i, (f, termino_independiente) in enumerate(zip(A, b), 1):
        sustituidas = [termino(c, r"\left(" + lado(valores[j][0], valores[j][1:], variables) + r"\right)")
                       for j, c in enumerate(f) if c]
        simplificada = [sum(c * valores[j][k] for j, c in enumerate(f)) for k in range(n + 1)]
        paso(f"Comprobar la ecuación {i}", ("".join(sustituidas).lstrip("+") or "0")
             + "=" + num(termino_independiente) + r"\quad\Longrightarrow\quad "
             + lado(simplificada[0], simplificada[1:], variables) + "=" + num(termino_independiente))
    return pasos
