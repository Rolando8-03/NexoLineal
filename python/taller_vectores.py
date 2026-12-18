"""Operaciones, geometría y espacios generados en Rⁿ."""

from fractions import Fraction
from math import acos, degrees, sqrt

from entrada_datos import leer_ecuaciones_lineales
from formato_latex import ecuacion_latex
from relaciones_vectoriales import analizar_propiedades_matriz_vector
from vectores import escalar, sumar
from espacios_lineales import (
    aplicar, base, bloque_ecuaciones, columnas, combinacion_latex, cruz, dimension, familia, ficha, filas,
    grafica_vectores, lineal, mat, num, numero, producto_verificado, punto, raiz,
    registrar_reduccion, restar, resultado, suma_productos, trazo, vec, vector,
)


def operaciones(d):
    op = d["opcion"]
    u = vector(d.get("u"), "u")
    v = vector(d.get("v"), "v", len(u)) if op not in ("norma", "escalar") else None
    if op == "combinaciones":
        return combinaciones(u, v, d.get("coeficientes"))
    return desarrollar_operaciones(op, u, v, d.get("c"))


def combinaciones(u, v, texto):
    pares = filas(texto, "los pares de coeficientes")
    if len(pares[0]) != 2:
        raise ValueError("Escribe dos coeficientes c y d en cada línea.")
    cero = [0] * len(u)
    r = resultado(ficha("Vectores dados", "u=" + vec(u), "v=" + vec(v)))
    trazos = [trazo("u", cero, u, tipo="vector"), trazo("v", cero, v, tipo="vector")]
    for i, (c, d) in enumerate(pares, 1):
        w = [c * x + d * y for x, y in zip(u, v)]
        operacion = combinacion_latex((c, d), ("u", "v")) or "0"
        r["solucion"].append(ficha("Combinación " + str(i), operacion + "=" + vec(w)))
        r["procedimiento"].append(ficha("Operar componente a componente",
            *(rf"w_{{{j}}}=({num(c)})({num(x)})+({num(d)})({num(y)})={num(z)}"
              for j, (x, y, z) in enumerate(zip(u, v, w), 1))))
        trazos.append(trazo("Combinación " + str(i), cero, w, tipo="vector"))
    r["grafica"] = grafica_vectores(trazos, len(u))
    return r


