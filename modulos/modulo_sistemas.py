"""Conecta las entradas de la interfaz con el solucionador de sistemas.
Integra los programas 1 y 2: Gauss y Gauss-Jordan.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""

from fractions import Fraction

from entrada_datos import (
    leer_ecuaciones_lineales, leer_matriz_texto, validar_tamano_sistema,
    validar_numero_sistema, validar_sistema,
)
from analisis_sistema import resolver_sistema


def leer_sistema_interfaz(datos):
    if "ecuaciones" in datos:
        return leer_ecuaciones_lineales(datos["ecuaciones"])
    A, b = datos["textos_A"], datos["textos_b"]
    if not isinstance(A, list) or not isinstance(b, list) or any(not isinstance(fila, list) for fila in A):
        raise ValueError("Ingresa una matriz de coeficientes y un vector de términos independientes.")
    validar_sistema(A, b)
    validar_tamano_sistema(len(A), len(A[0]))
    for fila, termino in zip(A, b):
        for valor in [*fila, termino]:
            validar_numero_sistema(valor)
    return leer_matriz_texto(A, b)


def desarrollo_determinante(A):
    """Construye una etapa de cofactores y resuelve sus menores de orden 3 por Sarrus."""
    from modulos.modulo_matrices import determinante, elegir_desarrollo, matriz_exacta, menor, sarrus

    A = matriz_exacta(A, True)
    n = len(A)
    if n <= 2:
        return {"valor": determinante(A)}
    if n == 3:
        detalle = sarrus(A)
        return {"valor": detalle["determinante"], "sarrus": detalle}
    seleccion = elegir_desarrollo(A)
    por_fila = seleccion["eje"] == "fila"
    indice = seleccion["indice"] - 1
    terminos = []
    for k in range(n):
        i, j = (indice, k) if por_fila else (k, indice)
        elemento = A[i][j]
        if not elemento:
            continue
        submatriz = menor(A, i, j)
        por_sarrus = sarrus(submatriz) if n == 4 else None
        det_menor = por_sarrus["determinante"] if por_sarrus else determinante(submatriz)
        termino = (-1) ** (i + j) * elemento * det_menor
        terminos.append({"fila": i+1, "columna": j+1, "elemento": elemento, "menor": submatriz,
                         "det_menor": det_menor, "termino": termino,
                         "sarrus": por_sarrus})
    return {**seleccion, "terminos": terminos, "valor": sum(t["termino"] for t in terminos)}


def leer_matriz_sola(datos):
    if "ecuaciones" in datos:
        A, _ = leer_ecuaciones_lineales(datos["ecuaciones"])
        return A
    A = datos["textos_A"]
    return leer_sistema_interfaz({"textos_A": A, "textos_b": ["0"] * len(A)})[0]


def guardar_matrices_intermedias(filas, columnas):
    """Limita las copias de matrices sin omitir las operaciones que las construyen."""
    return filas * (filas + columnas) * min(filas, columnas) ** 2 <= 120000


def minimos_no_negativos(resultado):
    """Busca mínimos exactos de cada coordenada entre las soluciones con x ≥ 0."""
    from itertools import combinations
    from math import comb
    from espacios_lineales import lineal

    n, rango = resultado["numero_variables"], resultado["rango_A"]
    particular = resultado.get("solucion_particular")
    if particular is None:
        return {"estado": "inviable"}
    if resultado["es_homogeneo"]:
        return {"estado": "calculado", "valores": particular}
    if comb(n, rango) > 3000:
        return {"estado": "limite"}
    rref = [[Fraction(v) for v in fila] for fila in resultado["matriz_rref"][:rango]]
    b = [fila[-1] for fila in rref]
    mejores = []
    for base in combinations(range(n), rango):
        subsistema = lineal([[fila[j] for j in base] for fila in rref], b, registrar=False)
        x = subsistema["particular"]
        if len(subsistema["pivotes"]) != rango or x is None or any(v < 0 for v in x):
            continue
        candidata = [Fraction(0)] * n
        for j, valor in zip(base, x):
            candidata[j] = valor
        mejores = candidata if not mejores else [min(a, b) for a, b in zip(mejores, candidata)]
    if not mejores:
        return {"estado": "inviable"}
    return {"estado": "calculado", "valores": list(map(str, mejores))}


def resolver_desde_interfaz(datos, progreso=None):
    from modulos.factorizacion import cramer, factorizar_lu, resolver_con_factores, resolver_lu
    from modulos.modulo_matrices import gauss_jordan_inversa, producto
    from operaciones_matrices import _serializar

    informar = progreso or (lambda porcentaje, mensaje: None)
    informar(15, "Validando los datos")
    metodo = datos.get("metodo")
    solo_lu = metodo == "lu" and datos.get("solo_lu") is True
    factores = datos.get("factores") if metodo == "lu" else None
    if factores:
        L, U = leer_matriz_sola({"textos_A": factores["L"]}), leer_matriz_sola({"textos_A": factores["U"]})
        b = factores["b"]
        for valor in b:
            validar_numero_sistema(valor)
        con_matrices = guardar_matrices_intermedias(len(L), max(len(L), len(U[0])))
        detalle = resolver_con_factores(L, U, b, con_matrices=con_matrices)
        A, b = detalle["A"], detalle["b"]
        validar_tamano_sistema(len(A), len(A[0]))
        if "A" in factores:
            original = leer_matriz_sola({"textos_A": factores["A"]})
            if len(original) != len(A) or len(original[0]) != len(A[0]):
                raise ValueError("A y el producto LU deben tener las mismas dimensiones.")
            for i, (calculada, esperada) in enumerate(zip(A, original), 1):
                for j, (producto_lu, coeficiente) in enumerate(zip(calculada, esperada), 1):
                    if producto_lu != coeficiente:
                        raise ValueError(f"(LU) en fila {i}, columna {j} vale {producto_lu} y en A vale {coeficiente}.")
            A = original
    elif solo_lu:
        A = leer_matriz_sola(datos)
        filas, columnas = len(A), len(A[0])
        detalle = factorizar_lu(A, con_matrices=guardar_matrices_intermedias(filas, max(filas, columnas)))
        return _serializar({"A": A, "numero_variables": columnas, "numero_ecuaciones": filas,
                            "solo_lu": True, "detalleMetodo": detalle})
    else:
        A, b = leer_sistema_interfaz(datos)

    filas, columnas = len(A), len(A[0])
    if metodo in ("igualacion", "sustitucion", "reduccion", "inversa", "cramer") and filas != columnas:
        raise ValueError("Este método requiere la misma cantidad de ecuaciones y variables.")
    resultado = resolver_sistema(A, b, progreso=progreso)
    if metodo == "gauss-jordan" and datos.get("minimos_no_negativos") is True:
        informar(87, "Calculando mínimos con no negatividad")
        resultado["minimos_no_negativos"] = minimos_no_negativos(resultado)

    if metodo in ("igualacion", "sustitucion", "reduccion"):
        from metodos_ecuaciones import resolver_ecuaciones
        resultado["detalleMetodo"] = {
            "pasos": resolver_ecuaciones(A, b, metodo, resultado["columnas_pivote"])
        }
    elif metodo == "lu":
        if not factores:
            detalle = resolver_lu(A, b, con_matrices=guardar_matrices_intermedias(filas, max(filas, columnas)))
        resultado["detalleMetodo"] = detalle
    elif metodo == "inversa":
        etapa = gauss_jordan_inversa(A, con_matrices=guardar_matrices_intermedias(filas, columnas))
        inversa = etapa["inversa"]
        detalle = {"reduccion": etapa, "inversa": inversa}
        if inversa is not None:
            x = producto(inversa, [[v] for v in b])
            detalle.update(solucion=[f[0] for f in x], comprobacion=[f[0] for f in producto(A, x)])
        resultado["detalleMetodo"] = detalle
    elif metodo == "cramer":
        if resultado["tipo"] == "unica":
            detalle = cramer(A, b)
        else:
            detalle = {"determinante": 0, "matrices_cramer": []}
        detalle["desarrollos"] = [desarrollo_determinante(M) if filas <= 4 else None
                                  for M in [A, *detalle["matrices_cramer"]]]
        resultado["detalleMetodo"] = detalle
    if "detalleMetodo" in resultado:
        resultado["detalleMetodo"] = _serializar(resultado["detalleMetodo"])
    return resultado
