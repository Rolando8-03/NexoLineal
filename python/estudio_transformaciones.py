"""Estudia una regla entre espacios de dimensiones independientes."""

import re
from fractions import Fraction

from entrada_datos import validar_dimension
from espacios_lineales import (
    aplicar, base, bloque_ecuaciones, columnas, combinacion_latex, familia, ficha, grafica_vectores,
    lineal, mat, num, registrar_reduccion, resultado, suma_productos, trazo, vec,
)
from espacios_vectoriales_entrada import leer_familia_afin, leer_objeto
from expresiones_matrices import LIMITE_MATRIZ, leer_numero
from expresiones_vectores import normalizar_latex, separar_lista
from modulos.modulo_matrices import gauss_jordan_inversa, identidad, producto
from taller_transformaciones import (
    agregar_analisis, agregar_preimagen, comprobar_linealidad, evaluar_polinomio,
    leer_polinomio, matriz_en_bases, polinomio_latex, testigo_homogeneidad,
)


def texto_valido(texto, nombre):
    if not isinstance(texto, str) or len(texto) > 6400:
        raise ValueError(f"Revisa el tamaño de {nombre}.")
    return texto.strip()


def leer_regla(texto, n, m):
    texto = normalizar_latex(texto_valido(texto, "la regla")).strip()
    if "=" in texto:
        etiqueta, texto = texto.split("=", 1)
        if not re.fullmatch(r"t\s*\([^=]*\)", etiqueta.strip()):
            raise ValueError("Escribe las componentes de la regla o una igualdad que empiece con T(x).")
        texto = texto.strip()
    componentes = [linea.strip() for linea in texto.splitlines() if linea.strip()]
    if texto.startswith("(") and texto.endswith(")"):
        tupla = separar_lista(texto[1:-1])
        if len(tupla) > 1:
            componentes = tupla
    if len(componentes) != m:
        unidad = "componente" if m == 1 else "componentes"
        raise ValueError(f"El codominio ℝ^{m} requiere {m} {unidad} en T. Se ingresaron {len(componentes)}.")
    P = []
    for i, componente in enumerate(componentes, 1):
        fuente = componente.translate(str.maketrans("{}@%", "()**"))
        try:
            P.append(leer_polinomio(fuente, n))
        except ValueError as error:
            raise ValueError(f"Componente {i} de T. {error}") from None
    return P


def leer_tabla(texto, m, n):
    texto = texto_valido(texto, "la matriz estándar")
    entorno = re.fullmatch(r"\\begin\{([bp]matrix)\}(.*?)\\end\{\1\}", texto, re.S)
    if entorno:
        celdas = [fila.split("&") for fila in re.split(r"\\\\", entorno[2]) if fila.strip()]
    else:
        patron = r"[+-]?\s*\\(?:[dt])?frac\s*\{[^{}]+\}\s*\{[^{}]+\}|[^\s]+"
        celdas = [re.findall(patron, fila.strip()) for fila in texto.splitlines() if fila.strip()]
    if m is None:
        m = validar_dimension(len(celdas), "El número de filas de la matriz", maximo=LIMITE_MATRIZ)
    if len(celdas) != m or any(len(fila) != n for fila in celdas):
        raise ValueError(f"La matriz estándar de ℝ^{n} a ℝ^{m} debe tener {m} filas y {n} columnas.")
    A = []
    for i, fila in enumerate(celdas, 1):
        valores = []
        for j, valor in enumerate(fila, 1):
            try:
                valores.append(leer_numero(valor.strip()))
            except ValueError as error:
                raise ValueError(f"Matriz, fila {i}, columna {j}. {error}") from None
        A.append(valores)
    return A


def leer_lista(texto, n, nombre, cantidad=None):
    texto = texto_valido(texto, nombre)
    texto = texto.replace(r"\left", "").replace(r"\right", "").replace(r"\{", "{").replace(r"\}", "}")
    conjunto = texto.startswith("{") and texto.endswith("}")
    if conjunto:
        texto = texto[1:-1].strip()
    if not conjunto and re.fullmatch(r"\\begin\{([bp]matrix)\}.*\\end\{\1\}", texto, re.S):
        partes = [texto]
    else:
        partes = []
        for linea in texto.splitlines():
            linea = linea.strip().rstrip(",").strip()
            if not linea:
                continue
            fila = separar_lista(linea)
            partes.extend(fila if conjunto or all(x.startswith(("(", "[")) for x in fila) else [linea])
    if cantidad is not None and len(partes) != cantidad:
        raise ValueError(f"{nombre} requiere {cantidad} vectores. Se ingresaron {len(partes)}.")
    if cantidad is None and not 1 <= len(partes) <= 12:
        raise ValueError("Ingresa entre 1 y 12 vectores para evaluar.")
    return [leer_objeto(v, n, f"{nombre}, vector {i}") for i, v in enumerate(partes, 1)]


