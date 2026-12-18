"""Analiza conjuntos definidos por generadores, ecuaciones o parámetros."""

from itertools import combinations, product
from operator import eq, ge, gt, le, lt
import re
from fractions import Fraction

from entrada_datos import validar_dimension
from expresiones_vectores import evaluar_expresion, leer_componentes, normalizar_latex, separar_lista, valor_latex
from espacios_lineales import (
    aplicar, bloque_ecuaciones, columnas, combinacion_latex, ficha, grafica_vectores, lineal,
    base, cruz, num, numero, punto, raiz, restar, mat, registrar_reduccion, resultado, trazo, vec,
)
from formato_latex import ecuacion_latex
from taller_vectores import (geometria, propiedades_ax, propiedades_algebraicas,
                             independencia, analisis_dos_vectores)
from taller_transformaciones import evaluar_polinomio, leer_polinomio, polinomio_latex


def _escalares(texto):
    valores = [evaluar_expresion(c, {})[0] for c in leer_componentes(texto)]
    if any(not isinstance(x, Fraction) for x in valores):
        raise ValueError("Usa componentes racionales.")
    return valores


def _fuente_polinomio(texto):
    return texto.translate(str.maketrans("{}@%", "()**"))


def _polinomio(texto, n):
    p = leer_polinomio(_fuente_polinomio(normalizar_latex(texto)), 1, grado=n-1)
    return [p.get((i,), Fraction(0)) for i in range(n)]


def leer_objeto(texto, n, nombre, polinomios=False):
    try:
        v = _polinomio(texto, n) if polinomios else _escalares(texto)
    except ValueError as e:
        raise ValueError(f"{nombre}: {e}") from None
    if len(v) != n:
        raise ValueError(f"{nombre} requiere {n} componentes y tiene {len(v)}.")
    return v


def vectores_del_ejercicio(d):
    entradas = d.get("vectores")
    operacion = d["grupo"]
    cantidades = {"propiedades_algebraicas": 3, "analisis_vectores": 2}
    cantidad = cantidades.get(operacion)
    if (not isinstance(entradas, list) or not 1 <= len(entradas) <= 12
            or cantidad is not None and len(entradas) != cantidad):
        raise ValueError("Revisa la cantidad de vectores.")
    medida = len(leer_componentes(entradas[0])) if operacion == "propiedades_algebraicas" else d.get("dimension")
    n = validar_dimension(medida, "La dimensión común", maximo=32)
    V = [leer_objeto(v, n, f"Vector v{i}") for i, v in enumerate(entradas, 1)]
    if operacion == "propiedades_algebraicas":
        return propiedades_algebraicas(V, numero(d.get("c", "")), numero(d.get("d", "")))
    if operacion == "independencia":
        return independencia(V)
    return analisis_dos_vectores(*V)


def _formato_polinomio(v):
    return polinomio_latex({(i,): c for i, c in enumerate(v) if c}).replace(r"x_{1}", "x")


def _familia_latex(vectores, formato):
    return r"\left\{" + r",\;".join(formato(v) for v in vectores) + r"\right\}"


def _conjunto_generador(texto, n, polinomios):
    limpio = normalizar_latex(texto).strip().replace(r"\{", "{").replace(r"\}", "}")
    if limpio.startswith("{") and limpio.endswith("}"):
        limpio = limpio[1:-1]
    partes = [s for linea in limpio.splitlines() if linea.strip() for s in separar_lista(linea)]
    if not 1 <= len(partes) <= 12:
        raise ValueError("Ingresa de 1 a 12 generadores, uno por línea o separados por comas dentro de un conjunto.")
    return [leer_objeto(p, n, f"Generador {i}", polinomios) for i, p in enumerate(partes, 1)]


def nombres_espacio(texto, n, polinomios):
    texto = normalizar_latex(texto).strip()
    nombres = texto.split() if texto else (
        [f"a{j}" for j in range(n)] if polinomios else list("xyz")[:n] if n <= 3 else [f"x{j+1}" for j in range(n)])
    if len(nombres) != n or len(set(nombres)) != n or any(
            not re.fullmatch(r"[a-z][a-z0-9]*", v) for v in nombres):
        raise ValueError(f"Escribe {n} variables distintas separadas por espacios, o deja los nombres por defecto.")
    return nombres


