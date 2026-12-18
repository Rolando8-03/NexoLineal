"""Instala los recursos nativos y usa la versión del paquete para Android."""
import json
from pathlib import Path
from shutil import copy2

from PIL import Image

RAIZ = Path(__file__).resolve().parent
APP = RAIZ / "android" / "app"
VERSION = json.loads((RAIZ / "package.json").read_text())["version"]
JAVA = APP / "src/main/java/ni/edu/nexolineal"

for archivo in ("MainActivity.java", "GuardarArchivo.java"):
    copy2(RAIZ / archivo, JAVA)

ruta_gradle = APP / "build.gradle"
gradle = ruta_gradle.read_text()
major, minor, patch = map(int, VERSION.split("."))
gradle = gradle.replace("versionCode 1", f"versionCode {major * 10000 + minor * 100 + patch}", 1)
gradle = gradle.replace('versionName "1.0"', f'versionName "{VERSION}"', 1)
ruta_gradle.write_text(gradle)

res = APP / "src/main/res"
with Image.open(RAIZ.parent / "assets/icono.ico") as original:
    imagen = original.convert("RGBA")
    for densidad, dimensiones in {"mdpi":48, "hdpi":72, "xhdpi":96, "xxhdpi":144, "xxxhdpi":192}.items():
        destino = res / f"mipmap-{densidad}"
        icono = imagen.resize((dimensiones, dimensiones), Image.Resampling.LANCZOS)
        for nombre in ("ic_launcher.png", "ic_launcher_round.png"):
            icono.save(destino / nombre)
for recurso in res.glob("mipmap-anydpi*/ic_launcher*.xml"):
    recurso.unlink()
