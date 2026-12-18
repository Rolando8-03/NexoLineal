"""Interfaz de LU exacta con permutaciones automáticas para pivotes cero.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""
from modulos.factorizacion import factorizar_lu as _factorizar_lu, resolver_lu as _resolver_lu


def _explicar(resultado):
    """Distingue A=LU de PA=LU conservando los datos originales."""
    igualdad = resultado['ecuacion_factorizacion']
    resultado['mensaje_factorizacion'] = (
        f'Factorización comprobada exactamente: {igualdad}.' if resultado['verificada']
        else 'No se pudo comprobar la factorización.')
    if resultado['usa_permutacion']:
        resultado['nota'] = ('Se ordenaron las filas automáticamente para evitar pivotes cero. '
                            'P registra esos intercambios: se resuelve Ly = Pb y Ux = y. '
                            'La comprobación final usa la matriz A y el vector b originales.')
    if 'sistema' in resultado:
        resultado['mensaje_solucion'] = (
            'Comprobación exitosa: A · x = b.' if resultado.get('solucion_verificada')
            else resultado['sistema']['clasificacion'])
    return resultado


def factorizar_lu(matriz_A, registrar=True):
    """Calcula PA=LU para toda matriz numérica no vacía y rectangular."""
    return _explicar(_factorizar_lu(matriz_A, registrar=registrar))


def resolver_lu(matriz_A, vector_b, registrar=True):
    """Resuelve el sistema y clasifica solución única, infinitas o incompatibilidad."""
    return _explicar(_resolver_lu(matriz_A, vector_b, registrar=registrar))


def ejecutar_lu(matriz_A, vector_b=None, registrar=True):
    """Calcula factores o también el sistema cuando se proporciona b."""
    if vector_b is None or vector_b == '' or vector_b == []:
        return factorizar_lu(matriz_A, registrar=registrar)
    return resolver_lu(matriz_A, vector_b, registrar=registrar)
