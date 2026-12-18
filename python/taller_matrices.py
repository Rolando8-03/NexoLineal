"""Presenta operaciones, reducciones y verificaciones de matrices exactas."""

from formas_matriciales import analizar_forma
from operaciones_matrices import clasificar_matriz
from modulos.modulo_matrices import (
    elegir_desarrollo, expansion_cofactores, identidad, producto, reduccion_triangular,
    resumen_inversa, sarrus, verificar_propiedad, multiplicar_matrices,
    transpuesta, suma, resta, escalar, verificar_determinantes, comparar_suma_determinantes,
)
from espacios_lineales import (
    aplicar, base, columnas, ficha, filas, lineal, mat, num, numero,
    registrar_reduccion, resultado, suma_productos, vec, vector,
)

PROPIEDADES = {
    "A + B = B + A": ("B",), "(A + B) + C = A + (B + C)": ("B", "C"),
    "A + 0 = A": (), "c(A + B) = cA + cB": ("B", "c"),
    "(c + d)A = cA + dA": ("c", "d"), "c(dA) = (cd)A": ("c", "d"),
    "A(BC) = (AB)C": ("B", "C"), "A(B + C) = AB + AC": ("B", "C"),
    "(B + C)A = BA + CA": ("B", "C"), "c(AB) = (cA)B": ("B", "c"),
    "c(AB) = A(cB)": ("B", "c"), "I_m A = A": (), "A I_n = A": (),
    "(A^T)^T = A": (), "(A + B)^T = A^T + B^T": ("B",), "(cA)^T = cA^T": ("c",),
    "(AB)^T = B^T A^T": ("B",), "c(A^T + B^T) = (c(A + B))^T": ("B", "c"),
    "(A^-1)^-1 = A": (), "(AB)^-1 = B^-1 A^-1": ("B",),
    "(A^T)^-1 = (A^-1)^T": (), "A A^-1 = I": (), "A^-1 A = I": (),
    "det(A^T) = det(A)": (), "det(AB) = det(A)det(B)": ("B",),
    "det(A^-1) = 1/det(A)": (), "det(cA) = c^n det(A)": ("c",),
    "det(A triangular) = producto diagonal": (),
    "Intercambiar filas cambia el signo del determinante": ("i", "j"),
    "Reemplazar una fila conserva el determinante": ("i", "j", "c"),
    "Multiplicar una fila por c escala el determinante": ("i", "c"),
}


def entrada(A, B=None):
    r = resultado(ficha("Matriz A", "A=" + mat(A), rf"{len(A)}\times {len(A[0])}"))
    if B is not None:
        r["resumen"].append(ficha("Matriz B", "B=" + mat(B), rf"{len(B)}\times {len(B[0])}"))
    return r



def tipo_matriz(A):
    tipos = clasificar_matriz(A)
    etiquetas = {"cero": "nula", "identidad": "identidad", "diagonal": "diagonal",
                 "simetrica": "simétrica", "triangular_superior": "triangular superior",
                 "triangular_inferior": "triangular inferior"}
    forma = "Cuadrada" if tipos["cuadrada"] else "Rectangular"
    rasgos = [etiqueta for clave, etiqueta in etiquetas.items() if tipos[clave]]
    return ", ".join([forma, *rasgos])


def registrar_producto(r, pasos, simbolo="c"):
    for p in pasos:
        i, j = p["fila"] + 1, p["columna"] + 1
        a, b = ([t[k] for t in p["terminos"]] for k in ("a", "b"))
        r["procedimiento"].append(ficha(f"Entrada {simbolo}({i}, {j})",
            rf"{simbolo}_{{{i},{j}}}={suma_productos(a, b)}={num(p['resultado'])}",
            ayuda=f"Se multiplica la fila {i} de la primera matriz por la columna {j} de la segunda."))