def leer_base(texto, n, nombre):
    if not texto_valido(texto, nombre):
        I = identidad(n)
        return I, I
    B = columnas(leer_lista(texto, n, nombre, cantidad=n))
    inversa = gauss_jordan_inversa(B)["inversa"]
    if inversa is None:
        raise ValueError(f"{nombre} requiere {n} vectores linealmente independientes.")
    return B, inversa


def preparar_regla(d, r, n, m, modo):
    definicion = d.get("definicion", "")
    if modo == "formula":
        P = leer_regla(definicion, n, m)
        A, criterio = comprobar_linealidad(P, n)
        r["resumen"].append(ficha("Regla simplificada", bloque_ecuaciones([
            rf"T(x)_{{{i}}}&={polinomio_latex(p)}" for i, p in enumerate(P, 1)])))
        return A, P, criterio
    if modo == "matriz":
        A = leer_tabla(definicion, m, n)
        nota = "La multiplicación por la matriz estándar define una transformación lineal."
    else:
        imagenes = columnas(leer_lista(definicion, m, "Imágenes de la base", cantidad=n))
        B, Bi = leer_base(d.get("base_imagenes", ""), n, "Base del dominio para definir T")
        A = producto(imagenes, Bi)
        r["procedimiento"].append(ficha("Imágenes como columnas", "B_0=" + mat(B), "Y=" + mat(imagenes),
            "A=YB_0^{-1}=" + mat(A), ayuda="Las imágenes dadas son las columnas de Y, en el orden de la base B₀."))
        r["comprobacion"].append(ficha("Imágenes recuperadas", "AB_0=" + mat(producto(A, B)) + "=Y"))
        nota = "Las imágenes de una base determinan una única transformación lineal."
    return A, None, ficha("Linealidad", r"T(\alpha u+\beta v)=\alpha T(u)+\beta T(v)", nota=nota)


def registrar_rref(r, reduccion, corte=None):
    if len(reduccion["pasos"]) <= 36:
        registrar_reduccion(r, reduccion, corte)
    else:
        r["procedimiento"].append(ficha("Reducción por filas", mat(reduccion["rref"], corte),
            nota=f"Forma final tras {len(reduccion['pasos'])} operaciones por fila."))


def graficas(r, lados):
    paneles = [{"titulo": titulo, **grafica_vectores(trazos, n)}
               for titulo, trazos, n in lados if n <= 3]
    if paneles:
        r["grafica"] = {"paneles": paneles}


def evaluar_lista(r, A, P, vectores, n, m, graficar, inversas):
    resultados = []
    for i, v in enumerate(vectores, 1):
        w = aplicar(A, v) if A is not None else [evaluar_polinomio(p, v) for p in P]
        resultados.append(w)
        r["solucion"].append(ficha(f"Imagen de v{i}", rf"v_{{{i}}}={vec(v)},\qquad T(v_{{{i}}})={vec(w)}"))
        if P is not None:
            r["procedimiento"].append(ficha(f"Sustitución en la regla para v{i}", *[
                rf"T(v_{{{i}}})_{{{j}}}=" + _sustituir(p,v) + "=" + num(y)
                for j,(p,y) in enumerate(zip(P,w),1)]))
        if A is not None:
            r["procedimiento"].append(ficha(f"Producto por filas para v{i}", *[
                rf"T(v_{{{i}}})_{{{j}}}={suma_productos(f, v)}={num(y)}"
                for j, (f, y) in enumerate(zip(A, w), 1)]))
        if inversas is not None:
            Bi, Ci = inversas
            r["solucion"].append(ficha(f"Coordenadas de v{i} y su imagen",
                rf"[v_{{{i}}}]_B={vec(aplicar(Bi, v))},\qquad [T(v_{{{i}}})]_C={vec(aplicar(Ci, w))}"))
    if len(vectores) > 1:
        distintos = list(dict.fromkeys(tuple(v) for v in resultados))
        r["solucion"].append(ficha("Imagen del conjunto", "T(S)=" + base(distintos)))
    if graficar:
        graficas(r, [
            (f"Dominio (dimensión {n})", [trazo(f"v{i}", [0]*n, v, tipo="vector") for i, v in enumerate(vectores, 1)], n),
            (f"Codominio (dimensión {m})", [trazo(f"T(v{i})", [0]*m, w, tipo="vector") for i, w in enumerate(resultados, 1)], m),
        ])