def variable_latex(nombre):
    coincidencia = re.fullmatch(r"([a-z])(\d+)", nombre)
    if coincidencia:
        return rf"{coincidencia[1]}_{{{coincidencia[2]}}}"
    return nombre if len(nombre) == 1 else rf"\mathrm{{{nombre}}}"


def _restricciones(texto, nombres, polinomios, con_nombres):
    texto = normalizar_latex(texto).replace(r"\leq", "<=").replace(r"\geq", ">=")
    texto = texto.replace(r"\le", "<=").replace(r"\ge", ">=").replace("≤", "<=").replace("≥", ">=")
    texto = _fuente_polinomio(texto)
    if polinomios or con_nombres:
        traduccion = dict(zip(nombres, (f"x{j+1}" for j in range(len(nombres)))))
        patron = r"\d+(?:\.\d*)?(?:e[+-]?\d+)?|\.\d+(?:e[+-]?\d+)?|[a-z][a-z0-9]*"
        def nombrar(m):
            if m[0][0].isdigit() or m[0].startswith("."):
                return m[0]
            if m[0] in traduccion:
                return traduccion[m[0]]
            if all(v in traduccion for v in m[0]):
                return "*".join(traduccion[v] for v in m[0])
            raise ValueError(f"La variable {m[0]} no está declarada.")
        texto = re.sub(patron, nombrar, texto)
    lineas = [l for l in texto.splitlines() if l.strip()]
    if not 1 <= len(lineas) <= 16:
        raise ValueError("Escribe de 1 a 16 condiciones, una por línea.")
    condiciones = []
    for i, linea in enumerate(lineas, 1):
        partes = re.split(r"\s*(<=|>=|<|>|=)\s*", linea)
        if len(partes) != 3 or not all(partes):
            raise ValueError(f"La condición {i} requiere una igualdad o desigualdad.")
        try:
            izq, der = (leer_polinomio(l, len(nombres)) for l in (partes[0], partes[2]))
        except ValueError as error:
            raise ValueError(f"Condición {i}. {error}") from None
        P = {e: c for e in izq.keys() | der.keys() if (c := izq.get(e,0) - der.get(e,0))}
        condiciones.append((P, partes[1]))
    return condiciones


def _simplificar_cuadrados(condiciones, n):
    equivalentes = []
    hubo_cambio = False
    for P, op in condiciones:
        cuadrados = (op == "=" and P and
            (all(c > 0 for c in P.values()) or all(c < 0 for c in P.values())) and
            all(sum(k != 0 for k in e) == 1 and sum(e) % 2 == 0 for e in P))
        if cuadrados:
            indices = sorted({next(j for j, k in enumerate(e) if k) for e in P})
            equivalentes.extend(({tuple(int(i == j) for i in range(n)): Fraction(1)}, "=") for j in indices)
            hubo_cambio = True
        else:
            equivalentes.append((P,op))
    return equivalentes, hubo_cambio


def _coeficientes(condiciones, n):
    cero = (0,) * n
    monomios = [tuple(int(i == j) for i in range(n)) for j in range(n)]
    A = [[P.get(m, Fraction(0)) for m in monomios] for P, _ in condiciones]
    b = [-P.get(cero, Fraction(0)) for P, _ in condiciones]
    return A, b


def _linea_restriccion(formula, nombres):
    return re.sub(r"x_\{(\d+)\}", lambda m: variable_latex(nombres[int(m[1])-1]), formula)


def _pertenece_condiciones(condiciones, v):
    comparar = {"=": eq, "<": lt, ">": gt, "<=": le, ">=": ge}
    return all(comparar[op](evaluar_polinomio(P,v),0) for P, op in condiciones)


def _evaluar_condiciones(condiciones, v):
    operadores = {"<=": r"\le", ">=": r"\ge", "=": "=", "<": "<", ">": ">"}
    return r",\quad ".join(num(evaluar_polinomio(P,v)) + op_latex + "0"
                           for P, op in condiciones for op_latex in [operadores[op]])


