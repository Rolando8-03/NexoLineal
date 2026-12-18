// Ejecuta el mismo motor Python del servidor sin bloquear la interfaz web.
const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.2/full/";
const REPORTLAB = "reportlab==4.4.9";
const archivosPython = [
  "assets/banco/ejercicios.json",
  "modulos/banco_examen.py",
  "python/banco_lineal.py",
  "python/analisis_sistema.py",
  "python/calculo_basico.py",
  "python/conjuntos.py",
  "python/entrada_datos.py",
  "python/espacios_lineales.py",
  "python/taller_algebra.py",
  "python/taller_matrices.py",
  "python/expresiones_matrices.py",
  "python/familias_matrices.py",
  "python/taller_transformaciones.py",
  "python/estudio_transformaciones.py",
  "python/taller_vectores.py",
  "python/expresiones_vectores.py",
  "python/espacios_vectoriales_entrada.py",
  "python/formas_matriciales.py",
  "python/formato_latex.py",
  "python/metodos_eliminacion.py",
  "python/metodos_ecuaciones.py",
  "python/operaciones_fila.py",
  "python/operaciones_matrices.py",
  "python/relaciones_vectoriales.py",
  "python/vectores.py",
  "modulos/__init__.py",
  "modulos/expresiones_seguras.py",
  "modulos/exportar_iterativos.py",
  "modulos/editor_calculo.py",
  "modulos/calculo_avanzado.py",
  "modulos/factorizacion.py",
  "modulos/metodos_iterativos.py",
  "modulos/metodos_numericos.py",
  "modulos/modulo_determinantes.py",
  "modulos/modulo_lu.py",
  "modulos/modulo_matrices.py",
  "modulos/modulo_sistemas.py",
  "modulos/modulo_vectores.py",
  "modulos/operaciones_web.py",
  "modulos/presentacion_iterativos.py",
  "teoremas/__init__.py",
  "teoremas/resumen_teoremas.py",
];

let pyodide;
let pdfListo = false;
let cola = Promise.resolve();

async function iniciarPython(informar) {
  informar(15, "Cargando Python en el navegador…");
  const fuentes = Promise.all(archivosPython.map(async ruta => {
    const respuesta = await fetch(new URL(`../${ruta}`, self.location.href));
    if (!respuesta.ok) throw new Error(`No se pudo cargar ${ruta} (${respuesta.status}).`);
    return [ruta, await respuesta.text()];
  }));
  const cargarMotor = async () => {
    importScripts(PYODIDE_URL + "pyodide.js");
    return loadPyodide({indexURL: PYODIDE_URL});
  };
  let archivos;
  [pyodide, archivos] = await Promise.all([cargarMotor(), fuentes]);

  informar(80, "Comprobando los módulos matemáticos…");
  const raiz = pyodide.FS.cwd();
  for (const [ruta, codigo] of archivos) {
    const destino = `${raiz}/${ruta}`;
    pyodide.FS.mkdirTree(destino.slice(0, destino.lastIndexOf("/")));
    pyodide.FS.writeFile(destino, codigo, {encoding: "utf8"});
  }
  pyodide.runPython(`
import base64
import importlib
import json
importlib.invalidate_caches()
from modulos.operaciones_web import ejecutar_operacion

def _respuesta_web(datos_json, operacion, progreso):
    try:
        datos = json.loads(datos_json)
        if operacion == "pdf":
            from modulos.exportar_iterativos import crear_pdf_iterativos
            resultado = base64.b64encode(crear_pdf_iterativos(datos)).decode("ascii")
        else:
            resultado = ejecutar_operacion(datos, progreso=progreso)
        return json.dumps({"resultado": resultado}, default=str, allow_nan=False)
    except Exception as error:
        return json.dumps({"error": str(error), "codigo": getattr(error, "codigo", None)})
`);
}

async function ejecutar(operacion, datos, informar) {
  if (operacion === "pdf" && !pdfListo) {
    informar(20, "Cargando las bibliotecas para el PDF…");
    await pyodide.loadPackage(["matplotlib", "micropip", "pillow", "charset-normalizer"]);
    await pyodide.runPythonAsync(`import micropip\nawait micropip.install(${JSON.stringify(REPORTLAB)}, deps=False)`);
    pdfListo = true;
  } else if (datos.accion === "conjuntos") {
    await pyodide.loadPackage(datos.modo === "cantidades" ? ["sympy", "scipy"] : ["sympy"]);
  } else if (datos.accion === "banco_examen" && datos.numero >= 101 && datos.numero <= 125) {
    await pyodide.loadPackage(["numpy", "sympy"]);
  } else if (["numericos", "editor_calculo"].includes(datos.accion)) {
    const paquetes = ["numpy", "sympy"];
    if (datos.opcion === "graficador" && !datos.interactiva) paquetes.push("matplotlib");
    if (datos.opcion === "biseccion" && [undefined, "biseccion"].includes(datos.metodo) &&
        [undefined, "absoluto"].includes(datos.criterio)) paquetes.push("scipy");
    await pyodide.loadPackage(paquetes);
  }
  if (operacion === "pdf") informar(40, "Creando las tablas y los procedimientos…");

  const responder = pyodide.globals.get("_respuesta_web");
  try {
    return JSON.parse(responder(JSON.stringify(datos), operacion, informar));
  } finally {
    responder.destroy();
  }
}

self.onmessage = ({data: {id, operacion, datos}}) => {
  const informar = (porcentaje, mensaje) => postMessage({id, progreso: {porcentaje, mensaje}});
  cola = cola.then(async () => {
    try {
      if (operacion === "iniciar") {
        await iniciarPython(informar);
        postMessage({id});
      } else {
        postMessage({id, ...await ejecutar(operacion, datos, informar)});
      }
    } catch (error) {
      const detalle = error.message || (error.errno == null ? String(error) : `Error de archivos (${error.errno}).`);
      postMessage({id, error: detalle});
    }
  });
};