def describir_entradas(op, X, Y, R):
    """Desarrolla cada entrada y divide las filas largas en fichas legibles."""
    x_es_matriz, y_es_matriz = isinstance(X, list), isinstance(Y, list)
    columnas_y = columnas(Y) if op == "producto" and x_es_matriz and y_es_matriz else None
    fichas = []
    for i, fila in enumerate(R):
        formulas = []
        for j, valor in enumerate(fila):
            if op == "transpuesta":
                paso = rf"a_{{{j+1},{i+1}}}={num(X[j][i])}"
            elif op in ("suma", "resta"):
                signo = "+" if op == "suma" else "-"
                paso = rf"\left({num(X[i][j])}\right){signo}\left({num(Y[i][j])}\right)={num(valor)}"
            elif columnas_y is not None:
                paso = suma_productos(X[i], columnas_y[j]) + "=" + num(valor)
            elif op == "division":
                paso = rf"\frac{{{num(X[i][j])}}}{{{num(Y)}}}={num(valor)}"
            else:
                M, c = (X,Y) if x_es_matriz else (Y,X)
                paso = rf"\left({num(c)}\right)\left({num(M[i][j])}\right)={num(valor)}"
            formulas.append(rf"r_{{{i+1},{j+1}}}=" + paso)
        for inicio in range(0,len(formulas),4):
            fichas.append(ficha(f"Entradas de la fila {i+1}", *formulas[inicio:inicio+4]))
    return fichas


def operaciones(d):
    A = filas(d.get("A"), "A")
    op = d["opcion"]
    if op == "propiedad":
        return propiedades(d, A)
    B = filas(d.get("B"), "B") if op in ("suma", "resta", "producto") or (
        op == "todo" and d.get("B", "").strip()) else None
    r = entrada(A, B)
    r["resumen"][0]["nota"] = tipo_matriz(A)

    if op in ("suma", "resta", "todo"):
        if B is not None and (len(A), len(A[0])) == (len(B), len(B[0])):
            for clave, signo, nombre, calcular in (("suma", "+", "Suma", suma), ("resta", "-", "Resta", resta)):
                if op in (clave, "todo"):
                    r["solucion"].append(ficha(nombre, rf"A{signo}B={mat(A)}{signo}{mat(B)}={mat(calcular(A, B))}",
                        ayuda="Se operan las entradas que ocupan la misma posición."))
            if op in ("suma", "todo"):
                r["comprobacion"].append(ficha("Transpuesta de la suma",
                    rf"(A+B)^T=A^T+B^T={mat(suma(transpuesta(A), transpuesta(B)))}"))
        elif op != "todo":
            raise ValueError("A y B deben tener las mismas dimensiones.")
    if op == "escalar" or (op == "todo" and d.get("c", "").strip()):
        c = numero(d["c"])
        r["solucion"].append(ficha("Producto por escalar", rf"cA=\left({num(c)}\right){mat(A)}={mat(escalar(A, c))}",
                                   ayuda="Multiplica cada entrada de A por c."))
    if op in ("producto", "todo") and B is not None:
        for X, Y, etiqueta in ((A, B, "AB"), (B, A, "BA")):
            if len(X[0]) == len(Y):
                C, pasos = multiplicar_matrices(X, Y)
                r["solucion"].append(ficha("Producto " + etiqueta, etiqueta + "=" + mat(C),
                                           rf"{len(C)}\times {len(C[0])}"))
                registrar_producto(r, pasos, "c" if etiqueta == "AB" else "d")
                if etiqueta == "AB":
                    r["comprobacion"].append(ficha("Transpuesta del producto",
                        rf"(AB)^T={mat(transpuesta(C))}=B^TA^T"))
            elif etiqueta == "AB" and op == "producto":
                raise ValueError("Para AB, la cantidad de columnas de A debe coincidir con las filas de B.")
    if op in ("transpuesta", "todo"):
        r["solucion"].append(ficha("Transpuesta", "A^T=" + mat(transpuesta(A)),
                                  ayuda="La entrada de la fila i y columna j pasa a la fila j y columna i."))
        r["comprobacion"].append(ficha("Doble transposición", "(A^T)^T=A=" + mat(A)))
    if op == "potencia" or (op == "todo" and len(A) == len(A[0])):
        texto = d.get("exponente", "2")
        if len(A) != len(A[0]):
            raise ValueError("La potencia requiere una matriz cuadrada.")
        if texto not in [str(i) for i in range(11)]:
            raise ValueError("El exponente debe ser un entero entre 0 y 10.")
        exponente = int(texto)
        potencia = identidad(len(A))
        for i in range(exponente):
            potencia = producto(potencia, A)
            if i >= 1:
                r["procedimiento"].append(ficha(f"Potencia {i+1}", rf"A^{{{i}}}A=A^{{{i+1}}}={mat(potencia)}"))
        r["solucion"].append(ficha("Potencia", rf"A^{{{exponente}}}={mat(potencia)}"))
    return r


