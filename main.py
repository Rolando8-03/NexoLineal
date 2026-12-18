"""Inicia los menús de consola o la ventana gráfica de NexoLineal.
Integra los módulos de Álgebra Lineal y Métodos Numéricos.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""

import sys
from pathlib import Path
from modulos import modulo_matrices
from modulos.consola import menu_principal

def obtener_ruta_recurso(nombre_recurso):
    """Recibe el nombre de un recurso y devuelve su ruta local o empaquetada."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        ruta_base = Path(sys._MEIPASS)
    else:
        ruta_base = Path(__file__).resolve().parent

    return ruta_base / nombre_recurso

def iniciar_aplicacion():
    """Crea e inicia la ventana principal. Sin argumentos."""

    from Programa8_Grupo4 import main as iniciar_programa8
    # La misma interfaz se sirve con Python local, sin depender de pywebview.
    sys.argv = [sys.argv[0]]
    iniciar_programa8()

if __name__ == "__main__":
    try:
        if "--gui" in sys.argv:
            iniciar_aplicacion()
        else:
            menu_principal()
    except (EOFError, KeyboardInterrupt):
        print("\nHasta luego.")


