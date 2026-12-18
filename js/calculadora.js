import {cargarScriptLocal} from "./sistemas-grafica.js";
import {iniciarIdentidades} from "./identidades-trigonometricas.js";

const teclas = [
  ["C", "borrar"], ["⌫", "retroceso"], ["(", "("], [")", ")"],
  ["7", "7"], ["8", "8"], ["9", "9"], ["÷", "/"],
  ["4", "4"], ["5", "5"], ["6", "6"], ["×", "*"],
  ["1", "1"], ["2", "2"], ["3", "3"], ["−", "-"],
  ["0", "0"], [".", "."], ["x", "x"], ["+", "+"],
  ["xʸ", "^"], ["√", "sqrt("], ["%", "/100"], ["!", "factorial("],
  ["sin", "sin("], ["cos", "cos("], ["tan", "tan("], ["π", "pi"],
  ["ln", "ln("], ["log", "log("], ["e", "e"], ["eˣ", "e^()"], ["Ans", "Ans"],
  ["d/dx", "d/dx("], ["∫", "integral("], ["lim", "lim(x->"], ["@", " @ "],
];

function formula(latex) {
  return "$$" + escapeHtml(latex) + "$$";
}

function trazarArea(segmento, invertir) {
  const tramos = [];
  let anterior, activo;
  const orientar = y => (invertir ? -y : y) >= 0;
  for (const punto of segmento) {
    if (!activo || (punto[1] !== 0 && activo.positivo !== orientar(punto[1]))) {
      const cruce = anterior && punto[0] !== anterior[0]
        ? [anterior[0] + (punto[0]-anterior[0]) * Math.abs(anterior[1]) /
          (Math.abs(anterior[1])+Math.abs(punto[1])), 0] : null;
      if (cruce) activo.puntos.push(cruce);
      activo = {positivo: orientar(punto[1]), puntos: cruce ? [cruce] : []};
      tramos.push(activo);
    }
    activo.puntos.push(punto);
    anterior = punto;
  }
  return tramos.filter(t => t.puntos.length > 1).map(({positivo, puntos}) => ({
    name: positivo ? "Aporte positivo" : "Aporte negativo",
    x: puntos.map(p => p[0]), y: puntos.map(p => p[1]), mode: "lines",
    line: {width: 0}, fill: "tozeroy", fillcolor: positivo ? "rgba(16,175,122,.32)" : "rgba(237,100,105,.32)",
    legendgroup: positivo ? "positivo" : "negativo", hoverinfo: "skip",
  }));
}

