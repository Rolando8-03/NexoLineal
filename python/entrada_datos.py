"""Valida las celdas y convierte enteros, decimales y fracciones.
Prepara las matrices y vectores para los métodos de Álgebra Lineal.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""

import re
from fractions import Fraction


MAX_DIMENSION_SISTEMA = 128
MAX_COEFICIENTES_SISTEMA = 4096
LIMITE_TEXTO_SISTEMA = 240000
_SUBINDICES = str.maketrans("₀₁₂₃₄₅₆₇₈₉−", "0123456789-")
_DECIMAL = r"(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:e[+-]?\d{1,2})?"
_NUMERO = rf"(?:\d+\s*/\s*\d+|{_DECIMAL})"
_VARIABLE = r"(?:[xc]_?(?P<indice>\d+)|x|(?P<alias>[yz]))"
_TERMINO = re.compile(
    rf"\s*(?P<signo>[+-])?\s*(?:(?:(?P<coef>{_NUMERO})\s*\*?\s*)?"
    rf"{_VARIABLE}(?:\s*/\s*(?P<divisor>\d+))?|(?P<constante>{_NUMERO}))"
)


def convertir_numero(texto):
    """Convierte enteros, decimales o fracciones en un valor exacto. Recibe texto."""
    limpio = str(texto).strip().replace(",", ".")

    if limpio == "":
        raise ValueError("hay una celda vacía")

    try:
        return Fraction(limpio)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"'{texto}' no es un número válido") from None


def validar_numero_sistema(texto):
    if len(str(texto)) > 40:
        raise ValueError("cada número admite hasta 40 caracteres")
    exponente = re.search(r"[eE][+-]?(\d+)\s*$", str(texto))
    if exponente and int(exponente[1]) > 99:
        raise ValueError("el exponente decimal debe estar entre −99 y 99")


def validar_dimension(texto, nombre, minimo=1, maximo=6):
    """Comprueba que una dimensión sea un entero dentro del límite permitido. Recibe texto, nombre, minimo, maximo."""
    try:
        valor = int(str(texto).strip())
    except ValueError:
        raise ValueError(f"{nombre} debe ser un número entero") from None

    if valor < minimo or valor > maximo:
        raise ValueError(f"{nombre} debe estar entre {minimo} y {maximo}")

    return valor


def leer_matriz_texto(textos_A, textos_b):
    """Convierte las celdas de texto en la matriz A y el vector b. Recibe textos_A, textos_b."""
    A = []
    b = []

    for i in range(len(textos_A)):
        fila = []
        for j in range(len(textos_A[i])):
            try:
                fila.append(convertir_numero(textos_A[i][j]))
            except ValueError as error:
                raise ValueError(f"Error en la ecuación {i + 1}, x{j + 1}: {error}") from error

        try:
            termino = convertir_numero(textos_b[i])
        except ValueError as error:
            raise ValueError(
                f"Error en el término independiente de la ecuación {i + 1}: {error}"
            ) from error

        A.append(fila)
        b.append(termino)

    validar_sistema(A, b)
    return A, b


def validar_sistema(A, b):
    """Verifica que A y b describan un sistema rectangular válido. Recibe A, b."""
    if not A or not A[0]:
        raise ValueError("La matriz de coeficientes no puede estar vacía")

    if len(A) != len(b):
        raise ValueError("Debe existir un término independiente por ecuación")

    numero_columnas = len(A[0])
    for fila in A:
        if len(fila) != numero_columnas:
            raise ValueError("Todas las filas deben tener la misma cantidad de datos")



def validar_tamano_sistema(filas, columnas):
    """Valida el tamaño de los sistemas que recibe la interfaz."""
    if not 1 <= filas <= MAX_DIMENSION_SISTEMA or not 1 <= columnas <= MAX_DIMENSION_SISTEMA:
        raise ValueError(f"Ingresa de 1 a {MAX_DIMENSION_SISTEMA} ecuaciones y variables.")
    if filas * columnas > MAX_COEFICIENTES_SISTEMA:
        raise ValueError(f"La matriz de coeficientes admite hasta {MAX_COEFICIENTES_SISTEMA} celdas.")

def _lado_ecuacion(texto):
    coeficientes = [Fraction(0)] * MAX_DIMENSION_SISTEMA
    constante = Fraction(0)
    ultima_variable = 0
    posicion = 0
    texto = texto.strip()
    if not texto:
        raise ValueError("escribe un término a cada lado del signo igual")
    while posicion < len(texto):
        termino = _TERMINO.match(texto, posicion)
        if not termino or (posicion and not termino["signo"]):
            raise ValueError("usa términos lineales separados por + o −, como 2x1 − x2")
        signo = -1 if termino["signo"] == "-" else 1
        if termino["constante"] is not None:
            validar_numero_sistema(termino["constante"])
            constante += signo * convertir_numero(termino["constante"])
        else:
            indice = int(termino["indice"]) if termino["indice"] else {"y": 2, "z": 3}.get(termino["alias"], 1)
            if not 1 <= indice <= MAX_DIMENSION_SISTEMA:
                raise ValueError(f"las variables van de x1 a x{MAX_DIMENSION_SISTEMA}")
            texto_coef = termino["coef"] or "1"
            validar_numero_sistema(texto_coef)
            coeficiente = convertir_numero(texto_coef)
            if termino["divisor"]:
                validar_numero_sistema(termino["divisor"])
                divisor = int(termino["divisor"])
                if divisor == 0:
                    raise ValueError("el divisor de una variable debe ser distinto de cero")
                coeficiente /= divisor
            coeficientes[indice - 1] += signo * coeficiente
            ultima_variable = max(ultima_variable, indice)
        posicion = termino.end()
    return coeficientes, constante, ultima_variable


def leer_ecuaciones_lineales(texto):
    if not isinstance(texto, str) or len(texto) > LIMITE_TEXTO_SISTEMA:
        raise ValueError("El sistema de ecuaciones excede el límite de texto.")
    ecuaciones = [(i, linea) for i, linea in enumerate(texto.splitlines(), 1) if linea.strip()]
    if not 1 <= len(ecuaciones) <= MAX_DIMENSION_SISTEMA:
        raise ValueError(f"Escribe entre 1 y {MAX_DIMENSION_SISTEMA} ecuaciones, una por línea.")

    A, b = [], []
    variables = 0
    for i, linea in ecuaciones:
        try:
            partes = linea.lower().translate(_SUBINDICES).replace("×", "*").replace("÷", "/").split("=")
            if len(partes) != 2:
                raise ValueError("usa un signo igual por ecuación")
            izquierda, c_izquierda, n_izquierda = _lado_ecuacion(partes[0])
            derecha, c_derecha, n_derecha = _lado_ecuacion(partes[1])
            A.append([a - d for a, d in zip(izquierda, derecha)])
            b.append(c_derecha - c_izquierda)
            variables = max(variables, n_izquierda, n_derecha)
        except ValueError as error:
            raise ValueError(f"Ecuación {i}: {error}") from error
    if not variables:
        raise ValueError("Incluye al menos una variable, por ejemplo x1.")
    validar_tamano_sistema(len(A), variables)
    return [fila[:variables] for fila in A], b