def desarrollar_operaciones(op, u, v, c=None):
    n = len(u)
    cero = [0] * n
    r = resultado(ficha("Vector u", "u=" + vec(u)))
    trazos = [trazo("u", cero, u, tipo="vector")]
    if v is not None:
        r["resumen"].append(ficha("Vector v", "v=" + vec(v)))
        trazos.append(trazo("v", cero, v, tipo="vector"))
    normas = punto(u, u)
    if op == "norma":
        r["procedimiento"].append(ficha("Norma al cuadrado", r"\|u\|^2=" + suma_productos(u, u) + "=" + num(normas)))
        r["solucion"].append(ficha("Norma", r"\|u\|=" + raiz(normas)))
        if normas:
            r["solucion"].append(ficha("Vector unitario", r"\widehat u=\frac{" + vec(u) + "}{" + raiz(normas) + "}",
                                        ayuda="Divide cada componente por la norma de u."))
            r["comprobacion"].append(ficha("Norma unitaria",
                rf"\|\widehat u\|^2=\frac{{{num(normas)}}}{{{num(normas)}}}=1"))
        else:
            r["solucion"].append(ficha("Vector unitario", nota="El vector cero tiene norma cero y carece de dirección unitaria."))
    if op == "escalar":
        c = numero(c)
        w = [c * x for x in u]
        r["solucion"].append(ficha("Producto por escalar", rf"cu={num(c)}{vec(u)}={vec(w)}"))
        trazos.append(trazo("cu", cero, w, tipo="vector"))
    if op in ("suma", "resta", "todo"):
        for opcion, signo, titulo in [("suma", "+", "Suma"), ("resta", "-", "Resta")]:
            if op in (opcion, "todo"):
                w = [a + b if signo == "+" else a - b for a, b in zip(u, v)]
                r["solucion"].append(ficha(titulo, f"u{signo}v={vec(u)}{signo}{vec(v)}={vec(w)}",
                                            ayuda="Opera término a término con componentes de la misma posición."))
                trazos.append(trazo(f"u {signo} v", cero, w, tipo="vector"))
    if op in ("distancia", "todo"):
        w = restar(u, v)
        r["solucion"].append(ficha("Distancia", r"d(u,v)=\left\|" + vec(w) + r"\right\|=" + raiz(punto(w, w)),
                                    ayuda="La distancia es la norma de la diferencia."))
    if op in ("punto", "angulo", "proyeccion", "todo"):
        uv, v2 = punto(u, v), punto(v, v)
        r["procedimiento"].append(ficha("Producto punto", r"u\cdot v=" + suma_productos(u, v) + "=" + num(uv)))
        if op in ("punto", "todo"):
            r["solucion"].append(ficha("Producto punto", r"u\cdot v=" + num(uv)))
        if op in ("angulo", "todo"):
            if normas and v2:
                coseno = (-1 if uv < 0 else 1) * sqrt(float(uv**2 / (normas * v2)))
                angulo = degrees(acos(max(-1, min(1, coseno))))
                r["solucion"].append(ficha("Ángulo",
                    rf"\theta=\arccos\left(\frac{{{num(uv)}}}{{{raiz(normas)}\,{raiz(v2)}}}\right)\approx {angulo:.6g}^\circ"))
            elif op == "angulo":
                raise ValueError("El ángulo entre vectores requiere que ambos sean distintos de cero.")
            else:
                r["solucion"].append(ficha("Ángulo indefinido",
                    nota="Al menos un vector tiene módulo cero. La fórmula del coseno dividiría entre cero."))
        if op in ("proyeccion", "todo"):
            if v2:
                w = [uv / v2 * a for a in v]
                r["solucion"].append(ficha("Proyección de u sobre v",
                    rf"\operatorname{{proy}}_v u=\frac{{u\cdot v}}{{v\cdot v}}v={num(uv / v2)}{vec(v)}={vec(w)}"))
                r["comprobacion"].append(ficha("Residuo perpendicular",
                    rf"(u-\operatorname{{proy}}_v u)\cdot v={num(punto(restar(u, w), v))}"))
                trazos += [trazo("Proyección", cero, w, tipo="vector"), trazo("Residuo", w, u)]
            elif op == "proyeccion":
                raise ValueError("El vector de dirección v debe ser distinto de cero.")
            else:
                r["solucion"].append(ficha("Proyección de u sobre v",
                    nota="La dirección de v es indefinida porque v es el vector cero."))
    if op == "cruz" or (op == "todo" and n == 3):
        if n != 3:
            raise ValueError("El producto cruz de esta página requiere tres componentes por vector.")
        w = cruz(u, v)
        r["procedimiento"].append(ficha("Componentes del producto cruz",
            *[rf"w_{{{i + 1}}}=({num(u[i - 2])})({num(v[i - 1])})-({num(u[i - 1])})({num(v[i - 2])})={num(w[i])}" for i in range(3)]))
        r["solucion"] += [ficha("Producto cruz", r"u\times v=" + vec(w)),
                          ficha("Área del paralelogramo", raiz(punto(w, w)))]
        r["comprobacion"].append(ficha("Ortogonalidad", rf"w\cdot u={num(punto(w, u))},\quad w\cdot v={num(punto(w, v))}"))
        trazos.append(trazo("u × v", cero, w, tipo="vector"))
    r["grafica"] = grafica_vectores(trazos, n)
    return r