def propiedades(d, A):
    clave = d.get("propiedad")
    if clave not in PROPIEDADES:
        raise ValueError("Elige una propiedad.")
    campos = PROPIEDADES[clave]
    B, C = [filas(d.get(k), k) if k in campos else None for k in ("B", "C")]
    c, esc = [numero(d.get(k)) if k in campos else 1 for k in ("c", "d")]
    indices = [numero(d.get(k)) if k in campos else 1 for k in ("i", "j")]
    if any(i != int(i) or not 1 <= i <= len(A) for i in indices):
        raise ValueError("Los índices de fila deben corresponder a filas de A.")
    i, j = map(int, indices)
    if "i" in campos and "j" not in campos and len(A) > 1:
        j = 2 if i == 1 else 1
    p = verificar_propiedad(clave, A, B, C, c, esc, i, j)
    r = entrada(A, B)
    if C is not None:
        r["resumen"].append(ficha("Matriz C", "C=" + mat(C)))
    if p["cumple"] is None:
        r["solucion"].append(ficha(clave, nota=p["mensaje"]))
        return r
    for k, nombre in (("izquierda", "Miembro izquierdo"), ("derecha", "Miembro derecho")):
        v = p[k]
        r["solucion"].append(ficha(nombre, mat(v) if isinstance(v, list) else num(v)))
    if p.get("matriz"):
        r["procedimiento"].append(ficha("Matriz después de la operación", mat(p["matriz"])))
    r["comprobacion"].append(ficha(clave, nota="Los dos miembros son iguales." if p["cumple"] else "Los dos miembros son diferentes."))
    return r


def reduccion(d):
    A = filas(d.get("A"), "A")
    op = d["opcion"]
    if op == "clasificar":
        forma = analizar_forma(A)
        criterios = (
            "Filas nulas al final", "Pivotes hacia la derecha", "Ceros bajo los pivotes",
            "Pivotes iguales a uno", "Ceros sobre los pivotes",
        )
        r = entrada(A)
        r["solucion"].append(ficha(forma["clasificacion"], mat(A)))
        r["procedimiento"].extend(ficha(criterio, nota="Sí." if cumple else "No.")
                                  for criterio, cumple in zip(criterios, forma["propiedades"]))
        return r
    r = entrada(A)
    r["resumen"][0]["nota"] = tipo_matriz(A)
    analizar_matriz(A, r, op)
    return r


def analizar_matriz(A, r, op="todo", simbolo="A", pasos=True):
    registrar = pasos and max(len(A), len(A[0])) <= 8
    a = lineal(A, registrar=registrar)
    if registrar:
        registrar_reduccion(r, a)
    pivotes = a["pivotes"]
    rango = len(pivotes)
    r["solucion"] += [ficha("Forma escalonada", mat(a["ref"])), ficha("Forma escalonada reducida", mat(a["rref"])),
                       ficha("Columnas pivote", ",\\quad ".join(str(j + 1) for j in pivotes) or r"\varnothing"),
                       ficha("Rango y nulidad", rf"\operatorname{{rango}}({simbolo})={rango},\quad \operatorname{{nul}}({simbolo})={len(a['nulo'])}")]
    if op == "reduccion":
        posiciones = set(enumerate(pivotes))
        for titulo, matriz in (("Posiciones pivote en la matriz original", A),
                               ("Posiciones pivote en la forma reducida", a["rref"])):
            marcada = [[r"\htmlClass{sis-pivote}{" + num(v) + "}" if (i, j) in posiciones else num(v)
                        for j, v in enumerate(fila)] for i, fila in enumerate(matriz)]
            r["solucion"].append(ficha(titulo, mat(marcada, simbolica=True),
                ayuda="Las posiciones se identifican en la forma reducida y se señalan también en la matriz original."))
    if op in ("fila", "todo"):
        filas_base = [mat([f]) for f in a["rref"] if any(f)]
        conjunto = r"\left\{" + r",\quad ".join(filas_base) + r"\right\}" if filas_base else r"\varnothing"
        r["solucion"].append(ficha("Base del espacio fila", conjunto,
                                   ayuda="Las filas no nulas de la forma reducida forman una base."))
    if op in ("columna", "todo"):
        V = columnas(A)
        relacion = "=" if rango == len(A) else r"\subsetneq "
        r["solucion"].append(ficha("Base del espacio columna", base([V[j] for j in pivotes]),
            rf"\operatorname{{Col}}({simbolo}){relacion}\mathbb R^{{{len(A)}}}",
            ayuda="Se toman de la matriz original las columnas en las posiciones pivote."))
    if op in ("nulo", "todo"):
        r["solucion"].append(ficha("Base del espacio nulo", base(a["nulo"]),
            nota="" if a["nulo"] else "El espacio nulo contiene solo el vector cero. Su base es vacía.",
            ayuda="Se resuelve el sistema homogéneo. Cada variable libre aporta un vector de la base."))
        for v in a["nulo"]:
            r["comprobacion"].append(ficha("Vector de la base nula", simbolo + vec(v) + "=" + vec(aplicar(A, v))))
    r["comprobacion"].append(ficha("Rango y nulidad", rf"{rango}+{len(a['nulo'])}={len(A[0])}"))
    return r


