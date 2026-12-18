// app.js
// Interfaz Tailwind + SweetAlert2 de NexoLineal.

const $ = (selector, base = document) => base.querySelector(selector);
const $$ = (selector, base = document) => Array.from(base.querySelectorAll(selector));

const contenidoSelector = '<button type="button"><selectedcontent></selectedcontent></button>';

const SwalNexo = Swal.mixin({
  background: "#0b1728",
  color: "#e2e8f0",
  confirmButtonColor: "#2196f3",
  cancelButtonColor: "#334155",
});

const ToastNexo = Swal.mixin({
  toast: true,
  position: "bottom-end",
  showConfirmButton: false,
  timer: 1900,
  timerProgressBar: true,
  background: "#0b1728",
  color: "#e2e8f0",
});

function escapeHtml(valor) {
  return String(valor ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatFrac(valor) {
  const texto = String(valor ?? "0");
  if (!texto.includes("/")) return texto;
  const [n, d] = texto.split("/");
  const signo = n.startsWith("-") !== d.startsWith("-") ? "-" : "";
  return `${signo}\\frac{${n.replace(/^-/, "")}}{${d.replace(/^-/, "")}}`;
}

function matrixLatex(matriz, aumentada = false, celda = formatFrac) {
  if (!matriz || !matriz.length) return "\\begin{pmatrix}\\end{pmatrix}";
  const filas = matriz
    .map((fila, i) => fila.map((valor, j) => celda(valor, i, j)).join(" & "))
    .join(" \\\\ ");

  if (!aumentada) {
    return `\\begin{pmatrix}${filas}\\end{pmatrix}`;
  }

  const n = matriz[0].length - 1;
  return `\\left[\\begin{array}{${"c".repeat(n)}|c}${filas}\\end{array}\\right]`;
}

function vectorLatex(vector) {
  return `\\begin{pmatrix}${(vector || []).map(formatFrac).join(" \\\\ ")}\\end{pmatrix}`;
}

function renderMath(base = document) {
  if (typeof renderMathInElement !== "function") return;
  renderMathInElement(base, {
    delimiters: [
      { left: "$$", right: "$$", display: true },
      { left: "$", right: "$", display: false },
    ],
    throwOnError: false,
    trust: contexto => contexto.command === "\\htmlClass" && contexto.class === "sis-pivote",
  });
}

function cardTitulo(etiqueta, titulo, descripcion = "") {
  return `
    <div>
      <p class="text-xs font-bold uppercase tracking-[.18em] text-sky-400">${escapeHtml(etiqueta)}</p>
      <h2 class="mt-1 text-xl font-black text-white">${escapeHtml(titulo)}</h2>
      ${descripcion ? `<p class="mt-2 text-sm leading-6 text-slate-400">${escapeHtml(descripcion)}</p>` : ""}
    </div>`;
}

function setBusy(boton, activo, textoActivo = "Procesando…") {
  if (!boton) return;
  if (!boton.dataset.textoNormal) boton.dataset.textoNormal = boton.textContent.trim();
  boton.disabled = activo;
  boton.textContent = activo ? textoActivo : boton.dataset.textoNormal;
}

// Los iconos viven en assets/iconos. Cada botón conserva su texto accesible;
// cambiar la imagen no requiere modificar el código de los cálculos.
function mostrarError(error, titulo = "No se pudo completar la operación") {
  SwalNexo.fire({
    icon: "error",
    title: titulo,
    text: error?.message || String(error),
  });
}

// NAVEGACIÓN PRINCIPAL

let vistaActual = "inicio";

function desplazarEjercicio(elemento) {
  const hoja = elemento.closest("#contenido-mesa");
  if (hoja) {
    const y = elemento.getBoundingClientRect().top - hoja.getBoundingClientRect().top + hoja.scrollTop;
    hoja.scrollTo({top: y, behavior: "instant"});
  } else elemento.scrollIntoView({block: "start"});
}

function abrirVista(nombre, animar = false) {
  const anterior = vistaActual;
  vistaActual = nombre;
  let activa;
  for (const vista of $$("[data-vista]")) {
    const visible = vista.dataset.vista.split(" ").includes(nombre);
    vista.classList.toggle("hidden", !visible);
    vista.classList.remove("entrada-suave");
    if (visible) activa = vista;
  }
  if (animar && activa && anterior !== nombre) activa.classList.add("entrada-suave");
  window.scrollTo({top: 0, behavior: "instant"});
  document.dispatchEvent(new CustomEvent("nexo:vista", {detail: nombre}));
  return activa;
}

// SISTEMAS LINEALES

function crearMatrizVacia(filas, columnas) {
  return Array.from({ length: filas }, () => Array(columnas).fill(""));
}

function ajustarMatriz(matriz, filas, columnas) {
  const nueva = crearMatrizVacia(filas, columnas);
  for (let i = 0; i < Math.min(filas, matriz.length); i++) {
    for (let j = 0; j < Math.min(columnas, matriz[i]?.length || 0); j++) {
      nueva[i][j] = matriz[i][j];
    }
  }
  return nueva;
}

function parseFracValor(valor) {
  if (typeof valor === "number") return valor;
  const texto = String(valor ?? "0");
  const partes = texto.split("/");
  if (partes.length === 1) return Number(partes[0]);
  return Number(partes[0]) / Number(partes[1]);
}

function fracAbsValor(valor) {
  return String(valor ?? "0").replace(/^-/, "");
}

function operacionFilaLatex(op = {}) {
  const tipo = op.tipo;
  if (tipo === "inicial") return "[A\\mid b]";
  if (tipo === "inicial_matriz") return "A";
  if (tipo === "retomar") return "\\text{Se retoma la matriz escalonada obtenida con Gauss.}";

  if (tipo === "pivote") {
    const fila = Number(op.fila) + 1;
    const columna = Number(op.columna) + 1;
    const valor = formatFrac(op.valor);
    const nombre = op.aumentada ? "la columna aumentada" : `la columna ${columna}`;
    return `p=${valor},\\quad \\text{pivote seleccionado en ${nombre}, fila }F_{${fila}}`;
  }

  if (tipo === "intercambio") {
    return `F_{${Number(op.fila_a) + 1}}\\leftrightarrow F_{${Number(op.fila_b) + 1}}`;
  }

  if (tipo === "mcm") {
    const fila = Number(op.fila) + 1;
    return `\\operatorname{mcm}=${op.multiplo},\\qquad F_{${fila}}\\leftarrow ${op.multiplo}F_{${fila}}`;
  }

  if (tipo === "normalizacion") {
    const fila = Number(op.fila) + 1;
    return `F_{${fila}}\\leftarrow \\left(${formatFrac(op.constante)}\\right)F_{${fila}}`;
  }

  if (tipo === "combinacion") {
    const destino = Number(op.destino) + 1;
    const origen = Number(op.origen) + 1;
    const k = formatFrac(op.k);
    const fila = String(op.k).startsWith("-")
      ? `F_{${destino}}\\leftarrow F_{${destino}}-\\left(${formatFrac(fracAbsValor(op.k))}\\right)F_{${origen}}`
      : `F_{${destino}}\\leftarrow F_{${destino}}+\\left(${k}\\right)F_{${origen}}`;

    if (op.p !== undefined && op.b !== undefined) {
      return `k=-\\dfrac{b}{p}=-\\dfrac{\\left(${formatFrac(op.b)}\\right)}{\\left(${formatFrac(op.p)}\\right)}=${k},\\qquad ${fila}`;
    }
    return fila;
  }

  return "\\text{Operación elemental por filas}";
}

function agregarPDF(panel, titulo, ejercicio, nombre) {
  panel.querySelector("[data-descargar-panel]")?.remove();
  const boton = document.createElement("button");
  boton.type = "button";
  boton.dataset.descargarPanel = "";
  boton.className = "btn-secundario";
  boton.dataset.icon = "pdf-sistema";
  boton.textContent = "Exportar a PDF";
  panel.append(boton);
  boton.onclick = async () => {
    setBusy(boton,true,"Preparando el informe…");
    try {
      const {exportarPanel} = await import("./sistemas-pdf.js");
      await exportarPanel(panel,titulo,ejercicio,nombre,(p,m) => {boton.textContent = m + " · " + p + "%";});
    } catch (e) { mostrarError(e); }
    finally {setBusy(boton,false);}
  };
}

document.addEventListener("nexo:tema", () => {
  if (typeof Plotly === "undefined") return;
  for (const zona of document.querySelectorAll(".calc-plot, #num-traza")) {
    if (zona.data) Plotly.relayout(zona, {"font.color": getComputedStyle(zona.parentElement).color});
  }
});
