import {cargarScriptLocal, dibujarGrafica, retirarGrafica} from "./sistemas-grafica.js";

const colores = ["#55c6f6", "#ffc679", "#77e3be", "#d8a9fa", "#ed9cb0", "#a4cbff"];
const claros = ["#146192", "#a25902", "#007459", "#80459d", "#982a50", "#3b5897"];
const ejes = ["x₁", "x₂", "x₃"];

function trazas(panel, claro) {
  return panel.trazos.flatMap(({nombre, puntos, tipo}, i) => {
    const n = panel.dimension;
    const color = (claro ? claros : colores)[i % colores.length];
    const num = j => puntos.map(p => parseFracValor(p[j] ?? 0));
    const x = num(0), y = num(1);
    const datos = {name: nombre, x, y, type: n === 3 ? "scatter3d" : "scatter"};
    if (n === 3) datos.z = num(2);
    if (tipo === "plano") {
      return [{...datos, type: "mesh3d", i: [0, 0], j: [1, 2], k: [2, 3], opacity: .37, color, showlegend: true}];
    }
    const vector = tipo === "vector";
    const punto = tipo === "punto";
    const marcador = {size: punto ? 7 : [0, 7], color};
    if (vector && n <= 2) {
      marcador.symbol = ["circle", "arrow"];
      marcador.angleref = "previous";
      marcador.size = [0, 12];
    }
    return [{...datos, mode: punto ? "markers" : vector ? "lines+markers" : "lines",
      ...(tipo === "region" ? {fill: "toself", opacity: .42} : {}),
      marker: marcador, line: {width: n === 3 ? 5 : 2.5, color, dash: tipo === "contorno" ? "dot" : "solid"}}];
  });
}

function diseno(panel, claro, exportacion) {
  const fondo = claro ? "#ffffff" : "#0b1524";
  const tinta = claro ? "#132638" : "#dbe9fa";
  const linea = claro ? "#d2deea" : "#2d4158";
  const eje = i => ({title: {text: (panel.ejes ?? ejes)[i]}, gridcolor: linea, zerolinecolor: linea, color: tinta});
  const n = panel.dimension;
  const plano = {
    xaxis: eje(0),
    ...(n === 1 ? {shapes: [{type: "line", xref: "paper", x0: 0, x1: 1, y0: 0, y1: 0,
      line: {color: linea, width: 2}, layer: "below"}]} : {}),
    yaxis: {...eje(1), ...(n === 1 ? {visible: false, range: [-1, 1]} : {scaleanchor: "x", scaleratio: 1})},
  };
  const espacio = {scene: {xaxis: eje(0), yaxis: eje(1), zaxis: eje(2), aspectmode: "data"}};
  return {
    ...(n === 3 ? espacio : plano), paper_bgcolor: fondo, plot_bgcolor: fondo, font: {color: tinta},
    margin: {t: 18, l: 48, r: 18, b: 55},
    ...(exportacion ? {width: 710, height: 400} : {}),
    legend: {orientation: "h", y: -.18},
  };
}

export async function dibujarAlgebra(elemento, panel, exportacion = false) {
  if (panel.sistema) return dibujarGrafica(elemento, panel.sistema, exportacion ? {claro: true} : {});
  await cargarScriptLocal("plotly-gl3d.min.js");
  if (!elemento.isConnected || (!elemento.offsetWidth && !exportacion)) return;
  const claro = exportacion || document.documentElement.dataset.tema === "claro";
  if (elemento.data && elemento.dataset.temaGrafica === String(claro)) return Plotly.Plots.resize(elemento);
  if (elemento.data) Plotly.purge(elemento);
  elemento.dataset.temaGrafica = String(claro);
  await Plotly.newPlot(elemento, trazas(panel, claro), diseno(panel, claro, exportacion), {
    responsive: !exportacion, displaylogo: false, displayModeBar: !exportacion, scrollZoom: !exportacion,
    modeBarButtonsToRemove: ["select2d", "lasso2d"],
  });
}

export function liberarAlgebra(elemento, panel) {
  if (panel.sistema) return retirarGrafica(elemento);
  if (elemento.data) Plotly.purge(elemento);
}