def mostrar_triangular(r, t, compacto=False, simbolo="A"):
    for paso in pasos_matriciales(r, t["pasos"], compacto):
        r["procedimiento"].append(ficha(paso["descripcion"], mat(paso["matriz"])))
    r["procedimiento"].append(ficha("Diagonal triangular", "U=" + mat(t["triangular"]),
        rf"\det({simbolo})=(-1)^{{{t['intercambios']}}}\left({num(t['producto_diagonal'])}\right)={num(t['determinante'])}"))


def determinante_inversa(d):
    A = filas(d.get("A"), "A")
    if len(A) != len(A[0]):
        raise ValueError("El determinante y la inversa requieren una matriz cuadrada.")
    r = entrada(A)
    op, metodo = d["opcion"], d.get("metodo")
    if op == "sistema":
        return resolver_con_matriz(d, A, r)
    if op == "propiedades":
        return propiedades_determinante(d, A)
    if op in ("determinante", "ambos"):
        desarrollar_determinante(A, r, d, metodo, todos=op == "ambos")
    if op in ("inversa", "ambos"):
        desarrollar_inversa(A, r, metodo)
    return r


def pasos_matriciales(r, pasos, compacto):
    if not compacto or len(pasos) <= 6:
        return pasos
    r["procedimiento"].append(ficha("Resumen de operaciones por fila",
        nota=f"Se muestran 6 de las {len(pasos)} operaciones. El cálculo usa todas."))
    return pasos[:3] + pasos[-3:]


def desarrollar_determinante(A, r, d, metodo, todos=False, compacto=False, simbolo="A"):
    t = reduccion_triangular(A, registrar=metodo in ("reduccion", "comparar") or todos)
    resultados = [t["determinante"]]
    if todos or metodo in ("reduccion", "comparar"):
        mostrar_triangular(r, t, compacto, simbolo)
    if metodo in ("cofactores", "comparar") or todos:
        seleccion = d.get("eje", "auto")
        if seleccion == "auto":
            elegida = elegir_desarrollo(A)
            eje, indice = elegida["eje"], elegida["indice"]
        else:
            orden = numero(d.get("indice"))
            if orden != int(orden) or not 1 <= orden <= len(A):
                raise ValueError("El número de fila o columna debe existir en A.")
            eje, indice = seleccion, int(orden)
        terminos = expansion_cofactores(A, eje, indice)
        for p in terminos:
            i, j = p["fila"], p["columna"]
            r["procedimiento"].append(ficha(f"Cofactor ({i}, {j})",
                rf"M_{{{i},{j}}}={mat(p['menor'])}", rf"C_{{{i},{j}}}=(-1)^{{{i}+{j}}}\left({num(p['det_menor'])}\right)={num(p['cofactor'])}"))
        coef, cofactores = ([p[k] for p in terminos] for k in ("elemento", "cofactor"))
        det = sum(p["termino"] for p in terminos)
        r["procedimiento"].append(ficha(f"Desarrollo por {eje} {indice}",
            rf"\det({simbolo})=" + suma_productos(coef, cofactores) + "=" + num(det)))
        resultados.append(det)
    if metodo == "sarrus" or ((todos or metodo == "comparar") and len(A) == 3):
        s = sarrus(A)
        r["procedimiento"].append(ficha("Regla de Sarrus", mat(s["arreglo"]),
            rf"\det({simbolo})=\left({num(s['suma_positivas'])}\right)-\left({num(s['suma_negativas'])}\right)={num(s['determinante'])}"))
        r["procedimiento"] += [ficha(f"Diagonal {i} ({p['sentido']})",
            r"\cdot ".join(rf"\left({num(v)}\right)" for v in p["factores"]) + "=" + num(p["producto"]))
            for i, p in enumerate(s["diagonales"], 1)]
        resultados.append(s["determinante"])
    valor = resultados[-1] if metodo in ("sarrus", "cofactores") and not todos else resultados[0]
    r["solucion"].append(ficha("Determinante", rf"\det({simbolo})=" + num(valor),
        nota="La matriz es invertible." if valor else "La matriz es singular."))
    condicion = r"\ne 0" if valor else "=0"
    r["solucion"].append(ficha("Independencia de las columnas",
        rf"\det({simbolo}){condicion}",
        nota="Las columnas son linealmente independientes." if valor else "Las columnas son linealmente dependientes."))
    if len(resultados) > 1:
        r["comprobacion"].append(ficha("Comparación de métodos", "=".join(num(v) for v in resultados),
            nota="Los métodos coinciden." if len(set(resultados)) == 1 else "Los métodos dieron valores diferentes."))
    return valor


