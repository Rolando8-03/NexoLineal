
const scripts = new Map();

export function cargarScriptLocal(nombre) {
  if (scripts.has(nombre)) return scripts.get(nombre);
  const tarea = new Promise((resolver, rechazar) => {
    const script = document.createElement("script");
    script.src = new URL(`../assets/vendor/${nombre}`, import.meta.url);
    script.addEventListener("load", resolver, {once: true});
    script.addEventListener("error", () => {
      script.remove();
      rechazar(new Error(`No se pudo cargar ${nombre}.`));
    }, {once: true});
    document.head.append(script);
  }).catch(error => {
    scripts.delete(nombre);
    throw error;
  });
  scripts.set(nombre, tarea);
  return tarea;
}

const graficas = new WeakMap();
const nombreEjes = ["x₁", "x₂", "x₃"];
const nombres = [
  ["Punto", "Recta"],
  ["Punto", "Recta", "Plano completo"],
  ["Punto", "Recta", "Plano", "Espacio completo"],
];
const radio = 6;
const color = "#18b5d8";

function sumar(punto, ...desplazamientos) {
  return punto.map((x, i) =>
    desplazamientos.reduce((suma, [t, direccion]) => suma + t * direccion[i], x));
}

function normalizar(vector) {
  const maximo = Math.max(...vector.map(Math.abs));
  const escalado = vector.map(v => v / maximo);
  const longitud = Math.hypot(...escalado);
  return escalado.map(v => v / longitud);
}

function coordenadas(puntos, n) {
  return {
    x: puntos.map(p => p[0]),
    y: puntos.map(p => p[1] ?? 0),
    ...(n === 3 ? {z: puntos.map(p => p[2])} : {}),
  };
}

function traza(puntos, n, modo, nombre) {
  return {
    type: n === 3 ? "scatter3d" : "scatter",
    mode: modo,
    name: nombre,
    ...coordenadas(puntos, n),
    text: puntos.map(p => p.map((v, i) => `${nombreEjes[i]} = ${Number(v.toPrecision(7))}`).join("<br>")),
    hovertemplate: "%{text}<extra>%{fullData.name}</extra>",
    line: {color, width: 5},
    marker: {size: n === 3 ? 6 : 12, color},
  };
}

function malla(puntos, volumen) {
  return {
    type: "mesh3d",
    ...coordenadas(puntos, 3),
    i: volumen ? [0, 0, 4, 4, 0, 0, 3, 3, 0, 0, 1, 1] : [0, 0],
    j: volumen ? [1, 2, 5, 6, 1, 5, 2, 6, 3, 7, 2, 6] : [1, 2],
    k: volumen ? [2, 3, 6, 7, 5, 4, 6, 7, 7, 4, 6, 5] : [2, 3],
    hovertemplate: "x₁ = %{x:.5g}<br>x₂ = %{y:.5g}<br>x₃ = %{z:.5g}<extra></extra>",
    flatshading: true,
    color,
    opacity: volumen ? 0.19 : 0.5,
  };
}


const coloresEcuaciones = ["#a68bd5", "#dca565", "#84a7c8", "#c68ea3", "#82b2a1", "#a5a478"];

function normalizarEcuaciones(r, n) {
  return r.A.map((fila, i) => {
    const a = fila.map(parseFracValor);
    const b = parseFracValor(r.b[i]);
    const maximo = Math.max(...a.map(Math.abs));
    if (!a.every(Number.isFinite) || !Number.isFinite(b)) {
      throw new Error("Los coeficientes exceden la precisión disponible para la gráfica.");
    }
    if (!maximo) return {redundante: r.b[i] === "0", i};
    const relativa = a.map(v => v / maximo);
    const norma = Math.hypot(...relativa);
    const distancia = r.tipo === "inconsistente" ? b / maximo / norma : 0;
    if (!Number.isFinite(distancia)) throw new Error("Una ecuación queda fuera de la escala de la gráfica.");
    return {normal: relativa.map(v => v / norma).slice(0, n), distancia, i};
  });
}

function combinacionesDeExtremos(axes, margen) {
  return axes.reduce((puntos, j) =>
    puntos.flatMap(coords => [[...coords, -margen[j]], [...coords, margen[j]]]), [[]]);
}