def evaluar_familia(r, A, conjunto, n, m, graficar):
    a, direcciones = leer_familia_afin(conjunto, n, False)
    direcciones = [v for v in direcciones if any(v)]
    b = aplicar(A, a)
    imagenes = [aplicar(A, v) for v in direcciones]
    r["resumen"].append(ficha("Conjunto en el dominio", familia(a, direcciones)))
    r["solucion"].append(ficha("Imagen de la familia paramétrica",
        familia(b, [w for w in imagenes if any(w)], "y"),
        ayuda="Se aplica T al punto base y a cada dirección. La linealidad permite combinar el punto imagen y las direcciones transformadas."))
    r["procedimiento"].append(ficha("Punto y direcciones transformadas", rf"T(a)=A{vec(a)}={vec(b)}",
        *[rf"T(d_{{{i}}})=A{vec(v)}={vec(w)}" for i, (v, w) in enumerate(zip(direcciones, imagenes), 1)]))
    if graficar:
        graficas(r, [
            ("Dominio · punto y direcciones", [trazo("Punto base", a, tipo="punto"), *[
                trazo(f"d{i}", a, [p+q for p, q in zip(a, v)], tipo="vector")
                for i, v in enumerate(direcciones, 1)]], n),
            ("Codominio · punto y direcciones", [trazo("Punto imagen", b, tipo="punto"), *[
                trazo(f"T(d{i})", b, [p+q for p, q in zip(b, w)], tipo="vector")
                for i, w in enumerate(imagenes, 1) if any(w)]], m),
        ])


def preimagen_general(A):
    """Reduce [A | I] pivotando solo en A para conservar el objetivo simbólico."""
    m, n = len(A), len(A[0])
    filas = [fila[:] + list(unidad) for fila, unidad in zip(A, identidad(m))]
    pivotes = []
    for j in range(n):
        i = len(pivotes)
        k = next((k for k in range(i, m) if filas[k][j]), None)
        if k is None:
            continue
        filas[i], filas[k] = filas[k], filas[i]
        pivote = filas[i][j]
        filas[i] = [x/pivote for x in filas[i]]
        for k, fila in enumerate(filas):
            if k != i and fila[j]:
                filas[k] = [x-fila[j]*y for x, y in zip(fila, filas[i])]
        pivotes.append(j)
    libres = [j for j in range(n) if j not in pivotes]
    objetivo = ["a","b"] if m == 2 else [rf"b_{{{j+1}}}" for j in range(m)]
    parametros = ["t"] if len(libres) == 1 else [rf"t_{{{j+1}}}" for j in range(len(libres))]
    def combinar(coef, nombres):
        terminos = []
        for c, nombre in zip(coef, nombres):
            if c:
                terminos.append(("-" if c < 0 else "+") + (num(abs(c)) if abs(c) != 1 else "") + nombre)
        return "".join(terminos).lstrip("+") or "0"
    variables = dict(zip(libres,parametros))
    for i, j in enumerate(pivotes):
        fila = filas[i]
        variables[j] = combinar(fila[n:] + [-fila[k] for k in libres], objetivo + parametros)
    condiciones = [combinar(f[n:], objetivo) + "=0" for f in filas[len(pivotes):]]
    return ficha("Preimagen general", "x=(" + ",".join(variables[j] for j in range(n)) + ")",
                 *condiciones, nota="El objetivo debe satisfacer las condiciones indicadas." if condiciones else "Existe preimagen para todo objetivo.")



def determinar_evaluacion(conjunto, n):
    """Distingue vectores concretos de una familia afín por sus componentes."""
    if not conjunto:
        return "ninguna"
    try:
        return leer_lista(conjunto, n, "Conjunto a evaluar")
    except ValueError as error:
        # Una familia paramétrica se escribe como una sola tupla.
        limpio = normalizar_latex(conjunto).strip()
        if "\n" in limpio or not limpio.startswith(("(", "[")):
            raise
        try:
            _, direcciones = leer_familia_afin(conjunto, n, False)
        except ValueError:
            raise error from None
        if direcciones:
            return "parametrica"
        raise