def desarrollar_inversa(A, r, metodo, compacto=False, simbolo="A"):
    inversa_latex = simbolo + "^{-1}"
    comparar = metodo == "comparar"
    inv = resumen_inversa(A, "adjunta" if comparar or metodo == "adjunta" else "gauss")
    G = inv["gauss"]
    if metodo != "adjunta" or inv["inversa"] is None:
        r["procedimiento"].append(ficha("Matriz inicial", rf"[{simbolo}\mid I]=" + mat(G["inicial"], len(A))))
        r["procedimiento"] += [ficha(p["descripcion"], mat(p["matriz"], len(A))) for p in pasos_matriciales(r, G["pasos"], compacto)]
        r["procedimiento"].append(ficha("Reducción final", mat(G["reducida"], len(A))))
    if inv["inversa"] is None:
        r["solucion"].append(ficha("Inversa", rf"\det({simbolo})=0", nota="La matriz es singular y carece de inversa."))
        return None
    if "adjunta" in inv:
        for p in inv["detalle_cofactores"]:
            i, j = p["fila"], p["columna"]
            r["procedimiento"].append(ficha(f"Cofactor ({i}, {j})", rf"M_{{{i},{j}}}={mat(p['menor'])}",
                rf"C_{{{i},{j}}}=(-1)^{{{i}+{j}}}\left({num(p['det_menor'])}\right)={num(p['cofactor'])}"))
        r["procedimiento"] += [ficha("Cofactores y adjunta",
            "C=" + mat(inv["cofactores"]), rf"\operatorname{{adj}}({simbolo})=C^T=" + mat(inv["adjunta"])),
            ficha("Escalamiento", inversa_latex + rf"=\frac{{1}}{{\det({simbolo})}}\operatorname{{adj}}({simbolo})=" + num(inv["reciproco_determinante"]) + mat(inv["adjunta"]))]
    r["solucion"].append(ficha("Inversa", inversa_latex + "=" + mat(inv["inversa"])))
    r["comprobacion"] += [ficha("Producto a la derecha", simbolo + inversa_latex + "=" + mat(inv["producto"]) + "=I"),
                          ficha("Producto a la izquierda", inversa_latex + simbolo + "=" + mat(inv["producto_izquierdo"]) + "=I")]
    if comparar:
        r["comprobacion"].append(ficha("Comparación de las inversas",
            mat(G["inversa"]) + ("=" if inv["coinciden"] else r"\ne ") + mat(inv["inversa"])))
    return inv["inversa"]



def resolver_con_matriz(d, A, r):
    """Mantiene la resolución por determinantes o inversa con los métodos existentes."""
    from modulos.factorizacion import cramer, resolver_por_inversa

    b = vector(d.get("b"), "b", len(A))
    r["resumen"].append(ficha("Sistema matricial", r"Ax=b,\quad b=" + vec(b)))
    if d["metodo"] == "cramer":
        calculo = cramer(A, b)
        determinante = calculo["determinante"]
        r["procedimiento"].append(ficha("Determinante de A", r"\det(A)=" + num(determinante)))
        for i, (M, v, x) in enumerate(zip(calculo["matrices_cramer"], calculo["determinantes_cramer"],
                                         calculo["solucion"]), 1):
            r["procedimiento"].append(ficha(f"Columna sustituida {i}", rf"A_{{{i}}}={mat(M)}",
                rf"\det(A_{{{i}}})={num(v)},\quad x_{{{i}}}=\frac{{\det(A_{{{i}}})}}{{\det(A)}}={num(x)}",
                ayuda="Se sustituye la columna correspondiente a la variable por el vector b."))
    else:
        calculo = resolver_por_inversa(A, b)
        r["procedimiento"].append(ficha("Producto con la inversa",
            "x=A^{-1}b=" + mat(calculo["inversa"]) + vec(b)))
    r["solucion"].append(ficha("Solución única", "x=" + vec(calculo["solucion"])))
    r["comprobacion"].append(ficha("Sistema original",
        "Ax=" + mat(calculo["comprobacion"]) + "=b"))
    return r


