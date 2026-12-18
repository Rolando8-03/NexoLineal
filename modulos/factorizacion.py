"""Resuelve Ax=b por Cramer, inversa y LU con permutación automática.
Implementa los temas de determinantes y factorización de las semanas 7 y 8.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""
from copy import deepcopy
from functools import lru_cache
from fractions import Fraction
from entrada_datos import convertir_numero
from modulos.modulo_matrices import (matriz_exacta, identidad, producto, determinante,
                                     inversa_gauss_jordan, _registrar, _eliminar_columna)


def leer_b(datos, filas):
    """Recibe componentes y número de ecuaciones; devuelve b exacto o informa el error."""
    if isinstance(datos, str):
        datos = datos.replace(';', ' ').split()
    if not isinstance(datos, (list, tuple)) or len(datos) != filas:
        raise ValueError(f'b debe tener {filas} componentes.')
    return [convertir_numero(v) for v in datos]


def cramer(A, b, registrar=True):
    """Recibe A cuadrada invertible y b; devuelve determinantes sustituidos y solución."""
    A = matriz_exacta(A, True)
    b = leer_b(b, len(A))
    valor = determinante(A)
    if not valor:
        raise ValueError('Cramer requiere det(A) ≠ 0. Usa Gauss para clasificar este sistema.')
    reemplazos, valores = [], []
    for columna in range(len(A)):
        matriz = [fila[:] for fila in A]
        for fila in range(len(A)):
            matriz[fila][columna] = b[fila]
        if registrar:
            reemplazos.append(matriz)
        valores.append(determinante(matriz))
    solucion = [v / valor for v in valores]
    return {'A': A, 'b': b, 'determinante': valor, 'matrices_cramer': reemplazos,
            'determinantes_cramer': valores, 'solucion': solucion,
            'comprobacion': producto(A, [[v] for v in solucion]),
            'verificada': producto(A, [[v] for v in solucion]) == [[v] for v in b]}


def _columna_lu(U, L, fila_pivote, columna, pasos, con_matrices):
    """Recibe U, L y un pivote; elimina hacia abajo y guarda multiplicadores en L."""
    for fila in range(fila_pivote+1, len(U)):
        factor = U[fila][columna] / U[fila_pivote][columna]
        L[fila][fila_pivote] = factor
        if factor:
            U[fila] = [a-factor*b for a, b in zip(U[fila], U[fila_pivote])]
            if pasos is not None:
                _registrar(pasos, f'F{fila+1} ← F{fila+1} − ({factor})F{fila_pivote+1}', U, con_matrices)
                pasos[-1].update({'destino': fila, 'origen': fila_pivote, 'factor': factor})


def factorizar_lu(A, registrar=True, con_matrices=True):
    """Factoriza matrices rectangulares o singulares con comprobación exacta PA=LU."""
    U = matriz_exacta(A)
    A, L, pasos, fila_pivote = [f[:] for f in U], identidad(len(U)), [] if registrar else None, 0
    P, intercambios = identidad(len(U)), []
    construccion, columnas_pivote = [], []
    for columna in range(len(U[0])):
        if fila_pivote == len(U):
            break
        if not any(U[i][columna] for i in range(fila_pivote, len(U))):
            continue
        if U[fila_pivote][columna] == 0:
            elegida = max(range(fila_pivote, len(U)), key=lambda i: abs(U[i][columna]))
            # También se permutan los multiplicadores previos; la diagonal de L conserva unos.
            U[fila_pivote], U[elegida] = U[elegida], U[fila_pivote]
            P[fila_pivote], P[elegida] = P[elegida], P[fila_pivote]
            for j in range(fila_pivote):
                L[fila_pivote][j], L[elegida][j] = L[elegida][j], L[fila_pivote][j]
            intercambios.append([fila_pivote + 1, elegida + 1])
            if pasos is not None:
                _registrar(pasos, f'F{fila_pivote+1} ↔ F{elegida+1}: evitar el pivote cero', U, con_matrices)
                pasos[-1]['tipo'] = 'intercambio'
        if registrar:
            construccion.append({'columna_L': fila_pivote+1, 'columna_pivote_U': columna+1,
                                 'pivote': U[fila_pivote][columna],
                                 'entradas': [U[i][columna] for i in range(fila_pivote, len(U))],
                                 'cocientes': [U[i][columna]/U[fila_pivote][columna]
                                              for i in range(fila_pivote, len(U))]})
        columnas_pivote.append(columna+1)
        _columna_lu(U, L, fila_pivote, columna, pasos, con_matrices)
        fila_pivote += 1
    reduccion_L = comprobar_reduccion_L(L, pasos, con_matrices) if registrar else None
    reducida_a_I = reduccion_L['reducida'] == identidad(len(L)) if registrar else None
    PA, LU = producto(P, A), producto(L, U)
    return {'A': A, 'P': P, 'PA': PA, 'L': L, 'U': U, 'producto_LU': LU,
            'intercambios': intercambios, 'usa_permutacion': bool(intercambios),
            'ecuacion_factorizacion': 'PA = LU' if intercambios else 'A = LU',
            'verificada': LU == PA, 'pasos': pasos or [],
            'construccion_L': construccion, 'columnas_pivote': columnas_pivote,
            'reduccion_L': reduccion_L, 'L_reducida_a_I': reducida_a_I}


def sustitucion_triangular(matriz, b, inferior=False):
    """Recibe triangular no singular y b; devuelve la solución por sustitución."""
    matriz = matriz_exacta(matriz, True)
    b = leer_b(b, len(matriz))
    solucion = [Fraction(0) for _ in b]
    recorrido = range(len(b)) if inferior else range(len(b)-1, -1, -1)
    for fila in recorrido:
        if matriz[fila][fila] == 0:
            raise ValueError('La triangular tiene un pivote nulo; usa Gauss para clasificar el sistema.')
        columnas = range(fila) if inferior else range(fila+1, len(b))
        suma = sum(matriz[fila][j]*solucion[j] for j in columnas)
        solucion[fila] = (b[fila]-suma)/matriz[fila][fila]
    return solucion


def comprobar_reduccion_L(L, operaciones, con_matrices=True):
    """Comprueba L→I; con permutaciones registra una reducción independiente."""
    matriz, pasos = matriz_exacta(L, True), []
    if any(op.get('tipo') == 'intercambio' for op in operaciones):
        for j in range(len(L)):
            for i in range(j + 1, len(L)):
                factor = matriz[i][j]
                if factor:
                    matriz[i] = [a-factor*b for a, b in zip(matriz[i], matriz[j])]
                    _registrar(pasos, f'F{i+1} ← F{i+1} − ({factor})F{j+1}', matriz, con_matrices)
        return {'inicial': matriz_exacta(L), 'reducida': matriz, 'pasos': pasos,
                'nota': 'Reducción independiente de L; los intercambios están recogidos en P.'}
    for operacion in operaciones:
        i, j, factor = operacion['destino'], operacion['origen'], operacion['factor']
        matriz[i] = [a-factor*b for a, b in zip(matriz[i], matriz[j])]
        _registrar(pasos, operacion['descripcion'], matriz, con_matrices)
    return {'inicial': matriz_exacta(L), 'reducida': matriz, 'pasos': pasos}


def gauss_jordan_triangular(matriz, b, inferior=False, registrar=True, con_matrices=True):
    """Recibe L o U escalonada y b; devuelve la reducción aumentada con pasos de clase."""
    matriz = matriz_exacta(matriz)
    b = leer_b(b, len(matriz))
    inicial = [fila+[valor] for fila, valor in zip(matriz, b)]
    aumentada, pasos = [f[:] for f in inicial], [] if registrar else None
    if inferior:
        posiciones = [(i, i) for i in range(len(matriz))]
    else:
        posiciones = [(i, next((j for j, v in enumerate(fila) if v), None))
                      for i, fila in enumerate(matriz)]
        posiciones = [(i, j) for i, j in posiciones if j is not None][::-1]
    # En U avanzamos desde el último pivote: coincide con la fase regresiva de clase.
    for fila, columna in posiciones:
        _eliminar_columna(aumentada, fila, columna, pasos, con_matrices)
    if not inferior:
        n = len(matriz[0])
        primera_nula = len(posiciones)
        contradiccion = next((i for i in range(primera_nula, len(matriz)) if aumentada[i][n]), None)
        if contradiccion is not None:
            if primera_nula != contradiccion:
                aumentada[primera_nula], aumentada[contradiccion] = aumentada[contradiccion], aumentada[primera_nula]
                if pasos is not None:
                    _registrar(pasos, f'F{primera_nula+1} ↔ F{contradiccion+1}', aumentada, con_matrices)
            _eliminar_columna(aumentada, primera_nula, n, pasos, con_matrices)
    return {'inicial': inicial, 'reducida': aumentada, 'pasos': pasos or []}


def resumen_solucion_escalonada(reducida):
    """Recibe [R|c] reducida; devuelve clasificación, solución particular y direcciones."""
    n = len(reducida[0])-1
    if any(not any(f[:-1]) and f[-1] for f in reducida):
        return {'tipo': 'incompatible', 'clasificacion': 'El sistema no tiene solución.'}
    pivotes = [(i, next((j for j in range(n) if f[j]), None)) for i, f in enumerate(reducida)]
    pivotes = [(i, j) for i, j in pivotes if j is not None]
    libres = [j for j in range(n) if j not in [columna for _, columna in pivotes]]
    particular = [Fraction(0) for _ in range(n)]
    for fila, columna in pivotes:
        particular[columna] = reducida[fila][-1]
    direcciones = []
    for libre in libres:
        vector = [Fraction(j == libre) for j in range(n)]
        for fila, columna in pivotes:
            vector[columna] = -reducida[fila][libre]
        direcciones.append(vector)
    return {'tipo': 'infinitas' if libres else 'unica', 'solucion_particular': particular,
            'direcciones': direcciones, 'variables_libres': [j+1 for j in libres],
            'clasificacion': 'Infinitas soluciones: x = p + t1·v1 + ...' if libres else 'Solución única.'}


def resolver_con_factores(L, U, b, registrar=True, con_matrices=True):
    """Recibe L unitaria y U escalonada dadas; resuelve Ly=b y Ux=y con Gauss-Jordan."""
    L, U = validar_factores(L, U)
    b = leer_b(b, len(L))
    etapa_L = gauss_jordan_triangular(L, b, True, registrar=registrar, con_matrices=con_matrices)
    y = [fila[-1] for fila in etapa_L['reducida']]
    etapa_U = gauss_jordan_triangular(U, y, registrar=registrar, con_matrices=con_matrices)
    solucion = resumen_solucion_escalonada(etapa_U['reducida'])
    A = producto(L, U)
    datos = {'A': A, 'L': L, 'U': U, 'b': b, 'y': y, 'producto_LU': A,
             'etapa_Ly': etapa_L, 'etapa_Ux': etapa_U, 'sistema': solucion}
    if solucion['tipo'] != 'incompatible':
        x = solucion['solucion_particular']
        comprobacion = producto(A, [[v] for v in x])
        datos.update({'solucion': x, 'comprobacion': comprobacion,
                      'solucion_verificada': comprobacion == [[v] for v in b],
                      'direcciones_verificadas': all(producto(A, [[v] for v in d]) == [[0] for _ in b]
                                                    for d in solucion['direcciones'])})
    return datos


def validar_factores(L, U):
    """Recibe factores dados; exige L inferior unitaria y U escalonada compatible."""
    L, U = matriz_exacta(L, True), matriz_exacta(U)
    if len(L) != len(U):
        raise ValueError('L y U deben tener la misma cantidad de filas.')
    if any(L[i][i] != 1 or any(L[i][j] for j in range(i+1, len(L))) for i in range(len(L))):
        raise ValueError('L debe ser triangular inferior con unos en la diagonal.')
    anterior, fila_nula = -1, False
    for fila in U:
        pivote = next((j for j, v in enumerate(fila) if v), None)
        if pivote is None:
            fila_nula = True
        elif fila_nula or pivote <= anterior:
            raise ValueError('U debe estar en forma escalonada, con las filas nulas al final.')
        else:
            anterior = pivote
    return L, U


@lru_cache(maxsize=1)
def _factores_del_sistema(matriz, registrar, con_matrices):
    return factorizar_lu(matriz, registrar=registrar, con_matrices=con_matrices)


def resolver_lu(A, b, registrar=True, con_matrices=True):
    """Resuelve Ly=Pb y Ux=y, incluso para sistemas singulares o rectangulares."""
    clave = tuple(tuple(fila) for fila in matriz_exacta(A))
    datos = deepcopy(_factores_del_sistema(clave, registrar, con_matrices))
    original_A = datos['A']
    original_b = leer_b(b, len(original_A))
    Pb = [f[0] for f in producto(datos['P'], [[v] for v in original_b])]
    solucion = resolver_con_factores(datos['L'], datos['U'], Pb, registrar=registrar, con_matrices=con_matrices)
    datos.update(solucion)
    datos.update({'A': original_A, 'b': original_b, 'b_permutado': Pb})
    datos['Ly_verificada'] = producto(datos['L'], [[v] for v in datos['y']]) == [[v] for v in Pb]
    if datos['sistema']['tipo'] != 'incompatible':
        datos['comprobacion'] = producto(original_A, [[v] for v in datos['solucion']])
        datos['solucion_verificada'] = datos['comprobacion'] == [[v] for v in original_b]
        datos['Ux_verificada'] = producto(datos['U'], [[v] for v in datos['solucion']]) == [[v] for v in datos['y']]
    return datos


def resolver_por_inversa(A, b):
    """Recibe A cuadrada invertible y b; devuelve x=A⁻¹b y su comprobación."""
    A = matriz_exacta(A, True)
    b = leer_b(b, len(A))
    inversa = inversa_gauss_jordan(A)
    columna = producto(inversa, [[v] for v in b])
    return {'A': A, 'b': b, 'inversa': inversa, 'solucion': [f[0] for f in columna],
            'comprobacion': producto(A, columna), 'verificada': producto(A, columna) == [[v] for v in b]}


def ejecutar_metodo(opcion, A, b, U=None, registrar=True):
    """Recibe la opción y entradas; devuelve el resultado de Cramer, LU o inversa."""
    if isinstance(b, str):
        b = b.strip()
    if opcion == '14':
        return resolver_con_factores(A, U, b, registrar=registrar)
    if opcion == '10':
        return cramer(A, b, registrar=registrar)
    if opcion == '11':
        return resolver_lu(A, b, registrar=registrar) if b else factorizar_lu(A, registrar=registrar)
    return resolver_por_inversa(A, b)