def geometria(d):
    opcion = d["opcion"]
    p = vector(d.get("p"), "P")
    n = len(p)
    if n not in (2, 3) or (opcion == "plano" and n != 3):
        raise ValueError("Usa dos o tres coordenadas para una recta y tres para un plano.")
    q = vector(d.get("q"), "Q", n)
    u = restar(q, p)
    if not any(u):
        raise ValueError("Los puntos P y Q deben ser distintos.")
    r = resultado(ficha("Puntos dados", rf"P={vec(p)},\quad Q={vec(q)}"))
    r["procedimiento"].append(ficha("Dirección", f"u=Q-P={vec(q)}-{vec(p)}={vec(u)}"))
    trazos = [trazo("P", p, tipo="punto"), trazo("Q", q, tipo="punto")]
    if opcion == "recta":
        r["solucion"] += [ficha("Forma vectorial", familia(p, [u])),
                          ficha("Forma paramétrica", bloque_ecuaciones(
                              [rf"x_{{{i}}}&={num(a)}+t\left({num(b)}\right)" for i, (a, b) in enumerate(zip(p, u), 1)]))]
        r["comprobacion"].append(ficha("Puntos en la recta", r"x(0)=P,\quad x(1)=Q"))
        trazos.append(trazo("Recta", *[[a + t * b for a, b in zip(p, u)] for t in (-2, 3)]))
    else:
        s = vector(d.get("punto_r"), "R", n)
        v = restar(s, p)
        w = cruz(u, v)
        if not any(w):
            raise ValueError("Los tres puntos son colineales. Elige tres puntos que definan un plano.")
        b = punto(w, p)
        r["resumen"].append(ficha("Tercer punto", "R=" + vec(s)))
        r["procedimiento"].append(ficha("Vector normal", rf"v=R-P={vec(v)},\qquad u\times v={vec(w)}"))
        r["solucion"] += [ficha("Forma vectorial", familia(p, [u, v])),
                          ficha("Ecuación cartesiana", ecuacion_latex(w, b))]
        r["comprobacion"].append(ficha("Puntos en el plano",
            rf"n\cdot P={num(punto(w,p))},\quad n\cdot Q={num(punto(w,q))},\quad n\cdot R={num(punto(w,s))}"))
        esquinas = [[a + t * j + k * l for a, j, l in zip(p, u, v)]
                    for t, k in [(-1, -1), (2, -1), (2, 2), (-1, 2)]]
        trazos += [trazo("R", s, tipo="punto"), trazo("Plano", *esquinas, tipo="plano")]
    r["grafica"] = grafica_vectores(trazos, n)
    return r


def generadores(d):
    if d["opcion"] == "parametro":
        return pertenencia_parametrica(d)
    if d["opcion"] == "polinomios":
        return independencia_polinomios(d)
    return _generadores(filas(d.get("vectores"), "los vectores"), d)