def _contraejemplos(condiciones, n):
    escalares = [0, 1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)]
    if n <= 3:
        candidatos = product(escalares, repeat=n)
    else:
        candidatos = ((0,)*j + (k,) + (0,)*(n-j-1) for j in range(n) for k in escalares)
    validos = []
    suma = escalar = None
    for u in candidatos:
        if not _pertenece_condiciones(condiciones, u):
            continue
        if escalar is None:
            for c in (0, -1, 2, Fraction(1, 2)):
                v = [c*x for x in u]
                if not _pertenece_condiciones(condiciones, v):
                    escalar = (u, c, v)
                    break
        if suma is None:
            for v in (u, *validos):
                w = [a+b for a,b in zip(u,v)]
                if not _pertenece_condiciones(condiciones, w):
                    suma = (u, v, w)
                    break
        if suma and escalar:
            break
        if len(validos) < 32:
            validos.append(u)
    return suma, escalar


def _estudiar_restricciones(r, condiciones, n, formato, cero, W):
    contiene_cero = _pertenece_condiciones(condiciones, cero)
    r["comprobacion"].append(ficha("2. Elemento cero", _evaluar_condiciones(condiciones,cero),
        nota="El elemento cero pertenece a W." if contiene_cero else "El elemento cero incumple al menos una condición."))
    suma, escalar = _contraejemplos(condiciones, n)
    grados = [{sum(e) for e in P} for P, _ in condiciones]
    homogeneas = all(op == "=" and len(g) <= 1 and 0 not in g for g, (_, op) in zip(grados, condiciones))
    for titulo, testigo in [("3. Cierre bajo suma", suma), ("4. Cierre bajo escalares", escalar)]:
        if testigo is None:
            if titulo.startswith("4.") and homogeneas:
                r["comprobacion"].append(ficha(titulo,
                    r"P_i(\alpha u)=\alpha^{d_i}P_i(u)=0",
                    nota="Cada ecuación es homogénea de grado positivo o se cumple para todos los puntos."))
            else:
                r["comprobacion"].append(ficha(titulo,
                    nota="La búsqueda de contraejemplos racionales no determina este cierre."))
            continue
        u, v, w = testigo
        operacion = r"u+v=" + formato(u) + "+" + formato(v) if titulo.startswith("3.") else (
            rf"\alpha u=\left({num(v)}\right){formato(u)}")
        r["comprobacion"].append(ficha(titulo, "u=" + formato(u) + r"\in W",
            *([r"v=" + formato(v) + r"\in W"] if titulo.startswith("3.") else [r"\alpha=" + num(v)]),
            _evaluar_condiciones(condiciones,u),
            *([_evaluar_condiciones(condiciones,v)] if titulo.startswith("3.") else []),
            operacion + "=" + formato(w) + r"\notin W", _evaluar_condiciones(condiciones,w),
            nota="El resultado incumple al menos una de las condiciones."))
    if not contiene_cero or suma or escalar:
        r["solucion"].append(ficha("Contraejemplo de subespacio",
            nota="W no es un subespacio. Basta que falle uno de los criterios comprobados."))
    else:
        r["solucion"].append(ficha("Clasificación sin determinar",
            nota="Las condiciones no son un sistema de igualdades lineales. Este evaluador comprueba pertenencia y busca contraejemplos exactos en puntos racionales."))
    if W is not None:
        r["solucion"].append(ficha("Pertenencia", formato(W) + (r"\in W" if _pertenece_condiciones(condiciones,W) else r"\notin W")))
    return r