function corteConVentana(normal, distancia, margen) {
  const n = normal.length;
  const puntos = [];
  const tolerancias = margen.map(v => v * 1e-9);
  for (const [eje, coef] of normal.entries()) {
    if (coef === 0) continue;
    const otros = [...normal.keys()].filter(j => j !== eje);
    for (const valores of combinacionesDeExtremos(otros, margen)) {
      const resto = otros.reduce((suma, j, k) => suma + normal[j] * valores[k], 0);
      const valor = (distancia - resto) / coef;
      if (Math.abs(valor) > margen[eje] + tolerancias[eje] || !Number.isFinite(valor)) continue;
      const punto = [...valores.slice(0, eje), valor, ...valores.slice(eje)];
      if (!puntos.some(p => p.every((x, j) => Math.abs(x - punto[j]) < tolerancias[j]))) puntos.push(punto);
    }
  }
  return puntos;
}

function ordenarPoligono(puntos, normal) {
  const eje = normal.findIndex(v => Math.abs(v) === Math.max(...normal.map(Math.abs)));
  const [a, b] = [0, 1, 2].filter(i => i !== eje);
  const centro = puntos[0].map((_, i) => puntos.reduce((suma, p) => suma + p[i] / puntos.length, 0));
  const fase = p => Math.atan2(p[b] - centro[b], p[a] - centro[a]);
  return puntos.sort((p, q) => fase(p) - fase(q));
}

function trazasEcuaciones(ecuaciones, n, p, margen) {
  return ecuaciones.flatMap(({normal, distancia, i, redundante}) => {
    const colorEcuacion = coloresEcuaciones[i % coloresEcuaciones.length];
    const nombre = `E${i + 1}`;
    const base = {name: nombre, meta: "ecuacion", showlegend: true};
    if (!normal) {
      return [{...base, name: nombre + (redundante ? " · identidad" : " · contradicción"),
        type: n === 3 ? "scatter3d" : "scatter", mode: "markers", x: [null], y: [null],
        ...(n === 3 ? {z: [null]} : {}), marker: {color: colorEcuacion}}];
    }
    const corte = corteConVentana(normal, distancia, margen);
    if (corte.length < n) return [];
    const ordenado = n === 3 ? ordenarPoligono(corte, normal) : corte;
    const puntos = ordenado.map(v => sumar(p, [1, v]));
    if (n === 3) {
      const caras = puntos.slice(2).map((_, j) => j + 2);
      return [{
        ...base, type: "mesh3d", ...coordenadas(puntos, n),
        i: caras.map(() => 0), j: caras.map(k => k - 1), k: caras,
        flatshading: true, opacity: .26, color: colorEcuacion,
        hovertemplate: nombre + "<br>x₁ = %{x:.5g}<br>x₂ = %{y:.5g}<br>x₃ = %{z:.5g}<extra></extra>",
      }];
    }
    return [{
      ...traza(puntos, n, n === 1 ? "markers" : "lines", nombre), ...base,
      line: {color: colorEcuacion, width: 2, dash: ["solid", "dash", "dot"][i % 3]},
      marker: {color: colorEcuacion, size: 12, symbol: "diamond-open", line: {width: 2}},
    }];
  });
}

export function mostrarEcuaciones(elemento, mostrar) {
  if (!elemento.data) return;
  const indices = elemento.data.flatMap((t, i) => t.meta === "ecuacion" ? [i] : []);
  if (indices.length) void Plotly.restyle(elemento, {visible: mostrar}, indices);
}