def _generadores(V, d, expresiones=None):
    n, k = len(V[0]), len(V)
    opcion = d["opcion"]
    buscar = opcion in ("combinacion", "todo") and bool(d.get("b", "").strip())
    if opcion == "combinacion" and not buscar:
        raise ValueError("Escribe el vector objetivo b.")
    b = vector(d["b"], "b", n) if buscar else None
    A = columnas(V)
    analisis = lineal(A, b)
    pivotes = analisis["pivotes"]
    r = resultado(ficha("Vectores como columnas", "A=" + mat(A),
                       ayuda="Cada vector ingresado se convierte en una columna de A."))
    if buscar:
        r["resumen"].append(ficha("Vector objetivo", "b=" + vec(b)))
    registrar_reduccion(r, analisis, k if buscar else None)
    r["procedimiento"].append(ficha("Forma escalonada", mat(analisis["ref"], k if buscar else None)))
    r["procedimiento"].append(ficha("Forma escalonada reducida", mat(analisis["rref"], k if buscar else None)))
    if buscar:
        a = analisis["particular"]
        r["solucion"].append(ficha("Combinación lineal", familia(a, analisis["nulo"], "c"),
            nota="b pertenece al espacio generado." if a is not None else "b queda fuera del espacio generado."))
        if a is not None:
            inicial = "+".join(rf"\left({num(c)}\right){vec(v)}" for c, v in zip(a, V))
            desarrollada = "+".join(vec([c * x for x in v]) for c, v in zip(a, V))
            r["comprobacion"].append(ficha("Sustitución de los coeficientes", inicial + "=" + desarrollada + "=" + vec(b),
                nota="Se muestra una combinación particular." if analisis["nulo"] else ""))
        else:
            fila = next(f for f in analisis["rref"] if not any(f[:-1]) and f[-1])
            r["comprobacion"].append(ficha("Fila contradictoria", f"0={num(fila[-1])}"))
    if opcion in ("independencia", "todo"):
        libres = analisis["nulo"]
        r["solucion"].append(ficha("Independencia", rf"\operatorname{{rango}}(A)={len(pivotes)},\quad k-r={k-len(pivotes)}",
            nota="Linealmente dependientes." if libres else "Linealmente independientes.",
            ayuda="Se usa el sistema homogéneo Ax=0. Una variable libre permite obtener una relación no trivial."))
        relacion = libres[0] if libres else [Fraction(0)] * k
        r["comprobacion"].append(ficha("Sistema homogéneo", "A" + vec(relacion) + "=" + vec(aplicar(A, relacion)),
                                      nota="Relación de dependencia." if libres else "Única solución: la trivial."))
        if libres and expresiones:
            terminos = [r"\left(" + p + r"\right)" for p in expresiones]
            r["comprobacion"].append(ficha("Relación entre los polinomios",
                combinacion_latex(relacion, terminos) + "=0"))
    if opcion in ("base", "todo"):
        r["solucion"].append(ficha("Espacio generado", r"\mathcal B=" + base([V[j] for j in pivotes]),
            rf"\dim(\operatorname{{span}})={len(pivotes)}",
            nota=f"Generan todo ℝ^{n}." if len(pivotes) == n else f"Generan un subespacio propio de ℝ^{n}.",
            ayuda="La base toma los vectores originales que corresponden a columnas pivote."))
    trazos = [trazo(f"v{i}", [0] * n, v, tipo="vector") for i, v in enumerate(V, 1)]
    if b is not None:
        trazos.append(trazo("b", [0] * n, b, tipo="vector"))
    r["grafica"] = grafica_vectores(trazos, n)
    return r


def pertenencia_parametrica(d):
    from taller_transformaciones import leer_polinomio

    V = filas(d.get("vectores"), "los vectores")
    texto = d.get("objetivo_h", "")
    objetivo = texto.lower().split() if isinstance(texto, str) else []
    if len(objetivo) != len(V[0]) or not any("h" in v for v in objetivo):
        raise ValueError("Escribe un vector objetivo de la misma dimensión con un parámetro h.")
    componentes = [leer_polinomio(v.replace("h", "x"), 1, grado=1) for v in objetivo]
    b = [p.get((0,), Fraction(0)) for p in componentes]
    coeficientes = [p.get((1,), Fraction(0)) for p in componentes]
    A = columnas(V)
    M = [f + [-u] for f, u in zip(A, coeficientes)]
    a = lineal(M, b)
    r = resultado(ficha("Pertenencia al espacio generado",
        r"[v_1\ \cdots\ v_m]s=b_0+h\,b_1", "b_0=" + vec(b), "b_1=" + vec(coeficientes)),
        ficha("Sistema aumentado", mat([f + [v] for f, v in zip(M, b)], len(M[0]))))
    registrar_reduccion(r, a, len(M[0]))
    x = a["particular"]
    if x is None:
        r["solucion"].append(ficha("Sin valores admisibles", r"h\in\varnothing"))
        return r
    if any(v[-1] for v in a["nulo"]):
        r["solucion"].append(ficha("Todo h es admisible", r"h\in\mathbb R"))
    else:
        r["solucion"].append(ficha("Único valor admisible", "h=" + num(x[-1])))
        r["comprobacion"].append(ficha("Reconstrucción del vector objetivo",
            mat(A) + vec(x[:-1]) + "=" + vec([u + x[-1] * v for u, v in zip(b, coeficientes)])))
    r["solucion"].append(ficha("Coeficientes de combinación y parámetro", familia(x, a["nulo"])))
    return r


