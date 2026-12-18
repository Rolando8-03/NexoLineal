"""Programa 8: aproxima Ax=b por Jacobi y Gauss-Seidel.

Las iteraciones usan listas de float. La validación de la matriz, la
dominancia y la referencia de Gauss-Jordan conservan los valores exactos.
"""
import math

from entrada_datos import MAX_COEFICIENTES_SISTEMA, convertir_numero, leer_matriz_texto
from metodos_eliminacion import aplicar_gauss, aplicar_gauss_jordan
from modulos.presentacion_iterativos import resumen_matematico, procedimiento_iteracion

ORDEN_MAXIMO = math.isqrt(MAX_COEFICIENTES_SISTEMA)
ITERACIONES_MAXIMAS = 2000

EJEMPLOS = {
    "clase": {
        "titulo": "1. Convergencia (sesión 21, ejemplo 1)",
        "A": [[10, 3, 1], [5, -10, 3], [1, 3, 10]],
        "b": [14, -5, 14], "x0": [0, 0, 0], "tolerancia": "0.0001",
        "maximo": 100, "reordenar": False,
    },
    "reordenar": {
        "titulo": "2. Diagonal cero (reordenamiento)",
        "A": [[0, 5, 1], [4, 1, 0], [1, 0, 6]],
        "b": [13, 6, 19], "x0": [0, 0, 0], "tolerancia": "0.0001",
        "maximo": 100, "reordenar": True,
    },
    "divergencia": {
        "titulo": "3. Errores crecientes (sin convergencia observada)",
        "A": [[1, 2], [3, 1]], "b": [3, 4], "x0": [0, 0],
        "tolerancia": "0.0001", "maximo": 12, "reordenar": False,
    },
    "sin_dominancia": {
        "titulo": "Sin dominancia estricta, pero converge",
        "A": [[1, 2], [1, 4]], "b": [3, 5], "x0": [0, 0],
        "tolerancia": "0.0001", "maximo": 100, "reordenar": False,
    },
    "clase_5": {
        "titulo": "Sesión 21, ejemplo 2 (tres iteraciones)",
        "A": [[5, -1, 0, 1, -1], [1, -5, 1, 0, -1],
              [1, -1, 5, -1, 0], [1, 0, -1, 5, -1], [1, -1, 1, 0, -5]],
        "b": [-10, 1, -2, 1, -11], "x0": [0] * 5,
        "tolerancia": "0.0001", "maximo": 3, "reordenar": False,
    },
}


def _vector_de_longitud(vector, orden):
    """Comprueba la forma de un vector recibido desde un formulario."""
    return isinstance(vector, (list, tuple)) and len(vector) == orden


def validar_datos(datos):
    """Valida el sistema cuadrado, sus vectores y los parámetros de parada."""
    matriz = datos.get("A")
    b = datos.get("b")
    x0 = datos.get("x0")
    if not isinstance(matriz, (list, tuple)) or not 1 <= len(matriz) <= ORDEN_MAXIMO:
        raise ValueError(f"Ingresá una matriz cuadrada de orden 1 a {ORDEN_MAXIMO}.")
    orden = len(matriz)
    if not all(_vector_de_longitud(fila, orden) for fila in matriz):
        raise ValueError("La matriz A debe ser cuadrada: n filas y n columnas.")
    if not _vector_de_longitud(b, orden) or not _vector_de_longitud(x0, orden):
        raise ValueError("b y x⁽⁰⁾ deben tener una componente por ecuación.")

    A, b = leer_matriz_texto(matriz, b)
    x0 = [_real_finito(valor, f"x⁽⁰⁾, componente {i + 1}") for i, valor in enumerate(x0)]
    tolerancia = _real_finito(datos.get("tolerancia"), "Tolerancia")
    if tolerancia <= 0:
        raise ValueError("La tolerancia debe ser positiva.")

    try:
        maximo = int(str(datos.get("maximo")))
    except (ValueError, TypeError):
        raise ValueError("El máximo de iteraciones debe ser un entero positivo.") from None
    if not 1 <= maximo <= ITERACIONES_MAXIMAS:
        raise ValueError(f"El máximo de iteraciones debe estar entre 1 y {ITERACIONES_MAXIMAS}.")
    return A, b, x0, tolerancia, maximo


def _real_finito(valor, etiqueta):
    """Convierte un dato a float y detecta desbordamiento o pérdida a cero."""
    try:
        exacto = convertir_numero(valor)
        numero = float(exacto)
        if not math.isfinite(numero) or (exacto != 0 and numero == 0):
            raise ValueError("el número está fuera del rango numérico")
        return numero
    except (ValueError, OverflowError) as error:
        raise ValueError(f"{etiqueta}: {error}.") from None


