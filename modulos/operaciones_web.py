"""Operaciones Python compartidas entre el servidor local y GitHub Pages."""


def ejecutar_operacion(datos, progreso=None):
    """Envía cada acción a la función Python del módulo correspondiente."""
    accion = datos.get('accion')
    if accion in ('iterativos', 'ejemplos_iterativos', 'detalle_iterativo'):
        from modulos.metodos_iterativos import ejecutar_iterativos
        return ejecutar_iterativos(datos, progreso=progreso)

    if accion == 'conjuntos':
        from conjuntos import estudiar
        return estudiar(datos)

    if accion == 'algebra':
        from taller_algebra import ejecutar_taller
        return ejecutar_taller(datos)

    if accion == 'formar_sistema':
        from modulos.banco_examen import formar_sistema
        return formar_sistema(datos)
    if accion == 'banco_examen':
        from modulos.banco_examen import ejecutar_banco
        return ejecutar_banco(datos)

    if accion == 'editor_calculo':
        from modulos.editor_calculo import ejecutar_editor
        return ejecutar_editor(datos)

    if accion == 'numericos':
        from modulos.metodos_numericos import ejecutar_numericos
        return ejecutar_numericos(datos)

    from modulos.modulo_matrices import ejecutar_programa5, ejecutar_matrices_interfaz
    from modulos.modulo_sistemas import leer_sistema_interfaz, resolver_desde_interfaz
    from modulos.modulo_vectores import ejecutar_vectores_interfaz, ejecutar_relaciones_interfaz
    from modulos.modulo_determinantes import ejecutar_determinante_interfaz
    from teoremas.resumen_teoremas import obtener_teoremas
    from calculo_basico import ejecutar_calculo
    if accion == 'programa5':
        return ejecutar_programa5(datos)
    if accion == 'desarrollo_cramer':
        from modulos.modulo_matrices import matriz_exacta
        from modulos.modulo_sistemas import desarrollo_determinante
        from entrada_datos import validar_tamano_sistema
        from operaciones_matrices import _serializar

        A = matriz_exacta(datos["textos_A"], True)
        validar_tamano_sistema(len(A), len(A[0]))
        return _serializar(desarrollo_determinante(A))
    if accion == 'sistemas':
        return resolver_desde_interfaz(datos, progreso=progreso)
    if accion == 'leer_ecuaciones':
        A, b = leer_sistema_interfaz(datos)
        return {"A": [[str(v) for v in fila] for fila in A], "b": [str(v) for v in b]}
    if accion == 'matrices':
        return ejecutar_matrices_interfaz(datos)
    if accion == 'vectores':
        return ejecutar_vectores_interfaz(datos)
    if accion in ('combinacion_lineal', 'independencia_lineal', 'propiedades_matriz_vector'):
        return ejecutar_relaciones_interfaz(datos)
    if accion == 'determinantes':
        return ejecutar_determinante_interfaz(datos)
    if accion == 'teoremas':
        return obtener_teoremas(datos['modulo'])
    if accion in ('basica', 'calculo'):
        return ejecutar_calculo(datos)
    raise ValueError('Operación no reconocida.')