def independencia_polinomios(d):
    from taller_transformaciones import leer_polinomio, polinomio_latex

    texto = d.get("polinomios")
    if not isinstance(texto, str) or len(texto) > 1800:
        raise ValueError("Revisa los polinomios.")
    p = [leer_polinomio(v, 1) for v in texto.splitlines() if v.strip()]
    if not 1 <= len(p) <= 6:
        raise ValueError("Escribe de uno a seis polinomios.")
    n = max((k[0] for P in p for k in P), default=0) + 1
    V = [[P.get((k,), Fraction(0)) for k in range(n)] for P in p]
    expresiones = [polinomio_latex(P).replace("x_{1}", "x") for P in p]
    monomios = ["1", "x", *(rf"x^{k}" for k in range(2, n))][:n]
    r = _generadores(V, {"opcion": "independencia"}, expresiones)
    r["resumen"].insert(0, ficha("Coordenadas en la base ordenada",
        r"\mathcal B=\left(" + ", ".join(monomios) + r"\right)",
        *(expr + r"\longmapsto " + vec(v) for expr, v in zip(expresiones, V))))
    return r


def subespacios(d):
    if d["opcion"] == "generadores":
        r = generadores({**d, "opcion": "base"})
        r["solucion"].insert(0, ficha("Subespacio generado", nota="El conjunto de todas las combinaciones lineales es un subespacio."))
        return r
    if d["opcion"] == "ecuaciones":
        n = dimension(d.get("dimension"), "La dimensión ambiente")
        A, b = leer_ecuaciones_lineales(d.get("ecuaciones", ""))
        if len(A[0]) > n:
            raise ValueError("Hay variables fuera de la dimensión ambiente elegida.")
        A = [fila + [Fraction(0)] * (n - len(fila)) for fila in A]
        r = resultado(ficha("Conjunto dado", bloque_ecuaciones([ecuacion_latex(a, v) for a, v in zip(A, b)])))
        analisis = lineal(A, b)
        registrar_reduccion(r, analisis, n)
        if any(b):
            r["solucion"].append(ficha("Criterio del vector cero", r"A0=0\ne b",
                nota="El conjunto carece del vector cero, por lo que queda fuera de los subespacios."))
        else:
            r["solucion"].append(ficha("Subespacio solución", r"\mathcal B=" + base(analisis["nulo"]),
                rf"\dim(W)={len(analisis['nulo'])}",
                nota="Las soluciones de un sistema homogéneo son cerradas bajo suma y multiplicación por escalares."))
            r["comprobacion"].append(ficha("Comprobación de la base",
                *producto_verificado(A, [0] * n, analisis["nulo"], b)))
            r["grafica"] = {"sistema": {"numero_variables": n, "A": [[str(v) for v in a] for a in A],
                "b": [str(v) for v in b], "solucion_particular": ["0"] * n,
                "direcciones": [[str(v) for v in a] for a in analisis["nulo"]],
                "tipo": "infinitas" if analisis["nulo"] else "unica"}} if n <= 3 else None
        return r

    V = filas(d.get("vectores"), "los vectores")
    r = resultado(ficha("Vectores de entrada", base(V)))
    ortogonales = []
    for i, v in enumerate(V, 1):
        coeficientes = [punto(v, u) / punto(u, u) for u in ortogonales]
        w = [a - sum(c * u[j] for c, u in zip(coeficientes, ortogonales)) for j, a in enumerate(v)]
        proyecciones = "".join(rf"-\left({num(c)}\right){vec(u)}" for c, u in zip(coeficientes, ortogonales))
        r["procedimiento"].append(ficha(f"Vector {i}", rf"w_{{{i}}}={vec(v)}{proyecciones}={vec(w)}",
            nota="" if any(w) else "Residuo cero. El vector ya está generado por los anteriores."))
        if any(w):
            ortogonales.append(w)
    r["solucion"].append(ficha("Base ortogonal", r"\mathcal B=" + base(ortogonales),
                               rf"\dim(W)={len(ortogonales)}"))
    if d["opcion"] == "ortonormal":
        unitarios = [rf"\frac{{{vec(w)}}}{{{raiz(punto(w,w))}}}" for w in ortogonales]
        r["solucion"].append(ficha("Base ortonormal",
            r"\mathcal U=\left\{" + r",\quad ".join(unitarios) + r"\right\}"))
    productos = [rf"w_{{{i+1}}}\cdot w_{{{j+1}}}={num(punto(u,v))}"
                 for i, u in enumerate(ortogonales) for j, v in enumerate(ortogonales) if i < j]
    r["comprobacion"].append(ficha("Ortogonalidad", *productos, nota="Dimensión inferior a dos." if not productos else ""))
    if d["opcion"] == "ortonormal":
        r["comprobacion"].append(ficha("Normas unitarias",
            *[rf"\|\widehat w_{{{i}}}\|^2=\frac{{{num(punto(w,w))}}}{{{num(punto(w,w))}}}=1"
              for i, w in enumerate(ortogonales, 1)], nota="El subespacio cero tiene base vacía." if not ortogonales else ""))
    n = len(V[0])
    if ortogonales:
        r["grafica"] = grafica_vectores([trazo(f"w{i}", [0]*n, w, tipo="vector")
                                         for i, w in enumerate(ortogonales, 1)], n)
    return r