def _suma_fuera_diagonal(fila, columna):
    return sum(abs(valor) for j, valor in enumerate(fila) if j != columna)


def diagnosticar_diagonal(A, orden=None):
    """Devuelve los valores que justifican la dominancia de cada fila."""
    if orden is None:
        orden = list(range(len(A)))
    filas = []
    for i, origen in enumerate(orden):
        diagonal = abs(A[origen][i])
        resto = _suma_fuera_diagonal(A[origen], i)
        filas.append({
            "fila": i + 1, "origen": origen + 1, "diagonal": str(diagonal),
            "resto": str(resto), "domina": diagonal > resto,
        })
    return {
        "filas": filas,
        "dominante": all(fila["domina"] for fila in filas),
        "ceros": [fila["fila"] for fila in filas if fila["diagonal"] == "0"],
    }


def _buscar_orden(A, exigir_dominancia):
    """Asigna una fila diferente a cada columna por caminos aumentantes."""
    n = len(A)
    sumas = [sum(map(abs, fila)) for fila in A]
    candidatos = [[i for i, fila in enumerate(A)
                   if (2 * abs(fila[columna]) > sumas[i] if exigir_dominancia else fila[columna] != 0)]
                  for columna in range(n)]
    columna_de_fila = [-1] * n

    def asignar(columna, vistas):
        for i in candidatos[columna]:
            if i in vistas:
                continue
            vistas.add(i)
            previa = columna_de_fila[i]
            if previa == -1 or asignar(previa, vistas):
                columna_de_fila[i] = columna
                return True
        return False

    for columna in range(n):
        if not asignar(columna, set()):
            return None
    orden = [0] * n
    for fila, columna in enumerate(columna_de_fila):
        orden[columna] = fila
    return orden


def _orden_de_ecuaciones(A, reordenar, original):
    """Prioriza dominancia estricta. Si es imposible, conserva una diagonal válida."""
    orden = list(range(len(A)))
    if not reordenar or original["dominante"]:
        return orden
    dominante = _buscar_orden(A, exigir_dominancia=True)
    if dominante is not None:
        return dominante
    if not original["ceros"]:
        return orden
    return _buscar_orden(A, exigir_dominancia=False)


def paso_jacobi(A, b, anterior):
    """Calcula todo el vector nuevo leyendo solo el vector anterior."""
    nuevo = []
    for i, fila in enumerate(A):
        suma = sum(fila[j] * anterior[j] for j in range(len(A)) if j != i)
        nuevo.append((b[i] - suma) / fila[i])
    return nuevo


def paso_gauss_seidel(A, b, anterior, omega=1):
    """Actualiza un vector en orden: cada fila usa los valores más recientes."""
    nuevo = anterior.copy()
    for i, fila in enumerate(A):
        # Antes de i ya hay valores nuevos. Después de i quedan los anteriores.
        suma = sum(fila[j] * nuevo[j] for j in range(len(A)) if j != i)
        ordinario = (b[i] - suma) / fila[i]
        nuevo[i] = ordinario if omega == 1 else anterior[i] + omega * (ordinario-anterior[i])
    return nuevo


def distancia_infinito(u, v):
    """Mide la mayor diferencia absoluta entre componentes."""
    return max(abs(a - b) for a, b in zip(u, v))


def residuo_infinito(A, b, x):
    """Comprueba cuánto se aparta la aproximación del sistema original."""
    producto = [sum(a * valor for a, valor in zip(fila, x)) for fila in A]
    return distancia_infinito(producto, b) if all(map(math.isfinite, producto)) else math.inf


