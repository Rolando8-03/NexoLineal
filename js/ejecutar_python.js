// Conecta la interfaz con el motor local o con Python en el navegador.
let motorPythonLocal = false;
let motorWeb = null;
let pythonListo = false;
let inicializacion = null;
let proximoId = 0;
const solicitudes = new Map();

function pythonEstaListo() {
  return pythonListo;
}

function detenerMotorWeb(error) {
  motorWeb?.terminate();
  motorWeb = null;
  for (const solicitud of solicitudes.values()) solicitud.reject(error);
  solicitudes.clear();
}

function enviarAlMotor(operacion, datos, informar) {
  if (!motorWeb) {
    motorWeb = new Worker(new URL("js/motor-python-worker.js", document.baseURI));
    motorWeb.onerror = evento => {
      const error = new Error(evento.message || "No se pudo ejecutar Python en el navegador.");
      detenerMotorWeb(error);
      if (pythonListo) {
        pythonListo = false;
        inicializacion = null;
        inicializarPython();
      }
    };
    motorWeb.onmessage = ({data: respuesta}) => {
      const solicitud = solicitudes.get(respuesta.id);
      if (!solicitud) return;
      if (respuesta.progreso) {
        solicitud.informar?.(respuesta.progreso.porcentaje, respuesta.progreso.mensaje);
        return;
      }
      solicitudes.delete(respuesta.id);
      if ("error" in respuesta) {
        const error = new Error(respuesta.error);
        error.codigo = respuesta.codigo;
        solicitud.reject(error);
      } else {
        solicitud.resolve(respuesta.resultado);
      }
    };
  }
  const id = ++proximoId;
  return new Promise((resolve, reject) => {
    solicitudes.set(id, {resolve, reject, informar});
    motorWeb.postMessage({id, operacion, datos});
  });
}

async function detectarPythonLocal() {
  const equipoLocal = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname);
  if (!equipoLocal || !["/", "/index.html"].includes(location.pathname)) return false;
  try {
    const respuesta = await fetch("/api/status", {cache: "no-store"});
    return respuesta.ok && (await respuesta.json()).python_local === true;
  } catch {
    return false;
  }
}

function inicializarPython() {
  if (inicializacion) return inicializacion;

  const barra = document.getElementById("barra-carga");
  const texto = document.getElementById("texto-carga");
  const contenedor = document.getElementById("contenedor-carga");
  const reintentar = document.getElementById("reintentar-carga");
  const informar = (porcentaje, mensaje) => {
    texto.textContent = mensaje;
    barra.style.width = `${porcentaje}%`;
  };

  contenedor.style.display = "";
  reintentar.hidden = true;
  texto.classList.remove("text-rose-300");
  informar(0, "Inicializando Python…");

  inicializacion = Promise.resolve().then(async () => {
    try {
      if (location.protocol === "file:") {
        throw new Error("Abrí NexoLineal en GitHub Pages o desde un servidor HTTP local.");
      }
      motorPythonLocal = await detectarPythonLocal();
      if (!motorPythonLocal) await enviarAlMotor("iniciar", null, informar);
      pythonListo = true;
      informar(100, "NexoLineal está listo.");
      contenedor.style.display = "none";
      window.dispatchEvent(new CustomEvent("nexolineal-python-listo"));
    } catch (error) {
      detenerMotorWeb(error);
      inicializacion = null;
      texto.classList.add("text-rose-300");
      informar(0, `No se pudo cargar Python. ${error.message}`);
      reintentar.hidden = false;
    }
  });
  return inicializacion;
}

async function respuestaPythonLocal(ruta, datos) {
  const respuesta = await fetch(ruta, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(datos),
  });
  if (!respuesta.ok) {
    const salida = await respuesta.json();
    const error = new Error(salida.error || "No se pudo completar la operación.");
    error.codigo = salida.codigo;
    throw error;
  }
  return respuesta;
}

async function ejecutarTema(datos, informar) {
  if (!pythonEstaListo()) throw new Error("El motor de Python no está listo.");
  if (motorPythonLocal) {
    const respuesta = await respuestaPythonLocal("/api/calcular", datos);
    return (await respuesta.json()).resultado;
  }
  return enviarAlMotor("calcular", datos, informar);
}

async function ejecutarConProgreso(datos, informar) {
  if (!motorPythonLocal) return ejecutarTema(datos, informar);
  const respuesta = await respuestaPythonLocal("/api/" + datos.accion, datos);
  const lector = respuesta.body.pipeThrough(new TextDecoderStream()).getReader();
  let pendiente = "";
  let resultado = null;
  try {
    while (true) {
      const {value = "", done} = await lector.read();
      const lineas = (pendiente + value).split("\n");
      pendiente = done ? "" : lineas.pop();
      for (const linea of lineas) {
        if (!linea.trim()) continue;
        const evento = JSON.parse(linea);
        if (evento.tipo === "progreso") informar(evento.porcentaje, evento.mensaje);
        if (evento.tipo === "resultado") resultado = evento.resultado;
        if (evento.tipo === "error") {
          const error = new Error(evento.error);
          error.codigo = evento.codigo;
          throw error;
        }
      }
      if (done) break;
    }
  } finally {
    await lector.cancel();
  }
  if (!resultado) throw new Error("La respuesta del cálculo quedó incompleta.");
  return resultado;
}

async function obtenerPDFIterativos(datos, informar) {
  if (motorPythonLocal) {
    const respuesta = await respuestaPythonLocal("/api/iterativos/pdf", datos);
    return respuesta.blob();
  }
  const base64 = await enviarAlMotor("pdf", datos, informar);
  const bytes = Uint8Array.from(atob(base64), caracter => caracter.charCodeAt(0));
  return new Blob([bytes], {type: "application/pdf"});
}

window.addEventListener("DOMContentLoaded", () => {
  document.getElementById("reintentar-carga").addEventListener("click", inicializarPython);
  inicializarPython();
});