def propiedades_ax(d):
    A = filas(d.get("A"), "A")
    u, v = [vector(d.get(k), k, len(A[0])) for k in ("u", "v")]
    c = numero(d.get("c"))
    datos = {"A": A, "u": u, "v": v, "c": c, "filas": len(A), "columnas": len(A[0])}
    calculo = analizar_propiedades_matriz_vector(datos)
    r = resultado(ficha("Matriz y vectores", rf"A={mat(A)},\quad u={vec(u)},\quad v={vec(v)},\quad c={num(c)}"))
    r["procedimiento"].append(ficha("Imágenes por separado", "Au=" + vec([Fraction(x) for x in calculo["Au"]]),
                                  "Av=" + vec([Fraction(x) for x in calculo["Av"]])))
    for p in calculo["propiedades"]:
        a, b = ([Fraction(x) for x in p[clave]] for clave in ("izquierda", "derecha"))
        r["solucion"].append(ficha(p["nombre"], vec(a) + "=" + vec(b),
                                   nota="Ambos miembros coinciden componente a componente."))
    return r


def tipo_vector(v):
    norma = punto(v, v)
    if not norma:
        return "Vector cero."
    if norma == 1:
        return "Vector unitario."
    return "Vector no nulo."


def propiedades_algebraicas(V, c, d):
    u, v, w = V
    cero = [0] * len(u)
    r = resultado(*[ficha(f"Vector {nombre}", f"{nombre}={vec(q)}", nota=tipo_vector(q))
                    for nombre, q in zip("uvw", V)],
                  ficha("Escalares", rf"c={num(c)},\quad d={num(d)}"))
    C, D = rf"\left({num(c)}\right)", rf"\left({num(d)}\right)"

    def componentes(operacion):
        return mat([[operacion(*[rf"\left({num(x)}\right)" for x in valores])]
                    for valores in zip(u, v, w)], simbolica=True)

    propiedades = [
        ("Conmutatividad", "u+v", "v+u",
         lambda a,b,_: f"{a}+{b}", lambda a,b,_: f"{b}+{a}", sumar(u,v), sumar(v,u)),
        ("Asociatividad", "(u+v)+w", "u+(v+w)",
         lambda a,b,g: f"({a}+{b})+{g}", lambda a,b,g: f"{a}+({b}+{g})",
         sumar(sumar(u,v),w), sumar(u,sumar(v,w))),
        ("Vector neutro", r"u+\mathbf 0", r"\mathbf 0+u",
         lambda a,*_: f"{a}+0", lambda a,*_: f"0+{a}", sumar(u,cero), sumar(cero,u)),
        ("Vector opuesto", "u+(-u)", "(-u)+u",
         lambda a,*_: f"{a}-{a}", lambda a,*_: f"-{a}+{a}", sumar(u,escalar(-1,u)), sumar(escalar(-1,u),u)),
        ("Distributividad sobre la suma de vectores", "c(u+v)", "cu+cv",
         lambda a,b,_: f"{C}({a}+{b})", lambda a,b,_: f"{C}{a}+{C}{b}",
         escalar(c,sumar(u,v)), sumar(escalar(c,u),escalar(c,v))),
        ("Distributividad sobre la suma de escalares", "(c+d)u", "cu+du",
         lambda a,*_: f"({C}+{D}){a}", lambda a,*_: f"{C}{a}+{D}{a}",
         escalar(c+d,u), sumar(escalar(c,u),escalar(d,u))),
        ("Compatibilidad de escalares", "c(du)", "(cd)u",
         lambda a,*_: f"{C}({D}{a})", lambda a,*_: f"({C}{D}){a}",
         escalar(c,escalar(d,u)), escalar(c*d,u)),
        ("Identidad escalar", "1u", "u",
         lambda a,*_: f"1{a}", lambda a,*_: a, escalar(1,u), u),
    ]
    for titulo, i, dch, izq, der, valor_i, valor_d in propiedades:
        formulas = [i + "=" + componentes(izq) + "=" + vec(valor_i),
                    dch + "=" + componentes(der) + "=" + vec(valor_d),
                    i + ("=" if valor_i == valor_d else r"\ne ") + dch]
        if titulo == "Vector neutro":
            formulas.append(i + "=" + dch + "=u")
        elif titulo == "Vector opuesto":
            formulas.append(i + "=" + dch + r"=\mathbf 0")
        r["resumen"].append(ficha(titulo, *formulas, nota="Se cumple componente a componente."))
    return r