def inferir_entrada(d, n, m):
    texto = texto_valido(d.get("definicion", ""), "la regla")
    lineas = [l.strip() for l in texto.splitlines() if l.strip()]
    base_inline = ""
    entradas = []
    for l in lineas:
        base_dada = re.fullmatch(r"(?i)b(?:_?0)?\s*=\s*(.+)", l)
        if base_dada:
            if base_inline:
                raise ValueError("Solo se puede ingresar una base para definir T.")
            base_inline = base_dada[1]
        else:
            entradas.append(l)
    base_ingresada = d.get("base_imagenes", "").strip()
    if base_inline and base_ingresada:
        raise ValueError("La base para definir T está escrita dos veces.")
    base_ingresada = base_inline or base_ingresada
    texto = "\n".join(entradas)
    registros = []
    for l in entradas:
        igualdad = re.fullmatch(r"(?i)t\s*\((.+)\)\s*=\s*(.+)", l)
        if not igualdad:
            break
        argumento = normalizar_latex(igualdad[1]).strip()
        etiqueta = re.fullmatch(r"([ebv])_?\{?(\d+)\}?", argumento)
        if etiqueta:
            registros.append((etiqueta[1], int(etiqueta[2]), igualdad[2]))
            continue
        try:
            punto_base = leer_objeto(argumento, n, "Vector de la base")
        except ValueError:
            break
        registros.append(("tupla", punto_base, igualdad[2]))
    if registros:
        if len(registros) != len(entradas) or len(registros) != n:
            raise ValueError(f"Escribe las {n} imágenes de la base, una por línea.")
        tipo = registros[0][0]
        if any(t != tipo for t, _, _ in registros):
            raise ValueError("Usa la misma notación para identificar todos los vectores de la base.")
        if tipo == "tupla":
            if base_ingresada:
                raise ValueError("Las imágenes ya indican los vectores de la base.")
            base_ingresada = "\n".join("(" + ",".join(map(str,v)) + ")" for _, v, _ in registros)
        else:
            registros.sort(key=lambda registro: registro[1])
            if [j for _, j, _ in registros] != list(range(1,n+1)):
                raise ValueError(f"Las etiquetas de la base deben ser distintas e ir de 1 a {n}.")
            if tipo == "e" and base_ingresada:
                raise ValueError("Las etiquetas e₁, e₂, … identifican la base canónica. Usa b₁, b₂, … con una base dada.")
            if tipo != "e" and not base_ingresada:
                raise ValueError("Escribe los vectores de la base no canónica para usar las imágenes dadas.")
        imagenes = "\n".join(w for _, _, w in registros)
        return {**d, "definicion": imagenes, "base_imagenes": base_ingresada}, "imagenes"
    if base_ingresada or (len(entradas) == n and all(l.startswith(("(", "[")) for l in entradas)):
        if base_ingresada or all(_es_imagen(l, m) for l in entradas):
            return {**d, "definicion": texto, "base_imagenes": base_ingresada}, "imagenes"
    if texto.startswith((r"\begin{bmatrix}", r"\begin{pmatrix}")):
        return {**d, "definicion": texto}, "matriz"
    return {**d, "definicion": texto}, "formula"


def _es_imagen(texto, dimension):
    try:
        leer_objeto(texto, dimension, "Imagen")
    except ValueError:
        return False
    return True


def _sustituir(P, v):
    formula = polinomio_latex(P)
    def componente(m):
        return rf"\left({num(v[int(m[1])-1])}\right)"
    return re.sub(r"x_\{(\d+)\}", componente, formula)