def iterar(paso, A, b, x0, tolerancia, maximo, A_original, b_original, progreso=None,
           tolerancia_residuo=None, porcentual=False):
    """Registra una fila por iteración y aplica la misma parada a ambos métodos."""
    anterior = x0.copy()
    residuo = residuo_infinito(A_original, b_original, anterior)
    escala = max(1., max(map(abs, b_original)))
    limite_residuo = tolerancia if tolerancia_residuo is None else tolerancia_residuo
    tabla = [{"k": 0, "x": anterior, "error": None, "error2": None,
              "residuo": residuo if math.isfinite(residuo) else None,
              "porcentajes": [None] * len(anterior), "cumple_porcentaje": False}]
    estado = "maximo"
    error_previo = None
    crecimiento = 0
    alerta_crecimiento = False

    if not math.isfinite(residuo):
        estado = "no_finito"
    elif residuo == 0 and not porcentual:
        estado = "convergencia"
    else:
        for k in range(1, maximo + 1):
            nuevo = paso(A, b, anterior)
            error = distancia_infinito(nuevo, anterior) if all(map(math.isfinite, nuevo)) else math.inf
            residuo = residuo_infinito(A_original, b_original, nuevo)
            if not math.isfinite(error) or not math.isfinite(residuo):
                estado = "no_finito"
                break
            # hypot calcula la norma euclidiana evitando elevar números grandes al cuadrado.
            error2 = math.hypot(*(a - v for a, v in zip(nuevo, anterior)))
            porcentajes = [100 * abs((a-v) / a) if a != 0 else None for a, v in zip(nuevo, anterior)]
            cumple_porcentaje = all(p is not None and p < tolerancia for p in porcentajes)
            cumple = cumple_porcentaje if porcentual else error <= tolerancia and residuo / escala <= limite_residuo
            tabla.append({"k": k, "x": nuevo, "error": error, "error2": error2 if math.isfinite(error2) else None,
                          "residuo": residuo, "porcentajes": [
                              p if p is not None and math.isfinite(p) else None for p in porcentajes
                          ], "cumple_porcentaje": porcentual and cumple_porcentaje})
            if progreso is not None and (k % 10 == 0 or cumple or k == maximo):
                progreso(k / maximo)
            if error_previo is not None and error > error_previo:
                crecimiento += 1
                alerta_crecimiento = alerta_crecimiento or crecimiento >= 5
            else:
                crecimiento = 0

            if cumple:
                estado = "convergencia"
                break
            if nuevo == anterior:
                estado = "estancamiento"
                break
            anterior = nuevo
            error_previo = error

    final = tabla[-1]
    avisos = []
    if alerta_crecimiento:
        avisos.append("El error creció durante cinco o más comparaciones consecutivas. Revisá la gráfica y el residuo.")
    if estado == "no_finito":
        avisos.append("Apareció un valor no finito. Se conserva la última fila registrada.")
    if not porcentual and final["error"] is not None and final["error"] <= tolerancia and final["residuo"]/escala > limite_residuo:
        avisos.append("El cambio es pequeño y el residuo aún supera la tolerancia.")
    if estado == "maximo":
        avisos.append("Se alcanzó el máximo de iteraciones sin cumplir la tolerancia.")
    return {
        "estado": estado, "iteraciones": final["k"], "tabla": tabla,
        "x": final["x"], "error": final["error"], "residuo": final["residuo"],
        "avisos": avisos,
    }


class DiagonalCeroError(ValueError):
    """Permite que la interfaz habilite el checkbox tras explicar la división."""
    codigo = "diagonal_cero"


def referencia_por_gauss_jordan(A, b):
    """Obtiene la solución exacta de la forma reducida cuando es única."""
    escalonada, _ = aplicar_gauss(A, b, registrar=False)
    n = len(A)
    if any(not fila[i] for i, fila in enumerate(escalonada)):
        return None
    rref, _ = aplicar_gauss_jordan(escalonada, registrar=False)
    return [str(rref[i][n]) for i in range(n)]