def independencia(V):
    A = columnas(V)
    a = lineal(A)
    k = len(V)
    r = resultado(
        *[ficha(f"Vector v{i}", rf"v_{{{i}}}={vec(v)}", nota=tipo_vector(v)) for i, v in enumerate(V, 1)],
        ficha("Matriz de columnas", "A=" + mat(A)),
        ficha("Sistema homogéneo", r"A\lambda=\mathbf 0",
              mat(A) + mat([[f"\\lambda_{{{i}}}"] for i in range(1,k+1)], simbolica=True) + "=" + vec([0]*len(A))))
    registrar_reduccion(r, a)
    pivotes = ", ".join(str(j + 1) for j in a["pivotes"]) or r"\varnothing"
    r["resumen"].extend(r["procedimiento"])
    r["procedimiento"].clear()
    r["resumen"].append(ficha("Forma reducida y pivotes", r"\operatorname{rref}(A)=" + mat(a["rref"]),
        r"\text{Columnas pivote}:\ " + pivotes, rf"\operatorname{{rango}}(A)={len(a['pivotes'])}"))
    if not a["nulo"]:
        r["resumen"].append(ficha("Linealmente independientes", r"\lambda=\mathbf 0",
            nota="Hay un pivote por columna. El sistema homogéneo solo tiene la solución trivial."))
        return r
    relacion = a["nulo"][0]
    r["resumen"].append(ficha("Linealmente dependientes", familia([0]*k, a["nulo"], r"\lambda"),
        r"\lambda=" + vec(relacion) + r"\ne\mathbf 0",
        "+".join(rf"\left({num(c)}\right){vec(v)}" for c, v in zip(relacion, V))
        + "=" + vec(aplicar(A, relacion)) + r"=\mathbf 0",
        nota="Una variable libre puede fijarse en 1 para obtener la relación no trivial comprobada."))
    return r


