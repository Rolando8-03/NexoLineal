
import {cargarScriptLocal, dibujarGrafica, limitacionGrafica, retirarGrafica} from "./sistemas-grafica.js";

const altoPagina = 980;
const esperarPintura = () => new Promise(resolve => requestAnimationFrame(resolve));

function encabezado(texto, principal = false) {
  const nodo = document.createElement(principal ? "h1" : "h2");
  nodo.textContent = texto;
  return nodo;
}

async function imagenGrafica(r, stage) {
  const limitacion = limitacionGrafica(r);
  if (limitacion) return limitacion;
  const grafica = document.createElement("div");
  stage.append(grafica);
  try {
    await dibujarGrafica(grafica, r, {claro: true});
    return await Plotly.toImage(grafica, {format: "png", width: 900, height: 490, scale: 1.4});
  } finally {
    await retirarGrafica(grafica);
    grafica.remove();
  }
}

function prepararBloques(base, imagen) {
  const grupos = [];
  for (const panel of base.querySelectorAll("[data-system-result-panel]")) {
    const tab = base.querySelector(`[aria-controls="${panel.id}"]`);
    grupos.push(encabezado(tab.textContent, true));
    for (const nodo of panel.querySelectorAll("[data-pdf-heading], [data-pdf-group], [data-pdf-block]")) {
      if (nodo.parentElement.closest("[data-pdf-group]")) continue;
      if (nodo.tagName === "SUMMARY") {
        grupos.push(encabezado(nodo.textContent));
        continue;
      }
      const bloque = nodo.cloneNode(true);
      bloque.querySelectorAll("[id]").forEach(el => el.removeAttribute("id"));
      bloque.querySelectorAll("[tabindex]").forEach(el => el.removeAttribute("tabindex"));
      bloque.removeAttribute("tabindex");
      if (nodo.dataset.pdfGroup) bloque.style.setProperty("--sis-columns", nodo.dataset.pdfGroup);
      if (nodo.querySelector("#sistema-grafica")) {
        bloque.querySelector("[data-sis-graph-controls]")?.remove();
        const lugar = bloque.querySelector('[aria-label="Gráfica del conjunto solución"]');
        if (imagen.startsWith("data:image/")) {
          const img = document.createElement("img");
          img.src = imagen;
          img.alt = "Gráfica del conjunto solución";
          lugar.replaceWith(img);
        } else {
          lugar.replaceWith(document.createTextNode(imagen));
        }
      }
      grupos.push(bloque);
    }
    if (panel.dataset.systemResultPanel === "grafica") {
      const conjunto = panel.lastElementChild.cloneNode(true);
      grupos.push(conjunto);
    }
  }
  return grupos;
}

function ajustarBloque(bloque) {
  const zonas = bloque.querySelectorAll(".sis-formula, .sis-horizontal, .math-card, .overflow-x-auto");
  zonas.forEach(zona => {
    if (zona.scrollWidth <= zona.clientWidth || !zona.clientWidth) return;
    const ajuste = (zona.clientWidth - 12) / zona.scrollWidth;
    zona.style.fontSize = `${Number.parseFloat(getComputedStyle(zona).fontSize) * ajuste}px`;
  });
}

async function paginar(stage, bloques) {
  const paginas = [];
  let pagina;
  function nuevaPagina() {
    pagina = document.createElement("div");
    pagina.className = "sis-report-page";
    paginas.push(pagina);
    stage.append(pagina);
  }
  nuevaPagina();
  let titulos = [];
  for (const bloque of bloques) {
    if (bloque.matches("h1, h2")) {
      titulos.push(bloque);
      continue;
    }
    const yaTieneContenido = pagina.childElementCount > 0;
    pagina.append(...titulos, bloque);
    const img = bloque.querySelector("img");
    if (img) await img.decode();
    ajustarBloque(bloque);
    if (yaTieneContenido && pagina.offsetHeight > altoPagina) {
      nuevaPagina();
      pagina.append(...titulos, bloque);
    }
    titulos = [];
  }
  return paginas;
}

export function exportarResultado(base, r, informar) {
  return exportarInforme({
    titulo: "Sistemas lineales", tema: r.metodoEtiqueta || "Gauss y Gauss-Jordan", nombre: "NexoLineal_Sistema_Lineal.pdf",
    preparar: async stage => {
      let imagen;
      try {
        imagen = r.solo_lu ? "" : await imagenGrafica(r, stage);
      } catch (error) {
        imagen = error.message || "No se pudo representar la gráfica en este dispositivo.";
      }
      return prepararBloques(base, imagen);
    },
  }, informar);
}

