"""Despacha las preguntas de álgebra lineal de la interfaz."""

from espacios_lineales import reunir_incisos
import espacios_vectoriales_entrada as nueva_entrada
from familias_matrices import determinante_e_inversa, operacion_principal, producto_matriz_vector
from estudio_transformaciones import estudiar
import taller_matrices as matrices
import taller_transformaciones as transformaciones
import taller_vectores as vectores


PAGINAS = {
    "vectores": {
        "propiedades_algebraicas": (nueva_entrada.vectores_del_ejercicio, "completo"),
        "independencia": (nueva_entrada.vectores_del_ejercicio, "completo"),
        "analisis_vectores": (nueva_entrada.vectores_del_ejercicio, "completo"),
        "expresion": (nueva_entrada.expresion, "calcular"),
        "espacio": (nueva_entrada.espacio, "auto generadores ecuaciones parametros"),
        "operaciones": (vectores.operaciones, "norma escalar suma resta distancia punto angulo proyeccion cruz todo combinaciones"),
        "geometria": (vectores.geometria, "recta plano"),
        "generadores": (vectores.generadores, "combinacion independencia base todo parametro polinomios"),
        "subespacios": (vectores.subespacios, "ecuaciones generadores ortogonal ortonormal"),
        "propiedades": (vectores.propiedades_ax, "ax"),
    },
    "matrices": {
        "expresion": (operacion_principal, "evaluar"),
        "determinante_inversa": (determinante_e_inversa, "completo"),
        "matriz_vector": (producto_matriz_vector, "completo"),
        "operaciones": (matrices.operaciones, "suma resta escalar producto transpuesta potencia todo propiedad"),
        "reduccion": (matrices.reduccion, "reduccion fila columna nulo todo clasificar"),
        "determinante": (matrices.determinante_inversa, "determinante inversa ambos sistema propiedades"),
        "bloques": (matrices.bloques, "suma resta producto"),
    },
    "transformaciones": {
        "estudio": (estudiar, "completo"),
        "definir": (transformaciones.es_transformacion, "evaluar"),
        "analisis": (transformaciones.es_transformacion, "nucleo imagen clasificacion preimagen todo"),
        "coordenadas": (transformaciones.coordenadas, "coordenadas cambio matriz"),
        "composicion": (transformaciones.composicion, "componer rotacion reflexion proyeccion escala"),
    },
}


def ejecutar_taller(datos):
    """Valida la selección y ejecuta únicamente el cálculo solicitado."""
    grupo = PAGINAS.get(datos.get("pagina"), {}).get(datos.get("grupo"))
    if grupo is None or datos.get("opcion") not in grupo[1].split():
        raise ValueError("Elige un cálculo disponible.")
    if datos["grupo"] == "determinante" and datos["opcion"] != "propiedades" and datos.get("metodo") not in {
        "determinante": ("reduccion", "cofactores", "sarrus", "comparar"),
        "inversa": ("gauss", "adjunta", "comparar"),
        "ambos": ("gauss", "adjunta", "comparar"),
        "sistema": ("cramer", "inversa"),
    }[datos["opcion"]]:
        raise ValueError("Elige un método disponible.")
    if "incisos" not in datos:
        return grupo[0](datos)
    campos = {
        ("vectores", "operaciones", "combinaciones"): {"u", "v", "coeficientes"},
        ("vectores", "generadores", "independencia"): {"vectores"},
        ("matrices", "reduccion", "clasificar"): {"A"},
    }.get((datos["pagina"], datos["grupo"], datos["opcion"]))
    incisos = datos["incisos"]
    if (campos is None or not isinstance(incisos, list) or not 1 <= len(incisos) <= 8
            or any(not isinstance(v, dict) or set(v) != campos for v in incisos)):
        raise ValueError("Revisa los datos de los incisos.")
    resultados = []
    for i, valores in enumerate(incisos, 1):
        try:
            resultados.append(grupo[0]({**datos, **valores}))
        except ValueError as error:
            raise ValueError(f"Inciso {i}. {error}") from error
    return reunir_incisos(resultados)