def componentes_direccion(V):
    fichas = []
    for nombre, v in zip("uv", V):
        cuadrado = punto(v,v)
        norma = raiz(cuadrado)
        fichas.append(ficha(f"Componentes y módulo de {nombre}",
            f"{nombre}={vec(v)}", rf"\|{nombre}\|=\sqrt{{{suma_productos(v,v)}}}={norma}",
            f"-{nombre}={vec(escalar(-1,v))}", nota=tipo_vector(v)))
        if cuadrado:
            j = next(j for j, x in enumerate(v, 1) if x)
            fichas.append(ficha(f"Dirección y sentido de {nombre}",
                rf"\widehat{{{nombre}}}=\frac{{{vec(v)}}}{{{norma}}}",
                rf"\operatorname{{span}}\{{{nombre}\}}=\{{t{vec(v)}:t\in\mathbb R\}}",
                nota=f"En la recta de dirección, el sentido positivo se orienta hacia x{j} creciente. "
                     f"El vector tiene sentido {'positivo' if v[j-1] > 0 else 'negativo'} respecto a esa orientación."))
        else:
            fichas.append(ficha(f"Dirección y sentido de {nombre}", rf"\|{nombre}\|=0",
                nota="Dirección, sentido y unitario indefinidos. Normalizar exigiría dividir entre cero."))
    return fichas


def analisis_dos_vectores(u, v):
    n = len(u)
    r = desarrollar_operaciones("todo", u, v)
    r["componentes"] = componentes_direccion((u, v))
    vu, uu = punto(v,u), punto(u,u)
    r["solucion"].append(ficha("Proyección de v sobre u",
        *([rf"\operatorname{{proy}}_u v=\frac{{v\cdot u}}{{u\cdot u}}u={num(vu/uu)}{vec(u)}={vec(escalar(vu/uu,u))}"]
          if uu else []), nota="" if uu else "La dirección de u es indefinida porque u es el vector cero."))
    origen, suma = [0]*n, sumar(u,v)
    r["geometria"] = [
        ficha("Punto de aplicación y puntas", "O=" + vec(origen), "U=" + vec(u), "V=" + vec(v),
            nota="Los vectores libres se dibujan desde el origen por convención."),
        ficha("Longitudes y línea de acción",
            rf"|OU|={raiz(punto(u,u))},\quad |OV|={raiz(punto(v,v))}",
            *[rf"\ell_{{{nombre}}}:\ x=t{vec(q)},\quad t\in\mathbb R" for nombre,q in zip("uv",(u,v)) if any(q)],
            nota="El vector cero carece de línea de acción." if not all(map(any,(u,v))) else ""),
        ficha("Paralelogramo de la suma", "u+v=" + vec(suma),
            nota="La diagonal desde el origen representa la suma. El paralelogramo degenera si los vectores son colineales."),
    ]
    trazos = [trazo("Paralelogramo", origen, u, suma, v, origen, tipo="contorno")]
    for nombre, q in zip("uv", (u,v)):
        if any(q):
            trazos.append(trazo(f"Línea de acción de {nombre}", escalar(-1,q), escalar(2,q), tipo="contorno"))
        trazos.append(trazo(nombre, origen, q, tipo="vector"))
    trazos.extend([trazo("u + v", origen, suma, tipo="vector"), trazo("Origen", origen, tipo="punto")])
    if n > 3:
        for dibujo in trazos:
            dibujo["puntos"] = [p[:3] for p in dibujo["puntos"]]
        r["geometria"].append(ficha("Proyección sobre los ejes x₁, x₂ y x₃",
            nota=f"Se muestran las tres primeras coordenadas de ℝ^{n}. Los cálculos conservan todas las componentes."))
    r["grafica"] = grafica_vectores(trazos, min(n,3))
    return r