export async function exportarInforme({titulo, tema, nombre, preparar}, informar) {
  await Promise.all([cargarScriptLocal("html-to-image.js"), cargarScriptLocal("jspdf.umd.min.js"), document.fonts.ready]);
  informar(8, "Preparando el contenido del informe");
  const stage = document.createElement("div");
  stage.className = "sis-report";
  stage.setAttribute("aria-hidden", "true");
  document.body.append(stage);
  try {
    const bloques = await preparar(stage);
    informar(17, "Organizando los resultados y los procedimientos");
    const paginas = await paginar(stage, bloques);
    const {getFontEmbedCSS, toCanvas} = window.htmlToImage;
    const fontEmbedCSS = await getFontEmbedCSS(stage, {preferredFontFormat: "woff2"});
    const {jsPDF} = window.jspdf;
    const pdf = new jsPDF({unit: "mm", format: "a4", compress: true});
    pdf.setProperties({title: "NexoLineal · " + titulo, subject: tema});
    for (const [i, pagina] of paginas.entries()) {
      await esperarPintura();
      const canvas = await toCanvas(pagina, {pixelRatio: 1.6, backgroundColor: "#ffffff", fontEmbedCSS});
      if (i) pdf.addPage();
      pdf.setFontSize(12);
      pdf.setTextColor("#0d405d");
      pdf.text("NexoLineal", 12, 12);
      pdf.setFontSize(9);
      pdf.text(titulo, 198, 12, {align: "right"});
      const ancho = Math.min(186, 251 * canvas.width / canvas.height);
      pdf.addImage(canvas, "PNG", 12, 18, ancho, ancho * canvas.height / canvas.width, undefined, "FAST");
      pdf.text(`${i + 1} / ${paginas.length}`, 198, 286, {align: "right"});
      canvas.width = canvas.height = 0;
      informar(17 + Math.round(77 * (i + 1) / paginas.length), `Páginas generadas: ${i + 1} de ${paginas.length}`);
      pagina.remove();
    }
    informar(96, "Preparando la descarga");
    await esperarPintura();
    await guardarArchivoNexo(pdf.output("blob"), nombre);
    informar(100, "PDF listo");
  } finally {
    stage.remove();
  }
}

export async function exportarPanel(panel, titulo, ejercicio, nombre, informar) {
  return exportarInforme({titulo, tema: ejercicio, nombre, preparar: async () => {
    await panel.graficaLista;
    const copia = panel.cloneNode(true);
    const original = panel.querySelector(".js-plotly-plot");
    const grafica = copia.querySelector(".js-plotly-plot");
    if (original && grafica) {
      const img = document.createElement("img");
      const layout = {...original.layout, paper_bgcolor:"#fff", plot_bgcolor:"#fff",
        font:{...original.layout.font, color:"#132638"}};
      img.src = await Plotly.toImage({data:original.data, layout}, {format:"png", width:710, height:360});
      grafica.replaceWith(img);
    }
    copia.querySelectorAll("button, input, select, .num-acciones, .modebar").forEach(n => n.remove());
    copia.querySelectorAll("details").forEach(d => d.open = true);
    copia.querySelectorAll("[data-num-pdf]").forEach(pestana => pestana.replaceWith(...pestana.children));
    const bloques = [encabezado(ejercicio, true)];
    for (const nodo of [...copia.childNodes]) {
      if (!nodo.textContent.trim() && !nodo.querySelector?.("img,svg") && nodo.nodeName !== "svg") continue;
      const tabla = nodo.querySelector?.("table");
      if (tabla?.tBodies.length) {
        const filas = [...tabla.tBodies[0].rows];
        const ancho = tabla.tHead?.rows[0]?.cells.length ?? filas[0]?.cells.length ?? 0;
        const columnas = Array.from({length:ancho}, (_,i) => i);
        const grupos = [columnas.slice(0,8)];
        // Repetir la columna de identificación conserva la relación entre las partes de la tabla.
        for (let i=8; i<ancho; i+=7) grupos.push([0,...columnas.slice(i,i+7)]);
        tabla.remove();
        const iteraciones = nodo.querySelector(".raiz-sustituciones");
        iteraciones?.remove();
        bloques.push(nodo);
        if (iteraciones) {
          for (const detalle of iteraciones.children) {
            renderizarIteracionRaiz(detalle);
            bloques.push(detalle);
          }
        }
        for (const grupo of grupos) {
          const copiarFila = fila => {
            const copiaFila = fila.cloneNode(false);
            copiaFila.append(...grupo.map(j => fila.cells[j].cloneNode(true)));
            return copiaFila;
          };
          for (let i=0;i<filas.length;i+=16) {
            const seccion = document.createElement("section");
            const t = tabla.cloneNode(false);
            if (tabla.tHead) t.createTHead().append(...Array.from(tabla.tHead.rows,copiarFila));
            t.createTBody().append(...filas.slice(i,i+16).map(copiarFila));
            seccion.append(t);
            bloques.push(seccion);
          }
        }
      } else {
        const seccion = document.createElement("section");
        seccion.append(nodo);
        bloques.push(seccion);
      }
    }
    return bloques;
  }}, informar);
}