def _criterios_lineales(r, A, b, offset, es_subespacio, formato):
    m, n = len(A), len(A[0])
    cero = [Fraction(0)] * n
    condiciones_en_cero = [
        rf"L_{{{i}}}(0)=" + combinacion_latex(fila, [r"\left(0\right)"] * n) + "=0"
        for i, fila in enumerate(A, 1)
    ]
    r["comprobacion"].append(ficha("2. Elemento cero", "A" + vec(cero) + "=" + vec([0]*m) +
        ("=" if es_subespacio else r"\ne ") + vec(b), *condiciones_en_cero,
        nota="El cero satisface todas las ecuaciones." if es_subespacio else "El cero incumple el sistema."))
    if not es_subespacio:
        doble = [2*x for x in offset]
        r["comprobacion"] += [
            ficha("3. Cierre bajo suma", "u=v=" + formato(offset) + r"\in W",
                "u+v=" + formato(doble) + r",\quad A(u+v)=" + vec(aplicar(A,doble)) + r"\ne " + vec(b)),
            ficha("4. Cierre bajo escalares", r"\alpha=0,\quad \alpha u=" + formato(cero) + r"\notin W"),
        ]
        return
    suma, escala = [], []
    for i, fila in enumerate(A, 1):
        suma.append(rf"L_{{{i}}}(u+v)=" + combinacion_latex(fila, [rf"(u_{{{j}}}+v_{{{j}}})" for j in range(1,n+1)])
                    + rf"=L_{{{i}}}(u)+L_{{{i}}}(v)=0+0=0")
        escala.append(rf"L_{{{i}}}(\alpha u)=" + combinacion_latex(fila, [rf"\alpha u_{{{j}}}" for j in range(1,n+1)])
                      + rf"=\alpha L_{{{i}}}(u)=\alpha(0)=0")
    r["comprobacion"] += [
        ficha("3. Cierre bajo suma", *suma, nota="Si u y v pertenecen a W, satisfacen cada ecuación Lᵢ=0."),
        ficha("4. Cierre bajo escalares", *escala, nota="La igualdad se conserva para cualquier escalar real α."),
    ]


def _criterios_generadores(r, offset, es_subespacio, formato):
    if es_subespacio:
        r["comprobacion"] += [
            ficha("2. Elemento cero", r"\mathbf 0=B\mathbf 0", nota="Todos los coeficientes pueden ser cero."),
            ficha("3. Cierre bajo suma", r"u=B\lambda,\quad v=B\mu,\quad u+v=B(\lambda+\mu)\in W",
                nota="Las columnas de B son generadores del conjunto."),
            ficha("4. Cierre bajo escalares", r"u=B\lambda,\quad\alpha u=B(\alpha\lambda)\in W"),
        ]
    else:
        r["comprobacion"] += [
            ficha("2. Elemento cero", r"\mathbf 0\notin W", nota="El sistema para representar el cero en la familia afín es incompatible."),
            ficha("3. Cierre bajo suma", "u=v=" + formato(offset) + r"\in W", "u+v=" + formato([2*x for x in offset]) + r"\notin W",
                nota="Si el doble perteneciera, al restar el punto base se obtendría el propio punto base como dirección."),
            ficha("4. Cierre bajo escalares", r"\alpha=0,\quad \alpha u=\mathbf 0\notin W"),
        ]


def _independencia_base(B, nombres_libres):
    if not B:
        return ficha("Independencia de la base", nota="La familia vacía es linealmente independiente y genera el subespacio cero.")
    lambda_vector = mat([[rf"\lambda_{{{i}}}"] for i in range(1,len(B)+1)], simbolica=True)
    if nombres_libres:
        detalle = [rf"\text{{Componente }}{nombre}:\quad \lambda_{{{j}}}=0"
                   for j,nombre in enumerate(nombres_libres,1)]
    else:
        reducida = lineal(columnas(B), registrar=False)["rref"]
        detalle = [r"\operatorname{rref}(B)=" + mat(reducida), r"\lambda=\mathbf 0"]
    return ficha("Independencia de la base", mat(columnas(B)) + lambda_vector + r"=\mathbf 0",
        *detalle, nota="La combinación nula solo tiene coeficientes cero.")


def leer_familia_afin(texto, n, polinomios):
    partes = [normalizar_latex(texto)] if polinomios else leer_componentes(texto)
    if not polinomios and len(partes) != n:
        raise ValueError(f"La forma paramétrica debe tener {n} componentes.")
    patron = re.compile(r"\d+(?:\.\d*)?(?:e[+-]?\d+)?|\.\d+(?:e[+-]?\d+)?|[a-z]+\d*")
    variables = dict.fromkeys(t for p in partes for t in patron.findall(p) if t[0].isalpha())
    if polinomios:
        variables.pop("x", None)
    if len(variables) > 12:
        raise ValueError("Usa hasta 12 parámetros.")
    indices = {v: i + 1 + int(polinomios) for i, v in enumerate(variables)}
    if polinomios:
        indices["x"] = 1
    k = max(1, len(indices))
    constantes = [Fraction(0)] * n
    direcciones = [[Fraction(0)] * n for _ in variables]
    for i, parte in enumerate(partes):
        fuente = patron.sub(lambda m: f"x{indices[m[0]]}" if m[0] in indices else m[0], parte)
        p = leer_polinomio(_fuente_polinomio(fuente), k, grado=n if polinomios else 1,
                           lineal_desde=int(polinomios))
        for m, c in p.items():
            exponente, parametros = (m[0], m[1:]) if polinomios else (i, m)
            if exponente >= n or sum(parametros) > 1:
                raise ValueError("Usa una definición lineal en los parámetros y respeta el grado del espacio.")
            if any(parametros):
                direcciones[parametros.index(1)][exponente] = c
            else:
                constantes[exponente] = c
    return constantes, direcciones