export async function dibujar(panel, datos) {
  await cargarScriptLocal("plotly-gl3d.min.js");
  if (!panel.isConnected) return;
  const zona = panel.querySelector(".calc-plot");
  const colores = ["#3188d3", "#ae6bc5", "#e69639", "#d65460"];
  const ejes = datos.find(serie => serie.ejes)?.ejes ?? ["x","y"];
  const tieneSuperficie = datos.some(serie => serie.tipo === "superficie");
  const intervalo = datos.find(serie => serie.intervalo)?.intervalo;
  const series = datos.flatMap(({nombre, segmentos, tipo}, i) => {
    if (tipo === "superficie") return [{
      name: nombre, type: "surface", showscale: false, opacity: .75,
      x: segmentos.map(fila => fila.map(p => p[0])),
      y: segmentos.map(fila => fila.map(p => p[1])),
      z: segmentos.map(fila => fila.map(p => p[2])),
    }];
    if (tipo === "region") return segmentos.map(p => ({
      name: nombre, x: p.map(v => v[0]), y: p.map(v => v[1]),
      mode: "lines", fill: "toself", line: {color: colores[i], width: 2},
    }));
    return segmentos.flatMap((p, j) => tipo.startsWith("area") ? trazarArea(p, tipo === "area-invertida") : [{
      x: p.map(v => v[0]), y: p.map(v => v[1]), name: nombre,
      mode: tipo === "punto" || p.length === 1 ? "markers" : "lines", marker: {size: 9, color: colores[i]},
      line: {color: colores[i], dash: nombre === "Tangente" ? "dash" : "solid", width: 2},
      legendgroup: nombre, showlegend: j === 0,
    }]);
  });
  const vistos = new Set();
  for (const serie of series.filter(s => s.fill)) {
    serie.showlegend = !vistos.has(serie.legendgroup);
    vistos.add(serie.legendgroup);
  }
  await Plotly.newPlot(zona, series, {
    paper_bgcolor: "transparent", plot_bgcolor: "transparent", font: {color: getComputedStyle(panel).color},
    xaxis: {title: {text:ejes[0]}, gridcolor: "rgba(128,145,170,.28)"},
    yaxis: {title: {text:ejes[1]}, gridcolor: "rgba(128,145,170,.28)"},
    ...(tieneSuperficie ? {scene:{xaxis:{title:ejes[0]},yaxis:{title:ejes[1]},zaxis:{title:ejes[2]}}} : {}),
    legend: {orientation:"h"}, margin: {t: 10, r: 18, b: 55, l: 52},
    shapes: intervalo ? [{type:"rect", xref:"x", yref:"paper", x0:intervalo[0], x1:intervalo[1],
      y0:0, y1:1, fillcolor:"rgba(49,136,211,.12)", line:{width:0}, layer:"below"}] : [],
  }, {responsive: true, displaylogo: false, scrollZoom: true, modeBarButtonsToRemove: ["select2d","lasso2d"]});
  const boton = panel.querySelector(".calc-ampliar");
  boton.onclick = async () => {
    if (document.fullscreenElement === panel) await document.exitFullscreen();
    else await panel.requestFullscreen();
  };
  panel.onfullscreenchange = () => {
    const ampliada = document.fullscreenElement === panel;
    boton.dataset.icon = ampliada ? "reducir-vista" : "ampliar";
    boton.textContent = ampliada ? "Salir de pantalla completa" : "Ampliar gráfica";
    Plotly.Plots.resize(zona);
  };
}

function retirarGrafica(panel) {
  const grafica = panel.querySelector(".calc-plot");
  if (grafica?.data) Plotly.purge(grafica);
}

function renderizar(panel, r, datos) {
  retirarGrafica(panel);
  const grafica = $("#basica-grafica").checked && r.grafica.some(s => s.segmentos.length);
  panel.innerHTML = [
    numTarjeta(r.titulo, formula(r.latex) + (r.texto ? "<p>" + escapeHtml(r.texto) + "</p>" : "")),
    ...r.pasos.map(p => numTarjeta(p.titulo, p.formulas.map(formula).join("") +
      (p.nota ? "<p>" + escapeHtml(p.nota) + "</p>" : ""), "", explicacionResultado(p))),
    grafica ? numTarjeta("Gráfica", '<button class="btn-secundario calc-ampliar" type="button" data-icon="ampliar">Ampliar gráfica</button><div class="calc-plot" aria-label="Gráfica cartesiana"></div>', "calc-grafica") : "",
  ].join("");
  renderMath(panel);
  instalarAyudasResultado(panel);
  const grafico = panel.querySelector(".calc-grafica");
  panel.graficaLista = grafica ? dibujar(grafico, r.grafica).catch(() => {
    grafico.querySelector(".calc-plot").textContent = "No se pudo cargar la gráfica.";
  }) : null;
  agregarPDF(panel, r.titulo, datos.expresion, "NexoLineal_Calculadora.pdf");
}