def propiedades_determinante(d, A):
    B = filas(d.get("B"), "B")
    i, j = [numero(d.get(k)) for k in ("i", "j")]
    if i != int(i) or j != int(j):
        raise ValueError("Las posiciones deben ser números enteros.")
    propiedades = verificar_determinantes(A, B, int(i), int(j), numero(d.get("c")), d.get("eje_prop"))
    r = entrada(A, B)
    for p in propiedades:
        izq, der = p["izquierda"], p["derecha"]
        r["solucion"].append(ficha(p["nombre"], num(izq) + ("=" if p["cumple"] else r"\ne ") + num(der),
                                   *((mat(p["matriz"]),) if p.get("matriz") else ())))
    p = comparar_suma_determinantes(A, B)
    r["comprobacion"].append(ficha("Comparar la suma",
        r"\det(A+B)=" + num(p["izquierda"]), r"\det(A)+\det(B)=" + num(p["derecha"]),
        nota="El determinante de la suma puede diferir de la suma de los determinantes."))
    return r


def particion(texto, dimension):
    tokens = texto.split()
    if any(t not in "1 2 3 4 5 6".split() for t in tokens) or sum(map(int, tokens)) != dimension:
        raise ValueError(f"Los tamaños de los bloques deben ser positivos y sumar {dimension}.")
    partes, inicio = [], 0
    for t in map(int, tokens):
        partes.append(slice(inicio, inicio + t))
        inicio += t
    return partes


def bloque(A, f, c):
    return [fila[c] for fila in A[f]]


def formato_bloques(A, fs, cs):
    contenido = r" \\ \hline ".join(" & ".join(mat(bloque(A, f, c)) for c in cs) for f in fs)
    return r"\left[\begin{array}{" + "|".join("c" for _ in cs) + "}" + contenido + r"\end{array}\right]"


def bloques(d):
    A, B = [filas(d.get(k), k) for k in ("A", "B")]
    af, ac, bf, bc = [particion(d.get(k, ""), n) for k, n in
        zip(("af", "ac", "bf", "bc"), (len(A), len(A[0]), len(B), len(B[0])))]
    op = d["opcion"]
    r = resultado(ficha("Partición de A", "A=" + formato_bloques(A, af, ac)),
                  ficha("Partición de B", "B=" + formato_bloques(B, bf, bc)))
    operacion = {"producto": producto, "suma": suma, "resta": resta}[op]
    if op == "producto":
        if ac != bf:
            raise ValueError("Los tamaños de columnas por bloque de A deben coincidir con los tamaños de filas por bloque de B.")
        cs, simbolo = bc, r"\cdot"
    else:
        if af != bf or ac != bc:
            raise ValueError("Para sumar o restar, ambas matrices deben tener la misma partición de filas y columnas.")
        cs, simbolo = ac, "+" if op == "suma" else "-"
    C = []
    for i, f in enumerate(af):
        fila_de_bloques = []
        for j, c in enumerate(cs):
            if op == "producto":
                pares = [(bloque(A, f, a), bloque(B, b, c)) for a, b in zip(ac, bf)]
                expresion = "+".join(mat(a) + mat(b) for a, b in pares)
                parciales = [producto(a, b) for a, b in pares]
                R = parciales[0]
                for parcial in parciales[1:]:
                    R = suma(R, parcial)
                expresion += "=" + "+".join(mat(p) for p in parciales)
            else:
                a, b = bloque(A, f, c), bloque(B, f, c)
                expresion = mat(a) + simbolo + mat(b)
                R = operacion(a, b)
            fila_de_bloques.append(R)
            r["procedimiento"].append(ficha(f"Bloque ({i+1}, {j+1})",
                rf"C_{{{i+1},{j+1}}}={expresion}={mat(R)}"))
        C.extend([sum(filas, []) for filas in zip(*fila_de_bloques)])
    directo = operacion(A, B)
    r["solucion"].append(ficha("Matriz reconstruida", "C=" + formato_bloques(C, af, cs), "C=" + mat(C)))
    r["comprobacion"].append(ficha("Operación sin separar en bloques", f"A{simbolo}B={mat(directo)}",
        nota="Coincide con el cálculo por bloques." if directo == C else "El resultado por bloques difiere."))
    return r