def pruebas_de_linealidad(A, P, n):
    cero = [0]*n
    if A is None:
        origen = [evaluar_polinomio(p,cero) for p in P]
        u = cero if any(origen) else testigo_homogeneidad(P, n)
        doble = [2*x for x in u]
        T_u = [evaluar_polinomio(p,u) for p in P]
        T_doble = [evaluar_polinomio(p,doble) for p in P]
        dos_T = [2*x for x in T_u]
        return [
            ficha("Imagen del origen", r"T(\mathbf 0)=" + vec(origen),
                nota="Enviar el origen al origen es una condición necesaria de linealidad."),
            ficha("Aditividad con el mismo vector", "u=v=" + vec(u),
                r"T(u+v)=T" + vec(doble) + "=" + vec(T_doble),
                r"T(u)+T(v)=" + vec(T_u) + "+" + vec(T_u) + "=" + vec(dos_T),
                r"T(u+v)\ne T(u)+T(v)"),
            ficha("Homogeneidad con α = 2", r"\alpha=2,\quad u=" + vec(u),
                r"T(\alpha u)=" + vec(T_doble), r"\alpha T(u)=2" + vec(T_u) + "=" + vec(dos_T),
                r"T(\alpha u)\ne \alpha T(u)"),
        ]
    m = len(A)
    pruebas = [ficha("Imagen del origen", r"T(\mathbf 0)=" + vec(aplicar(A,cero)) + r"=\mathbf 0",
        nota="Enviar el origen al origen es una condición necesaria de linealidad.")]
    for i, fila in enumerate(A, 1):
        u = [rf"u_{{{j}}}" for j in range(1,n+1)]
        v = [rf"v_{{{j}}}" for j in range(1,n+1)]
        sufijo = "" if m == 1 else f"_{i}"
        pruebas.append(ficha("Aditividad · componente " + str(i),
            rf"T(u+v){sufijo}=" + combinacion_latex(fila,[rf"\left({a}+{b}\right)" for a,b in zip(u,v)]),
            rf"\phantom{{T(u+v){sufijo}}}=\left({combinacion_latex(fila,u)}\right)+\left({combinacion_latex(fila,v)}\right)",
            rf"\phantom{{T(u+v){sufijo}}}=T(u){sufijo}+T(v){sufijo}"))
        pruebas.append(ficha("Homogeneidad · componente " + str(i),
            rf"T(\alpha u){sufijo}=" + combinacion_latex(fila,[rf"\left(\alpha {a}\right)" for a in u]),
            rf"\phantom{{T(\alpha u){sufijo}}}=\alpha\left({combinacion_latex(fila,u)}\right)=\alpha T(u){sufijo}"))
    return pruebas


def agregar_composicion(r, A, segunda, m):
    es_regla = re.match(r"(?i)s\s*\(.*?\)\s*=", segunda, re.S)
    if es_regla:
        cuerpo = normalizar_latex(segunda[es_regla.end():]).strip()
        componentes = separar_lista(cuerpo[1:-1]) if cuerpo.startswith("(") and cuerpo.endswith(")") else []
        orden = len(componentes) if len(componentes) > 1 else len([l for l in cuerpo.splitlines() if l.strip()])
        salida = validar_dimension(orden, "La dimensión del codominio de S", maximo=LIMITE_MATRIZ)
        Q = leer_regla(cuerpo, m, salida)
        B, _ = comprobar_linealidad(Q, m)
    else:
        B = leer_tabla(segunda, None, m)
        Q = None
    if A is not None and B is not None:
        M = producto(B,A)
        r["solucion"].append(ficha("Composición", r"S\circ T:x\longmapsto " + mat(M) + "x"))
        r["procedimiento"].append(ficha("Producto de matrices de la composición",
            "BA=" + mat(B) + mat(A) + "=" + mat(M),
            ayuda="Primero se aplica T y luego S. Por eso la matriz de S aparece a la izquierda."))
        r["comprobacion"].append(ficha("Imágenes de la base por composición",
            "BAe_j=B(Ae_j)", *[rf"(S\circ T)(e_{{{j}}})={vec(aplicar(B, v))}"
                              for j, v in enumerate(zip(*A), 1)]))
        return
    T = [rf"\left(T(x)_{{{j}}}\right)" for j in range(1,m+1)]
    if Q is not None:
        componentes = [re.sub(r"x_\{(\d+)\}", lambda m: T[int(m[1])-1], polinomio_latex(p)) for p in Q]
    else:
        componentes = [combinacion_latex(f,T) for f in B]
    r["solucion"].append(ficha("Composición por sustitución",
        *[rf"(S\circ T)(x)_{{{i}}}=" + p for i,p in enumerate(componentes,1)],
        nota="Cada coordenada de entrada de S se sustituye por la coordenada correspondiente de T(x)."))