def analizar_vectores(datos):
    familias = {}
    fichas = []
    for nombre, v in datos.items():
        if not isinstance(v, list):
            continue
        familias.setdefault(len(v), []).append((nombre, v))
        norma = raiz(punto(v, v))
        formulas = [rf"\|{nombre}\|={norma}"]
        if any(v):
            formulas.append(rf"\widehat{{{nombre}}}=\frac{{{vec(v)}}}{{{norma}}}")
        fichas.append(ficha(f"Norma y dirección de {nombre}", *formulas,
                            nota="" if any(v) else "La dirección unitaria del vector cero es indefinida."))
    for n, grupo in familias.items():
        for (a, u), (b, v) in combinations(grupo, 2):
            uv, uu, vv = punto(u, v), punto(u, u), punto(v, v)
            dif = restar(u, v)
            formulas = [rf"{a}\cdot {b}={num(uv)}", rf"d({a},{b})={raiz(punto(dif,dif))}"]
            notas = []
            if uu and vv:
                formulas.append(rf"\theta=\arccos\left(\frac{{{num(uv)}}}{{{raiz(uu)}\,{raiz(vv)}}}\right)")
            else:
                notas.append("El ángulo es indefinido porque uno de los vectores es cero.")
            if vv:
                formulas.append(rf"\operatorname{{proy}}_{{{b}}}{a}={vec([uv*x/vv for x in v])}")
            else:
                notas.append("La proyección mediante una dirección nula es indefinida.")
            if n == 3:
                w = cruz(u, v)
                formulas.extend([rf"{a}\times {b}={vec(w)}", rf"\mathrm{{Área}}={raiz(punto(w,w))}"])
            fichas.append(ficha(f"{a} y {b}", *formulas, nota=" ".join(notas)))
        V = [v for _, v in grupo]
        pivotes = lineal(columnas(V))["pivotes"]
        fichas.append(ficha(f"Familia en ℝ^{n}", rf"\operatorname{{rango}}={len(pivotes)}",
            r"\mathcal B=" + base([V[i] for i in pivotes]), rf"\dim(\operatorname{{span}})={len(pivotes)}",
            nota="Linealmente independientes." if len(pivotes) == len(V) else "Linealmente dependientes."))
    return fichas


