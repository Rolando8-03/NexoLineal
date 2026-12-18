"""Empaqueta la aplicación y las dependencias del motor de Python para uso local."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2, copytree, rmtree
from urllib.request import urlopen

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ / "distribucion" / "web"
PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.26.2/full/"
PAQUETES = ("numpy", "sympy", "matplotlib", "micropip", "pillow", "charset-normalizer", "scipy")


def obtener(url):
    with urlopen(url, timeout=90) as respuesta:
        return respuesta.read()


def descargar(nombre, url, firma=None):
    datos = obtener(url)
    if firma and sha256(datos).hexdigest() != firma:
        raise ValueError(f"SHA-256 incorrecto para {nombre}")
    (WEB / "runtime" / "pyodide" / nombre).write_bytes(datos)


def copiar():
    if WEB.exists():
        rmtree(WEB)
    WEB.mkdir()
    copy2(RAIZ / "index.html", WEB)
    for nombre in ("assets", "css", "js", "modulos", "python", "teoremas"):
        origen = RAIZ / nombre
        copytree(origen, WEB / nombre, ignore=lambda _, archivos: {"__pycache__"}.intersection(archivos))
    (WEB / "runtime" / "pyodide").mkdir(parents=True)


def empacar_motor():
    lock = obtener(PYODIDE + "pyodide-lock.json")
    (WEB / "runtime" / "pyodide" / "pyodide-lock.json").write_bytes(lock)
    paquetes = json.loads(lock)["packages"]
    trabajo = [(nombre, PYODIDE + nombre, None) for nombre in (
        "pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip",
    )]
    pendientes = list(PAQUETES)
    incluidos = set()
    while pendientes:
        nombre = pendientes.pop()
        if nombre in incluidos:
            continue
        paquete = paquetes[nombre]
        archivo = paquete["file_name"]
        trabajo.append((archivo, PYODIDE + archivo, paquete["sha256"]))
        pendientes.extend(paquete["depends"])
        incluidos.add(nombre)
    metadata = json.loads(obtener("https://pypi.org/pypi/reportlab/4.4.9/json"))
    wheel = next(a for a in metadata["urls"] if a["filename"].endswith("none-any.whl"))
    trabajo.append((wheel["filename"], wheel["url"], wheel["digests"]["sha256"]))
    with ThreadPoolExecutor(max_workers=5) as descarga:
        list(descarga.map(lambda archivo: descargar(*archivo), trabajo))
    motor = WEB / "js" / "motor-python-worker.js"
    contenido = motor.read_text(encoding="utf8")
    anterior = f'const PYODIDE_URL = "{PYODIDE}";'
    if anterior not in contenido:
        raise ValueError("Actualizar la versión de Pyodide usada en el empaquetado.")
    contenido = contenido.replace(anterior, 'const PYODIDE_URL = new URL("../runtime/pyodide/", self.location.href).href;')
    contenido = contenido.replace(
        'const REPORTLAB = "reportlab==4.4.9";',
        'const REPORTLAB = PYODIDE_URL + ' + json.dumps(wheel["filename"]) + ';',
    )
    motor.write_text(contenido, encoding="utf8")


if __name__ == "__main__":
    copiar()
    empacar_motor()