def interpretar_geometria(r, A, P, n, m, dibujar):
    origen = [0]*m
    rectilinea = A is not None or all(sum(e) <= 1 for p in P for e in p)
    if not rectilinea:
        r["geometria"] = [ficha("Interpretación geométrica",
            nota="La regla tiene términos no lineales. Las imágenes de los vectores evaluados representan casos particulares.")]
        if dibujar and n == 1 and m <= 3:
            puntos = []
            for k in range(-24,25):
                t = Fraction(k,8)
                w = [evaluar_polinomio(p,[t]) for p in P]
                puntos.append([t,*w] if m == 1 else w)
            curva = {"titulo": "Gráfica de la regla" if m == 1 else "Curva en el codominio",
                     **grafica_vectores([trazo("T", *puntos)], max(2,m))}
            if m == 1:
                curva["ejes"] = ["x", "T(x)"]
            r["grafica"] = {"paneles": [*r.get("grafica",{}).get("paneles",[]), curva]}
            r["geometria"].append(ficha("Curva de la regla",
                nota="La gráfica recorre el intervalo −3 ≤ x ≤ 3."))
        return
    if A is None:
        origen = [evaluar_polinomio(p,[0]*n) for p in P]
        C = [[evaluar_polinomio(p,e)-p.get((0,)*n,0) for e in identidad(n)] for p in P]
    else:
        C = A
    imagen = lineal(C, registrar=False)
    V = columnas(C)
    B = [V[j] for j in imagen["pivotes"]]
    rango = len(B)
    if A is not None and n == m and producto(A,A) == A:
        nota = "Es una proyección sobre su imagen en la dirección del núcleo."
        if all(A[i][j] == A[j][i] for i in range(n) for j in range(n)):
            nota = "Es una proyección ortogonal sobre su imagen."
        r["geometria"] = [ficha("Proyección", r"A^2=A", nota=nota)]
    else:
        r["geometria"] = []
    forma = {0:"Punto imagen", 1:"Recta imagen", 2:"Plano imagen"}.get(rango, "Espacio imagen")
    nota = (f"La imagen es una familia afín de dimensión {rango} que pasa por T(0)." if A is None
            else f"La imagen es un subespacio de dimensión {rango} que pasa por el origen.")
    if rango == m:
        nota += " La imagen ocupa todo el codominio."
    r["geometria"].append(ficha(forma, familia(origen,B,"y"), nota=nota))
    if not dibujar or m > 3:
        return

    def trasladar(*coeficientes):
        return [p + sum(c*v[j] for c,v in zip(coeficientes,B)) for j,p in enumerate(origen)]
    trazos = []
    if rango == 0:
        trazos.append(trazo("Imagen", origen, tipo="punto"))
    elif rango == 1:
        trazos.append(trazo("Recta imagen", trasladar(-2), trasladar(2)))
    elif rango == 2:
        puntos = [trasladar(a,b) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        trazos.append(trazo("Plano imagen", *puntos, tipo="plano") if m == 3 else
                     trazo("Región del plano imagen", *puntos, puntos[0], tipo="region"))
    else:
        trazos.extend(trazo(f"Dirección {j+1} de la imagen", origen, v, tipo="vector") for j,v in enumerate(B))
    paneles = r.get("grafica", {}).get("paneles", [])
    destino = next((panel for panel in paneles if panel["titulo"].startswith("Codominio")), None)
    datos = grafica_vectores(trazos,m)
    if destino:
        destino["trazos"].extend(datos["trazos"])
    else:
        paneles.append({"titulo": "Codominio · " + forma.lower(), **datos})
    r["grafica"] = {"paneles": paneles}


def estudiar(d):
    n = validar_dimension(d.get("dominio"), "La dimensión del dominio", maximo=LIMITE_MATRIZ)
    m = validar_dimension(d.get("codominio"), "La dimensión del codominio", maximo=LIMITE_MATRIZ)
    modo = d.get("modo_transformacion")
    if modo == "auto" or modo == "imagenes" and re.search(r"(?im)^\s*t\s*\(", d.get("definicion", "")):
        d, modo = inferir_entrada(d,n,m)
    evaluacion = d.get("evaluacion", "ninguna")
    if modo not in ("formula", "matriz", "imagenes") or evaluacion not in ("ninguna", "vectores", "parametrica", "auto"):
        raise ValueError("Elegí un modo de entrada y un tipo de evaluación disponibles.")
    r = resultado(ficha("Dominio y codominio", rf"T:\mathbb R^{{{n}}}\longrightarrow\mathbb R^{{{m}}}"))
    A, P, criterio = preparar_regla(d, r, n, m, modo)
    r["solucion"].append(criterio)
    r["linealidad"] = [*r["resumen"], *pruebas_de_linealidad(A,P,n), criterio]
    inversas = None
    preimagen = d.get("preimagen")
    bases = d.get("cambiar_bases") is True
    conjunto = texto_valido(d.get("conjunto", ""), "el conjunto a evaluar")
    segunda = texto_valido(d.get("segunda_transformacion", ""), "la matriz de S")
    lista = None
    if evaluacion == "auto":
        detectada = determinar_evaluacion(conjunto, n)
        if isinstance(detectada, list):
            evaluacion, lista = "vectores", detectada
        else:
            evaluacion = detectada
    if A is None:
        if bases or preimagen is not None or (evaluacion == "parametrica" and conjunto):
            r["solucion"].append(ficha("Opciones del estudio lineal",
                nota="El cambio de bases, la preimagen por reducción y el método matricial para familias requieren una matriz estándar de T."))
    else:
        r["solucion"].append(ficha("Matriz estándar de T", r"T(x)=Ax,\qquad A=" + mat(A),
            ayuda="La columna j es la imagen T(eⱼ) del j-ésimo vector de la base estándar."))
        r["procedimiento"].append(ficha("Imágenes de los vectores canónicos",
            *[rf"T(e_{{{j}}})=" + ("A" if P is None else "T") + vec(e) + "=" + vec(v)
              for j,(e,v) in enumerate(zip(identidad(n),columnas(A)),1)],
            nota="Cada imagen se coloca en su columna correspondiente de la matriz estándar."))
        if d.get("mostrar_analisis") is not False:
            reduccion = lineal(A)
            detalle = resultado()
            agregar_analisis(detalle, A, reduccion)
            nulo = reduccion["nulo"]
            registrar_rref(detalle, reduccion)
            r["analisis"] = [
                ficha("Sistema homogéneo del núcleo", "Ax=" + mat(A) + r"x=\mathbf 0"),
                *detalle["procedimiento"], ficha("Solución de Ax=0", familia([0]*n,nulo)),
                *detalle["solucion"],
                ficha("Biyectividad",
                    nota="Es biyectiva porque es inyectiva y sobreyectiva." if len(reduccion["pivotes"]) == n == m
                    else "No es biyectiva. Se necesitan inyectividad y sobreyectividad a la vez."),
                ficha("Columnas de la imagen", r"\text{Columnas pivote}:\ " +
                    (", ".join(str(j+1) for j in reduccion["pivotes"]) or r"\varnothing"),
                    nota="La base de la imagen se lee en las columnas originales de A."),
                *detalle["comprobacion"], preimagen_general(A),
            ]
        if preimagen is not None:
            b = leer_objeto(texto_valido(preimagen, "el vector objetivo"), m, "Vector objetivo b")
            reduccion = lineal(A, b)
            r["procedimiento"].append(ficha("Sistema de la preimagen", r"[A\mid b]=" + mat([
                fila + [q] for fila, q in zip(A, b)
            ], n)))
            registrar_rref(r, reduccion, n)
            agregar_preimagen(r, A, b, reduccion)
        if bases:
            B, Bi = leer_base(d.get("base_origen", ""), n, "Base de origen B")
            C, Ci = leer_base(d.get("base_destino", ""), m, "Base de destino C")
            r["resumen"].append(ficha("Bases elegidas", "B=" + mat(B), "C=" + mat(C)))
            matriz_en_bases(r, A, B, C, Ci)
            inversas = Bi, Ci
    if segunda:
        agregar_composicion(r,A,segunda,m)
    if evaluacion == "parametrica" and not conjunto:
        raise ValueError("Escribí la familia paramétrica que querés evaluar.")
    if conjunto:
        graficar = d.get("mostrar_grafica") is not False
        if evaluacion == "vectores":
            evaluar_lista(r, A, P, lista or leer_lista(conjunto, n, "Conjunto a evaluar"), n, m, graficar, inversas)
        elif evaluacion == "parametrica" and A is not None:
            evaluar_familia(r, A, conjunto, n, m, graficar)
    interpretar_geometria(r,A,P,n,m,d.get("mostrar_grafica") is not False)
    if d.get("mostrar_procedimiento") is False:
        r["procedimiento"].clear()
    return r