function figura(r, claro) {
  const n = r.numero_variables;
  const p = r.solucion_particular?.map(parseFracValor) ?? Array(n).fill(0);
  const d = (r.direcciones ?? []).map(v => normalizar(v.map(parseFracValor)));
  if (![...p, ...d.flat()].every(Number.isFinite)) {
    throw new Error("Las coordenadas exceden la precisión disponible para la gráfica.");
  }
  const escala = p.map(x => Math.max(radio, Math.abs(x) * 0.015));
  const ecuaciones = normalizarEcuaciones(r, n);
  const desplazamientos = ecuaciones.flatMap(e => e.normal ? [Math.abs(e.distancia)] : []);
  const alcance = Math.max(...escala, ...desplazamientos);
  const margen = escala.map(v => Math.max(v, alcance * 1.25));
  const tipo = r.tipo === "inconsistente" ? "Sin solución" : nombres[n - 1][d.length];
  const datos = trazasEcuaciones(ecuaciones, n, p, margen);
  if (r.tipo !== "inconsistente") {
    if (d.length === 1) {
      datos.push(traza([sumar(p, [-alcance, d[0]]), p, sumar(p, [alcance, d[0]])], n, "lines", tipo));
    } else if (n === 2 && d.length === 2) {
      const [a, b] = escala;
      const cuadro = [[-a, -b], [a, -b], [a, b], [-a, b], [-a, -b]].map(v => sumar(p, [1, v]));
      datos.push({...traza(cuadro, n, "lines", tipo), fill: "toself", fillcolor: "rgba(24,181,216,.25)", hoveron: "fills", hovertemplate: tipo + "<extra></extra>"});
    } else if (n === 3 && d.length === 2) {
      const [u, v] = d;
      datos.push({...malla([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) =>
        sumar(p, [a * alcance, u], [b * alcance, v])), false), name: tipo, showlegend: true});
    } else if (n === 3 && d.length === 3) {
      const [a, b, c] = escala;
      datos.push({...malla([[-a, -b, -c], [a, -b, -c], [a, b, -c], [-a, b, -c],
        [-a, -b, c], [a, -b, c], [a, b, c], [-a, b, c]].map(v => sumar(p, [1, v])), true), name: tipo, showlegend: true});
    }
    datos.push(traza([p], n, "markers", d.length ? "Solución particular" : "Solución única"));
  }

  const fondo = claro ? "#ffffff" : "#0a1525";
  const texto = claro ? "#24364b" : "#b9cee3";
  const guias = claro ? "#d8e1ed" : "#253b53";
  const ejes = p.map((x, i) => ({
    title: {text: nombreEjes[i]},
    range: [x - margen[i], x + margen[i]],
    gridcolor: guias, zerolinecolor: guias, linecolor: guias,
    backgroundcolor: fondo, showbackground: true,
  }));
  const diseno = {
    paper_bgcolor: fondo, plot_bgcolor: fondo,
    margin: {t: 35, r: 18, b: 80, l: 56},
    font: {color: texto, size: 13},
    showlegend: true,
    legend: {orientation: "h", y: -.22, itemclick: false, itemdoubleclick: false},
    annotations: [{text: `${tipo} en R${["¹", "²", "³"][n - 1]}`, showarrow: false,
      x: 0.02, y: 1.04, xref: "paper", yref: "paper", xanchor: "left"}],
    dragmode: n === 3 ? "orbit" : "pan",
  };
  if (n === 3) {
    diseno.scene = {xaxis: ejes[0], yaxis: ejes[1], zaxis: ejes[2], bgcolor: fondo, aspectmode: "cube"};
  } else {
    diseno.xaxis = n === 2 ? {...ejes[0], constrain: "domain"} : ejes[0];
    diseno.yaxis = n === 2 ? {...ejes[1], scaleanchor: "x", scaleratio: 1, constrain: "domain"}
      : {range: [-1, 1], showticklabels: false, showgrid: false, fixedrange: true, zerolinecolor: guias};
  }
  return {datos, diseno};
}

export function limitacionGrafica(r) {
  return r.numero_variables > 3 ? "La gráfica está disponible para sistemas en R¹, R² y R³." : "";
}

export async function dibujarGrafica(elemento, r, opciones = {}) {
  const limitacion = limitacionGrafica(r);
  if (limitacion) {
    elemento.textContent = limitacion;
    return;
  }
  const claro = opciones.claro ?? document.documentElement.dataset.tema === "claro";
  if (graficas.has(elemento) && elemento.dataset.temaGrafica !== String(claro)) {
    await retirarGrafica(elemento);
  }
  if (graficas.has(elemento)) {
    await graficas.get(elemento);
    if (!opciones.claro && elemento.offsetWidth) await Plotly.Plots.resize(elemento);
    return;
  }
  const tarea = (async () => {
    await cargarScriptLocal("plotly-gl3d.min.js");
    if (!elemento.isConnected) return;
    if (!elemento.offsetWidth && !opciones.claro && !opciones.permitirOculta) return;
    const {datos, diseno} = figura(r, claro);
    elemento.dataset.temaGrafica = String(claro);
    if (opciones.claro) Object.assign(diseno, {width: 900, height: 490});
    await Plotly.newPlot(elemento, datos, diseno, {
      responsive: !opciones.claro, displaylogo: false, scrollZoom: !opciones.claro,
      displayModeBar: !opciones.claro, locale: "es",
      modeBarButtonsToRemove: ["select2d", "lasso2d"],
    });
  })();
  graficas.set(elemento, tarea);
  try {
    await tarea;
    if (!elemento.data) graficas.delete(elemento);
  } catch (error) {
    graficas.delete(elemento);
    throw error;
  }
}

export async function retirarGrafica(elemento) {
  const tarea = graficas.get(elemento);
  if (!tarea) return;
  graficas.delete(elemento);
  await tarea.catch(() => {});
  if (elemento.data) Plotly.purge(elemento);
}