def resolver_iterativos(datos, progreso=None):
    """Prepara un único sistema y compara los métodos con los mismos parámetros."""
    informar = progreso or (lambda porcentaje, mensaje: None)
    informar(8, "Validando la matriz y los parámetros")
    A, b, x0, tolerancia, maximo = validar_datos(datos)
    informar(16, "Revisando los coeficientes diagonales")
    original = diagnosticar_diagonal(A)
    orden = _orden_de_ecuaciones(A, datos.get("reordenar") is True, original)
    if orden is None:
        raise ValueError("Ningún reordenamiento válido de filas permite una diagonal sin ceros.")
    diagonal = diagnosticar_diagonal(A, orden)
    if diagonal["ceros"]:
        raise DiagonalCeroError("Hay ceros en la diagonal. Activá el reordenamiento de ecuaciones para buscar un orden válido.")

    A_original = [[_real_finito(valor, f"A[{i + 1},{j + 1}]") for j, valor in enumerate(fila)]
                  for i, fila in enumerate(A)]
    b_original = [_real_finito(valor, f"b[{i + 1}]") for i, valor in enumerate(b)]
    matriz = [A_original[i] for i in orden]
    vector = [b_original[i] for i in orden]

    porcentual = datos.get("criterio") == "porcentual"
    tolerancia_r = tolerancia if porcentual else _real_finito(
        datos.get("tolerancia_residuo", tolerancia), "Tolerancia de residuo")
    if tolerancia_r <= 0:
        raise ValueError("La tolerancia de residuo debe ser positiva.")
    omega = _real_finito(datos.get("omega", 1), "Relajación ω")
    if not 0 < omega < 2:
        raise ValueError("SOR requiere 0 < ω < 2.")
    resultados = {}
    for nombre, paso, inicio in [("Gauss-Seidel", paso_gauss_seidel, 25), ("Jacobi", paso_jacobi, 55)]:
        informar(inicio, f"Calculando {nombre}")
        resultados[nombre] = iterar(
            paso, matriz, vector, x0, tolerancia, maximo, A_original, b_original,
            tolerancia_residuo=tolerancia_r, porcentual=porcentual,
            progreso=lambda fraccion, n=nombre, p=inicio: informar(
                round(p + 28 * fraccion), f"Calculando {n}"),
        )
        informar(inicio + 28, f"{nombre} calculado")

    if "omega" in datos:
        resultados["SOR"] = iterar(lambda a,b,x: paso_gauss_seidel(a,b,x,omega),
            matriz, vector, x0, tolerancia, maximo, A_original, b_original, tolerancia_residuo=tolerancia_r, porcentual=porcentual)
    informar(87, "Comprobando la solución con Gauss-Jordan")
    referencia = referencia_por_gauss_jordan(A, b)
    try:
        ref_numerica = [_real_finito(valor, "Referencia") for valor in referencia] if referencia else None
    except ValueError:
        ref_numerica = None
    for resultado in resultados.values():
        resultado["diferencia_referencia"] = None
        resultado["resta_referencia"] = None
        resultado["porcentaje_referencia"] = None
        if ref_numerica is not None:
            resta = [x - exacto for x, exacto in zip(resultado["x"], ref_numerica)]
            if all(map(math.isfinite, resta)):
                resultado["resta_referencia"] = resta
                denominador = max(abs(x) for x in ref_numerica)
                porcentaje = (max(abs(v) for v in resta) / denominador * 100) if denominador else None
                resultado["porcentaje_referencia"] = porcentaje if porcentaje is not None and math.isfinite(porcentaje) else None
        if ref_numerica is not None and resultado["estado"] == "convergencia":
            diferencia = distancia_infinito(resultado["x"], ref_numerica)
            if math.isfinite(diferencia):
                resultado["diferencia_referencia"] = diferencia
        if not porcentual and resultado["estado"] == "convergencia" and resultado["residuo"] > tolerancia:
            resultado["avisos"].append("El cambio cumple la tolerancia, pero el residuo final es mayor. Revisá la comprobación.")

    ambos = all(resultados[m]["estado"] == "convergencia" for m in ("Jacobi","Gauss-Seidel"))
    cantidad_j = resultados["Jacobi"]["iteraciones"]
    cantidad_gs = resultados["Gauss-Seidel"]["iteraciones"]
    menor = None
    if ambos:
        if cantidad_j == cantidad_gs:
            menor = "Empate"
        else:
            menor = "Jacobi" if cantidad_j < cantidad_gs else "Gauss-Seidel"
    diferencia = distancia_infinito(resultados["Jacobi"]["x"], resultados["Gauss-Seidel"]["x"])
    informar(94, "Preparando el resumen y los procedimientos")
    presentacion = resumen_matematico(A, b, orden)
    informar(100, "Cálculo completado")
    return {
        "A": [[str(v) for v in fila] for fila in A], "b": [str(v) for v in b],
        "presentacion": presentacion,
        "referencia_metodo": "Gauss-Jordan", "porcentual": porcentual,
        "orden": [i + 1 for i in orden], "reordenado": orden != list(range(len(A))),
        "original": original, "diagonal": diagonal,
        "resultados": resultados, "omega": omega, "tolerancia_residuo": tolerancia_r,
        "referencia": referencia, "menor": menor,
        "diferencia": diferencia if math.isfinite(diferencia) else None,
        "tolerancia": tolerancia, "maximo": maximo, "x0": x0,
    }


def ejecutar_iterativos(datos, progreso=None):
    """Entrega los ejemplos del curso o resuelve los valores del formulario."""
    if datos.get("accion") == "ejemplos_iterativos":
        return EJEMPLOS
    if datos.get("accion") == "detalle_iterativo":
        metodo = datos.get("metodo")
        if metodo not in ("Jacobi", "Gauss-Seidel", "SOR"):
            raise ValueError("Método no válido.")
        respuesta = resolver_iterativos(datos["entrada"])
        return procedimiento_iteracion(respuesta, metodo, datos.get("k"))
    return resolver_iterativos(datos, progreso=progreso)