def expresion(d):
    vectores, escalares = d.get("vectores"), d.get("escalares")
    if not isinstance(vectores, list) or not 1 <= len(vectores) <= 12 or not isinstance(escalares, list) or len(escalares) > 12:
        raise ValueError("Ingresa de 1 a 12 vectores y hasta 12 escalares.")
    entrada = d.get("expresion")
    usados = set(re.findall(r"[vc]\d+", normalizar_latex(entrada)))
    datos = {}
    for i, item in enumerate(vectores, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Revisa el vector v{i}.")
        if not str(item.get("valor") or "").strip() and f"v{i}" not in usados:
            continue
        n = validar_dimension(item.get("dimension"), f"La dimensión de v{i}", maximo=32)
        datos[f"v{i}"] = leer_objeto(item.get("valor"), n, f"Vector v{i}")
    for i, s in enumerate(escalares, 1):
        if f"c{i}" not in usados:
            continue
        if not str(s or "").strip():
            raise ValueError(f"Completa el escalar c{i} usado en la expresión.")
        valor, _, _ = evaluar_expresion(s, {})
        if not isinstance(valor, Fraction):
            raise ValueError(f"El escalar c{i} debe ser racional.")
        datos[f"c{i}"] = valor
    especial = re.fullmatch(r"\s*(recta|plano|ax)\s*\(([^()]*)\)\s*", normalizar_latex(entrada))
    if especial:
        nombre, argumentos = especial.groups()
        claves = [k.strip() for k in argumentos.split(",")]
        firmas = {"recta": "vv", "plano": "vvv", "ax": "avvc"}
        firma = firmas[nombre]
        if len(claves) != len(firma) or any(
                (k != "a" if tipo == "a" else not re.fullmatch(tipo + r"\d+", k))
                for k, tipo in zip(claves, firma)):
            raise ValueError(f"Usa {nombre} con " + {"recta": "dos vectores.", "plano": "tres vectores.",
                             "ax": "una matriz A, dos vectores y un escalar."}[nombre])
        valores = []
        for k in claves:
            if k == "a":
                valores.append(d.get("A", ""))
            elif k not in datos:
                raise ValueError(f"Define el {'vector' if k[0] == 'v' else 'escalar'} {k}.")
            elif isinstance(datos[k], list):
                valores.append(" ".join(map(str, datos[k])))
            else:
                valores.append(str(datos[k]))
        if nombre == "ax":
            r = propiedades_ax(dict(zip(("A", "u", "v", "c"), valores)))
        else:
            r = geometria({"opcion": nombre, **dict(zip(("p", "q", "punto_r"), valores))})
        r["analisis"] = analizar_vectores(datos)
        return _seleccionar(r, d)
    valor, pasos, final = evaluar_expresion(entrada, datos)
    def etiqueta(k):
        return rf"{k[0]}_{{{k[1:]}}}"
    vista = re.sub(r"([vc])_?(\d+)", r"\1_{\2}", entrada)
    r = resultado(ficha("Expresión", vista),
                  *[ficha(k, etiqueta(k) + "=" + valor_latex(v)) for k, v in datos.items()])
    r["procedimiento"] = pasos
    r["solucion"].append(ficha("Resultado de la expresión", "R" + final))
    r["analisis"] = analizar_vectores(datos)
    n = len(valor) if isinstance(valor, list) else next((len(v) for v in datos.values() if isinstance(v, list)), 4)
    if n <= 3:
        trazos = [trazo(k, [0]*n, v, tipo="vector") for k, v in datos.items()
                  if isinstance(v, list) and len(v) == n]
        if isinstance(valor, list):
            trazos.append(trazo("Resultado", [0]*n, valor, tipo="vector"))
        r["grafica"] = grafica_vectores(trazos, n)
    return _seleccionar(r, d)


def _seleccionar(resultado, opciones):
    if opciones.get("procedimiento") is False:
        resultado["procedimiento"] = []
    if opciones.get("comprobacion") is False:
        resultado["comprobacion"] = []
    if opciones.get("grafica") is False:
        resultado.pop("grafica", None)
    return resultado


def espacio(d):
    polinomios = d.get("ambiente") == "polinomios"
    n = validar_dimension(d.get("dimension_espacio"), "El grado" if polinomios else "La dimensión",
                          minimo=0 if polinomios else 1, maximo=12 if polinomios else 32) + int(polinomios)
    formato = _formato_polinomio if polinomios else vec
    opcion, definicion = d["opcion"], d.get("definicion")
    variables = d.get("variables", "")
    if polinomios:
        definicion = re.sub(r"(?im)^\s*[fpg]_?\d*\s*\(x\)\s*=\s*", "", definicion)
    else:
        limpio = definicion.replace(r"\left", "").replace(r"\right", "").replace(r"\{", "{").replace(r"\}", "}")
        conjunto = re.fullmatch(r"\s*(?:[a-zA-Z]\w*\s*=\s*)?\{\s*\(([^()]*)\)\s*[:|]\s*(.+)\}\s*", limpio, re.S)
        if conjunto:
            nombres_conjunto = conjunto[1].replace(",", " ")
            if variables.strip() and normalizar_latex(variables).split() != normalizar_latex(nombres_conjunto).split():
                raise ValueError("Las variables del formulario y del conjunto deben coincidir en el mismo orden.")
            variables = nombres_conjunto
            definicion = conjunto[2].strip()
    nombres = nombres_espacio(variables, n, polinomios)
    etiquetas = [variable_latex(v) for v in nombres]
    ambient = rf"\mathbb P_{{{n-1}}}" if polinomios else rf"\mathbb R^{{{n}}}"
    inclusion = ficha("1. Espacio ambiente", r"W\subseteq " + ambient,
        nota="Se representan polinomios de grado acotado por sus coeficientes en 1, x, …, xᵏ. El evaluador admite suma y escalares reales componente a componente, generadores, familias afines y restricciones sobre los coeficientes."
        if polinomios else f"Cada elemento se representa con {n} coordenadas reales.")
    if opcion == "auto":
        texto = normalizar_latex(definicion)
        opcion = "ecuaciones" if re.search(r"[=<>≤≥]|\\(?:le|ge)", texto) else "parametros" if re.search(r"\bt\d*|(?<=\d)t\d*", texto) else "generadores"
    cero = [Fraction(0)] * n
    objetivo = d.get("objetivo", "").strip()
    W = leer_objeto(objetivo, n, "Elemento de prueba", polinomios) if objetivo else None
    offset = cero
    nombres_libres = []
    if opcion == "ecuaciones":
        condiciones = _restricciones(definicion, nombres, polinomios, bool(variables.strip()))
        equivalentes, cuadrados = _simplificar_cuadrados(condiciones, n)
        operadores = {"<=": r"\le ", ">=": r"\ge ", "=": "=", "<": "<", ">": ">"}
        originales = [_linea_restriccion(polinomio_latex(P), nombres) + operadores[op] + "0" for P,op in condiciones]
        r = resultado(inclusion, ficha("Sistema que define el conjunto", bloque_ecuaciones(originales)))
        lineales = all(op == "=" and all(sum(e) <= 1 for e in P) for P, op in equivalentes)
        if not lineales:
            return _seleccionar(_estudiar_restricciones(r, condiciones, n, formato, cero, W), d)
        A, b = _coeficientes(equivalentes, n)
        if cuadrados:
            ecuaciones = [_linea_restriccion(ecuacion_latex(a,c), nombres) for a,c in zip(A,b)]
            r["resumen"].append(ficha("Sistema lineal equivalente", bloque_ecuaciones(ecuaciones),
                nota="En una suma de potencias pares con coeficientes del mismo signo, la suma es cero si cada término es cero."))
        reduccion = lineal(A, b)
        if reduccion["particular"] is None:
            r["solucion"].append(ficha("Conjunto vacío", r"W=\varnothing", nota="Las ecuaciones son incompatibles."))
            r["comprobacion"] += [
                ficha("2. Elemento cero", r"\mathbf 0\notin W", nota="El sistema incompatible no tiene elementos."),
                ficha("3. Cierre bajo suma", nota="No hay pares de elementos en el conjunto vacío."),
                ficha("4. Cierre bajo escalares", nota="No hay un elemento al cual aplicar un escalar."),
                ficha("Fila contradictoria", mat(reduccion["rref"], n)),
            ]
            registrar_reduccion(r, reduccion, n)
            return _seleccionar(r, d)
        offset, V = reduccion["particular"], reduccion["nulo"]
        B = V
        if W is not None:
            pertenece = aplicar(A, W) == b
            r["comprobacion"].append(ficha("Sustitución del elemento",
                f"A{vec(W)}={vec(aplicar(A, W))}" + ("=" if pertenece else r"\ne ") + vec(b)))
        es_subespacio = not any(b)
        nombres_libres = [etiqueta for j,etiqueta in enumerate(etiquetas) if j not in reduccion["pivotes"]]
        _criterios_lineales(r, A, b, offset, es_subespacio, formato)
        if es_subespacio:
            r["comprobacion"].append(ficha("Comprobación de la base", *[f"A{vec(v)}={vec(aplicar(A, v))}" for v in B],
                                        nota="Todos los vectores de la base satisfacen el sistema homogéneo."))
        registrar_reduccion(r, reduccion, n)
    else:
        if opcion == "parametros":
            offset, V = leer_familia_afin(definicion, n, polinomios)
        else:
            V = _conjunto_generador(definicion, n, polinomios)
        A = columnas(V or [cero])
        reduccion = lineal(A)
        B = [V[j] for j in reduccion["pivotes"]]
        es_subespacio = not any(offset) or lineal(A, [-x for x in offset])["particular"] is not None
        r = resultado(ficha("Generadores" if opcion == "generadores" else "Punto y direcciones",
                            _familia_latex(V, formato) if opcion == "generadores" else
                            formato(offset) + r"+\operatorname{span}" + _familia_latex(V, formato)), inclusion)
        _criterios_generadores(r, offset, es_subespacio, formato)
        if W is not None:
            dW = [w-x for w, x in zip(W, offset)]
            membresia = lineal(A, dW)
            pertenece = membresia["particular"] is not None
            if pertenece:
                pesos = membresia["particular"]
                r["comprobacion"].append(ficha("Comprobación de pertenencia",
                    f"{vec(offset)}+A{vec(pesos)}={vec(W)}"))
            else:
                r["comprobacion"].append(ficha("Sistema de pertenencia incompatible", mat(membresia["rref"], len(A[0]))))
        if len(A) * len(A[0]) <= 192:
            registrar_reduccion(r, reduccion)
        else:
            r["procedimiento"].append(ficha("Forma escalonada reducida", mat(reduccion["rref"])))
    punto_base = cero if es_subespacio else offset
    parametros = nombres_libres or [rf"t_{{{i}}}" for i in range(1,len(B)+1)]
    nombre = "p(x)" if polinomios else "(" + ",".join(etiquetas) + ")"
    terminos = [rf"{p}\left({formato(v)}\right)" if polinomios else p + formato(v)
                for p,v in zip(parametros,B)]
    if any(punto_base) or not terminos:
        terminos.insert(0, formato(punto_base))
    r["solucion"].append(ficha("Parametrización", nombre + "=" + "+".join(terminos),
        nota="Los parámetros pueden tomar cualquier valor real." if B else "El conjunto tiene un solo elemento."))
    r["solucion"] += [
        ficha("Subespacio vectorial", "W\\" + ("leq " if es_subespacio else "nleq ") + ambient,
              nota="El conjunto contiene el cero y es cerrado bajo combinaciones lineales." if es_subespacio else
                   "El conjunto es afín y carece del elemento cero."),
        ficha("Conjunto generador" if es_subespacio else "Generadores del espacio de direcciones",
              _familia_latex(V, formato)),
    ]
    if opcion == "generadores":
        libres = reduccion["nulo"]
        r["solucion"].append(ficha("Independencia lineal", rf"\operatorname{{rango}}(A)={len(B)},\quad k={len(V)}",
                                       nota="Familia linealmente dependiente." if libres else "Familia linealmente independiente."))
        if libres:
            r["comprobacion"].append(ficha("Relación de dependencia", "A" + vec(libres[0]) + "=" + vec(cero)))
    r["solucion"] += [
        ficha("Base" if es_subespacio else "Base del espacio de direcciones", r"\mathcal B=" + _familia_latex(B, formato)),
        ficha("Dimensión" if es_subespacio else "Dimensión afín", rf"\dim(W)={len(B)}"),
    ]
    r["solucion"].append(_independencia_base(B, nombres_libres))
    ortogonales = []
    for v in B:
        w = list(v)
        for u in ortogonales:
            c = punto(w, u) / punto(u, u)
            w = [a-c*b for a, b in zip(w, u)]
        ortogonales.append(w)
    r["solucion"].append(ficha("Base ortogonal del espacio de direcciones",
        _familia_latex(ortogonales, formato), ayuda="Gram-Schmidt resta las proyecciones sobre las direcciones anteriores."))
    if W is not None:
        r["solucion"].append(ficha("Pertenencia", formato(W) + (r"\in W" if pertenece else r"\notin W")))
        if pertenece and B:
            coordenadas = lineal(columnas(B), W if es_subespacio else [w-x for w, x in zip(W, offset)])["particular"]
            r["solucion"].append(ficha("Coordenadas en la base" if es_subespacio else "Coordenadas respecto del punto y la base",
                r"[b]_{\mathcal B}=" + vec(coordenadas)))
    if not polinomios and n <= 3:
        trazos = [trazo(f"b{i}", offset, [a+b for a, b in zip(offset, v)], tipo="vector")
                  for i, v in enumerate(B, 1)]
        trazos.append(trazo("Punto base", offset, tipo="punto"))
        if W is not None:
            trazos.append(trazo("Elemento de prueba", W, tipo="punto"))
        r["grafica"] = grafica_vectores(trazos, n)
    return _seleccionar(r, d)