function iniciarEditor() {
  const entrada = $("#basica-expresion");
  const boton = $("#basica-calcular");
  const panel = $("#basica-resultado");
  const grados = $("#basica-grados");
  const previa = $("#basica-previa");
  const modo = $("#basica-modo");
  const grafica = $("#basica-grafica");
  const bloqueDatos = $("#basica-datos");
  const ajustes = $("#basica-ajustes");
  const ayuda = $("#basica-ayuda-modo");
  const ejemplos = $(".calc-ejemplos");
  const borradores = new Map();
  let modoAnterior = "";
  let ultimoResultado;
  let ans = 0;
  const ayudaPorModo = {
    parcial: ["x^2*y+sin(z)", "Escribí f con variables x, y, z. El orden xy deriva primero respecto de x y luego de y. Las coordenadas van separadas por comas en orden x, y, z, usando las variables presentes."],
    integral2: ["x+y", "Integración cartesiana con límites finitos. Escribí primero los límites de la integral interior. Estos pueden depender de la variable exterior."],
    integral3: ["x+y+z", "Integración cartesiana con límites finitos. La primera fila se integra primero y sus límites pueden depender de las variables de las filas exteriores."],
    edo: ["y'+2y=x", "Usá x como variable independiente, y como incógnita y y' o y'' para las derivadas. Admite primer orden separable o lineal y segundo orden homogéneo con coeficientes constantes."],
    edo_numerica: ["y'=x+y", "Usá una ecuación de primer orden, un punto inicial y un extremo final. Si indicás h, debe dividir la longitud del intervalo. Límite de 500 pasos."],
  };
  const campo = (id, texto, ejemplo = "") =>
    `<label class="num-campo"><span>${texto}</span><input id="${id}" class="input-nexo" placeholder="${ejemplo}" autocomplete="off" spellcheck="false"></label>`;
  const selector = (id, texto, opciones) =>
    `<label class="num-campo"><span>${texto}</span><select id="${id}" class="select-nexo">${opciones.map(([v, t]) =>
      `<option value="${v}">${t}</option>`).join("")}</select></label>`;

  const limpiar = document.createElement("button");
  limpiar.type = "button";
  limpiar.id = "basica-limpiar";
  limpiar.className = "btn-secundario";
  limpiar.dataset.icon = "limpiar";
  limpiar.textContent = "Limpiar";
  boton.insertAdjacentElement("afterend", limpiar);
  limpiar.addEventListener("click", () => {
    ultimoResultado = undefined;
    retirarGrafica(panel);
    panel.replaceChildren();
    entrada.value = "";
    for (const control of document.querySelectorAll("#basica-datos input, #basica-ajustes input")) control.value = "";
    borradores.delete(modo.value);
    actualizar();
    entrada.focus({preventScroll: true});
  });

  function formarCampos() {
    const tipo = modo.value;
    const multiple = tipo.startsWith("integral");
    const numerica = tipo === "edo_numerica";
    const edo = tipo.startsWith("edo");
    const parcial = tipo === "parcial";
    bloqueDatos.innerHTML = multiple ? Array.from({length: Number(tipo.at(-1))}, (_, i) =>
      `<div class="calc-limite mt-2">${selector("variable-"+i, "Variable "+(i+1),
        ["x","y","z"].map(v => [v,v]))}${campo("inferior-"+i,"Límite inferior","0")}${campo("superior-"+i,"Límite superior",i === 0 ? "x o 1" : "1")}</div>`).join("") :
      edo ? `<div class="calc-datos">${campo("edo_x0","Punto inicial x₀","0")}${campo("edo_y0","Valor y(x₀)","1")}
        ${numerica ? campo("edo_xf","Punto final","1") : `<div id="basica-segundo-orden" hidden>${campo("edo_dy0","Valor y′(x₀)","0")}</div>`}</div>` :
      parcial ? `<div class="calc-datos">${campo("punto_parcial","Punto opcional","1, 2")}</div>` : "";
    ajustes.innerHTML = parcial ? `<div class="calc-datos">${campo("orden_parcial","Orden de derivación opcional","xy")}</div>` :
      numerica ? `<div class="calc-datos">${selector("edo_metodo","Método",[["euler","Euler"],["rk4","Runge-Kutta 4"]])}
        ${selector("edo_medida","Dividir intervalo por",[["n","Cantidad de pasos"],["h","Tamaño de paso"]])}${campo("edo_paso","Cantidad de pasos")}</div>` : "";
    bloqueDatos.hidden = !bloqueDatos.innerHTML;
    ajustes.hidden = !ajustes.innerHTML;
    ejemplos.hidden = Boolean(tipo);
    ayuda.hidden = !tipo;
    ayuda.textContent = ayudaPorModo[tipo]?.[1] ?? "";
    grados.labels[0].hidden = Boolean(tipo);
    for (const tecla of $$("#basica-teclas [data-tecla]")) {
      const valor = tecla.dataset.tecla;
      tecla.hidden = ["y", "z", "'"].includes(valor)
        ? !tipo || (valor === "'" && !edo) || (valor === "z" && edo)
        : Boolean(tipo) && ["d/dx(", "integral(", "lim(x->", " @ ", "Ans", "factorial("].includes(valor);
    }
    entrada.placeholder = "Ejemplo: " + (ayudaPorModo[tipo]?.[0] ?? "d/dx(x²) @ 2");
    entrada.labels[0].textContent = edo ? "Ecuación diferencial" : multiple ? "Integrando" : "Expresión matemática";
    if (multiple) Array.from({length:Number(tipo.at(-1))}, (_, i) => {
      $("#variable-"+i).value = (tipo === "integral2" ? ["y","x"] : ["z","y","x"])[i];
    });
    if (numerica) {
      $("#edo_paso").value = "10";
      $("#edo_medida").addEventListener("change", actualizarPaso);
    }
  }

  function actualizarPaso() {
    const porPaso = $("#edo_medida").value === "h";
    $("#edo_paso").labels[0].querySelector("span").textContent = porPaso ? "Magnitud del paso h" : "Cantidad de pasos";
  }

  function leerDatos() {
    const extras = Object.fromEntries([...bloqueDatos.querySelectorAll("input"), ...ajustes.querySelectorAll("input, select")]
      .map(control => [control.id, control.value]));
    const datos = {accion:"editor_calculo", expresion:entrada.value, ans, grados:grados.checked,
      modo_avanzado:modo.value, mostrar_grafica:grafica.checked, ...extras};
    if (modo.value.startsWith("integral")) {
      datos.limites_multiples = Array.from({length:Number(modo.value.at(-1))}, (_, i) => ({
        variable:$("#variable-"+i).value, inferior:$("#inferior-"+i).value, superior:$("#superior-"+i).value,
      }));
    }
    return datos;
  }

  function restaurarCampos(datos) {
    formarCampos();
    entrada.value = datos.expresion ?? "";
    for (const control of [...bloqueDatos.querySelectorAll("input"), ...ajustes.querySelectorAll("input, select")]) {
      if (Object.hasOwn(datos,control.id)) control.value = datos[control.id];
    }
    datos.limites_multiples?.forEach(({variable, inferior, superior}, i) => {
      $("#variable-"+i).value = variable;
      $("#inferior-"+i).value = inferior;
      $("#superior-"+i).value = superior;
    });
    if (modo.value === "edo_numerica") actualizarPaso();
    actualizar();
  }
  const actualizar = () => {
    const texto = entrada.value.trim().replaceAll("**","^").replaceAll("*","\\cdot ")
      .replaceAll("²","^{2}").replaceAll("³","^{3}").replaceAll("->","\\to ")
      .replace(/\^\(([^()]*)\)/g, "^{$1}");
    const segundoOrden = $("#basica-segundo-orden");
    if (segundoOrden) segundoOrden.hidden = !/y(?:['′]{2}|″)/.test(entrada.value);
    previa.hidden = !texto;
    if (texto && typeof katex !== "undefined") katex.render(texto, previa, {throwOnError: false, trust: false});
  };
  async function calcular() {
    if (boton.disabled) return;
    const datos = leerDatos();
    const coincide = () => Object.entries(leerDatos()).every(([clave, valor]) =>
      ["ans","mostrar_grafica"].includes(clave) || JSON.stringify(valor) === JSON.stringify(datos[clave]));
    setBusy(boton, true, "Resolviendo…");
    try {
      const r = await ejecutarTema(datos);
      if (!coincide()) return;
      if (Number.isFinite(r.valor)) ans = r.valor;
      ultimoResultado = {r, datos};
      renderizar(panel, r, datos);
      registrarEjercicio("basica", datos, r.titulo + " · " + datos.expresion.slice(0, 60));
    } catch (error) {
      if (coincide()) {
        ultimoResultado = undefined;
        retirarGrafica(panel);
        panel.textContent = error.message || String(error);
      }
    } finally {
      setBusy(boton, false);
    }
  }
  entrada.addEventListener("input", actualizar);
  modo.addEventListener("change", () => {
    const siguiente = modo.value;
    modo.value = modoAnterior;
    borradores.set(modoAnterior, leerDatos());
    modo.value = siguiente;
    modoAnterior = siguiente;
    ultimoResultado = undefined;
    retirarGrafica(panel);
    panel.replaceChildren();
    restaurarCampos(borradores.get(siguiente) ?? {});
  });
  grafica.addEventListener("change", () => {
    if (ultimoResultado) renderizar(panel, ultimoResultado.r, ultimoResultado.datos);
  });
  $("#basica-form").addEventListener("submit", e => {
    e.preventDefault();
    void calcular();
  });
  for (const [etiqueta, valor] of [...teclas, ["y","y"], ["z","z"], ["′","\u0027"]]) {
    const tecla = document.createElement("button");
    tecla.type = "button";
    tecla.className = "btn-secundario";
    tecla.textContent = etiqueta;
    tecla.dataset.tecla = valor;
    tecla.hidden = ["y", "z", "'"].includes(valor);
    tecla.title = valor === "borrar" ? "Borrar todo" : valor === "retroceso" ? "Borrar" : "Insertar " + etiqueta;
    tecla.onclick = () => {
      if (valor === "borrar") entrada.value = "";
      else if (valor === "retroceso") {
        const inicio = entrada.selectionStart;
        const fin = entrada.selectionEnd;
        entrada.setRangeText("", inicio === fin ? Math.max(0, inicio-1) : inicio, fin, "end");
      } else entrada.setRangeText(valor, entrada.selectionStart, entrada.selectionEnd, "end");
      if (valor === "e^()") entrada.setSelectionRange(entrada.selectionStart - 1, entrada.selectionStart - 1);
      actualizar();
      entrada.focus({preventScroll: true});
    };
    $("#basica-teclas").append(tecla);
  }
  for (const ejemplo of $$("[data-calculo-ejemplo]")) ejemplo.onclick = () => {
    entrada.value = ejemplo.dataset.calculoEjemplo;
    actualizar();
    entrada.focus();
  };
  document.addEventListener("nexo:vista", ({detail}) => {
    if (detail !== "basica") return;
    void panel.graficaLista?.then(() => {
      const zona = panel.querySelector(".calc-plot");
      if (zona?.data && zona.offsetWidth) return Plotly.Plots.resize(zona);
    }).catch(() => {});
  });
  document.addEventListener("nexo:recuperar", ({detail:{vista, datos}}) => {
    if (vista !== "basica" && vista !== "calculo") return;
    let expresion = datos.expresion;
    if (vista === "calculo") {
      expresion = datos.operacion === "derivar" ? "d/dx(" + expresion + ")" :
        "integral(" + expresion + (datos.operacion === "definida" ? ", " + datos.inferior + ", " + datos.superior : "") + ")";
    }
    if (datos.punto) expresion += " @ " + datos.punto;
    if (vista === "basica" && datos.inferior && datos.superior && /^(∫|integral)/i.test(expresion)) {
      const f = expresion.replace(/^(∫|integral)\s*|\s*dx\s*$/gi, "");
      expresion = "integral(" + f + ", " + datos.inferior + ", " + datos.superior + ")";
    }
    modo.value = datos.modo_avanzado ?? "";
    modoAnterior = modo.value;
    grafica.checked = Boolean(datos.mostrar_grafica);
    restaurarCampos({...datos, expresion});
    grados.checked = Boolean(datos.grados);
    ans = Number(datos.ans) || 0;
    actualizar();
    void calcular();
  });
}

iniciarEditor();
iniciarIdentidades();
