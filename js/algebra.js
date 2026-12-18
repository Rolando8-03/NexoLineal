import {actualizarEjercicio} from "./historial-algebra.js";
import {camposAdicionales, paginas, usaEntradaTransformacion} from "./algebra-configuracion.js";
import {esFamiliaMatrices, prepararEntradaMatrices} from "./entrada-matrices.js";
import {prepararEntradaTransformaciones} from "./entrada-transformaciones.js";
import {esOpcionPrincipalVectores, prepararEntradaVectores, usaEntradaVectorial} from "./entrada-vectores.js";

const secciones = [
  ["resumen", "Resumen", "matrices"], ["procedimiento", "Procedimiento", "escalonar"],
  ["solucion", "Solución", "comprobar"], ["analisis", "Análisis", "matrices"], ["grafica", "Gráfica", "grafica-sistema"],
];
const esperarPintura = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
const escapar = escapeHtml;
const memoria = "nexolineal_algebra_matrices_v1";

function leerMatricesGuardadas() {
  try {
    const datos = JSON.parse(localStorage.getItem(memoria));
    if (datos) return datos;
    const anterior = JSON.parse(localStorage.getItem("nexolineal_matrices_v2"));
    if (!anterior) return {};
    const nuevo = {c: anterior.c, d: anterior.d};
    for (const [letra, m] of Object.entries(anterior.matrices ?? {})) {
      if (m.valores?.some(fila => fila.some(celda => String(celda).trim()))) {
        nuevo[letra] = m.valores.map(fila => fila.map(v => String(v).trim() || "?").join(" ")).join("\n");
      }
    }
    return nuevo;
  } catch {
    return {};
  }
}

function campoHTML(campo, valor, prefijo, ancho = false) {
  const id = prefijo + "-" + campo.nombre;
  const ayuda = campo.ayuda ? '<small class="alg-ayuda" id="' + id + '-ayuda">' + escapar(campo.ayuda) + '</small>' : "";
  const attrs = 'id="' + id + '" name="' + campo.nombre + '" data-dato' +
    (ayuda ? ' aria-describedby="' + id + '-ayuda"' : "");
  const placeholder = ' placeholder="' + escapar(campo.ejemplo ?? "") + '"';
  let elemento;
  if (campo.opciones) {
    elemento = '<select class="select-nexo" ' + attrs + '>' + contenidoSelector + campo.opciones.map(([v, texto]) =>
      '<option value="' + escapar(v) + '"' + (v === valor ? ' selected' : '') + '>' + escapar(texto) + '</option>').join("") + '</select>';
  } else if (campo.tipo === "filas") {
    elemento = '<textarea class="input-nexo font-mono" rows="3" maxlength="1800" spellcheck="false" ' +
      attrs + placeholder + (campo.opcional ? "" : " required") + '>' + escapar(valor) + '</textarea>';
  } else {
    elemento = '<input class="input-nexo font-mono" type="text" ' + attrs + placeholder +
      ' value="' + escapar(valor) + '" maxlength="110" autocomplete="off" spellcheck="false"' +
      (campo.opcional ? "" : " required") + '>';
  }
  return '<label class="alg-campo' + (ancho ? ' ancho' : '') + '" for="' + id + '">' +
    '<span>' + escapar(campo.etiqueta) + (campo.opcional ? ' <small>(opcional)</small>' : '') +
    '</span>' + elemento + ayuda + '</label>';
}

function fichaHTML(item, tono = "") {
  const formula = expresion => '<div class="sis-formula">$$' + escapar(expresion) + '$$</div>';
  const ayuda = item.ayuda || (item.fila ? "Aplica la operación indicada por filas para conservar el sistema equivalente." : "");
  return '<article class="sis-result-card' + (item.formulas.some(f => f.length > 170) ? ' alg-ancho' : '') +
    '"' + (tono ? ' data-tono="' + tono + '"' : "") + ' data-sis-help="' + escapar(explicacionResultado(item)) + '" tabindex="0">' +
    '<h3>' + escapar(item.titulo) + '</h3>' +
    (item.fila ? formula(operacionFilaLatex(item.fila)) : "") + item.formulas.map(formula).join("") +
    (item.nota ? '<p class="text-sm">' + escapar(item.nota) + '</p>' : '') +
    (ayuda ? '<details class="alg-explicacion"><summary>Cómo se obtiene</summary><p>' + escapar(ayuda) + '</p></details>' : '') +
    (item.desarrollo?.length ? '<details class="alg-desarrollo" data-desarrollo-pdf>' +
      '<summary>Desarrollo entrada por entrada</summary>' + item.desarrollo.map(f => fichaHTML(f)).join("") + '</details>' : '') +
    '</article>';
}

function panelesGrafica(r) {
  if (!r.grafica) return [];
  return r.grafica.paneles ?? [{titulo: "Representación geométrica", ...r.grafica}];
}

function iniciarPagina(pagina, base) {
  const config = paginas[pagina];
  const grupos = [...config.grupos];
  let revisionEntrada = 0;
  const incisosPorOperacion = {};
  const limiteIncisos = 8;
  const ajustes = {};
  let datos = pagina === "matrices" ? leerMatricesGuardadas() : {};
  const opciones = {};
  let activo = pagina === "vectores" ? "analisis_vectores" : config.grupos[0].valor;
  let resultado = null;
  let moduloGrafica;
  const prefijo = "alg-" + pagina;
  const resolver = '<button type="submit" class="btn-primario" data-icon="' + config.icono + '">Realizar operación</button>';
  const ejemplo = '<button type="button" class="btn-secundario" data-icon="ejemplo" data-ejemplo>Cargar ejemplo</button>';
  base.innerHTML =
    '<form><fieldset class="sis-layout"><article class="sis-card sis-input-card">' +
    '<header class="sis-card-header">' +
    '<div><h2>Entrada</h2><p>' + config.subtitulo + '</p></div></header>' +
    '<div class="alg-entradas"></div></article>' +
    '<aside class="sis-card sis-controls"><header class="sis-card-header">' +
    '<div><h2>Configuración</h2><p>Elige el cálculo y completa sus datos.</p></div></header>' +
    '<div class="alg-controles"></div><p data-error-entrada role="alert"></p><div class="sis-actions">' +
    (pagina === "transformaciones" ? ejemplo +
      '<button type="button" class="btn-secundario" data-icon="limpiar" data-limpiar>Limpiar</button>' + resolver : resolver + ejemplo) +
    '</div></aside>' + (pagina === "transformaciones" ?
      '<div class="sis-card alg-ampliacion" data-ampliacion-transformacion hidden><div data-opciones-transformacion></div>' +
      '<div data-herramientas-transformacion></div></div>' : "") +
    '</fieldset></form><section class="alg-resultados sis-card" aria-label="Resultados" hidden></section>';
  const form = base.querySelector("form");
  const contenedor = base.querySelector(".alg-resultados");
  const entradaVectores = pagina === "vectores" ? prepararEntradaVectores(base, form, editar) : null;
  const entradaMatrices = pagina === "matrices" ? prepararEntradaMatrices(base, form, datos) : null;
  const entradaTransformaciones = pagina === "transformaciones" ? prepararEntradaTransformaciones(base, form) : null;
  const esEstudio = () => pagina === "transformaciones" && activo === "estudio";
  const entradaPersonalizada = () => {
    if (activo === "estudio" && entradaTransformaciones) return entradaTransformaciones;
    if (entradaMatrices && esFamiliaMatrices(activo)) return entradaMatrices;
    return usaEntradaVectorial(activo) ? entradaVectores : null;
  };


  function guardar() {
    if (pagina !== "matrices") return;
    try {
      localStorage.setItem(memoria, JSON.stringify(datos));
    } catch {
      // El ejercicio también funciona con almacenamiento deshabilitado.
    }
  }

  function prepararCampos() {
    const grupo = grupos.find(g => g.valor === activo);
    const op = grupo.opciones.find(o => o.valor === opciones[activo]) ?? grupo.opciones[0];
    opciones[activo] = op.valor;
    const clave = activo + "/" + op.valor;
    const settings = ajustes[clave] ??= {};
    const valor = campo => (campo.opciones ? campo.opciones[0][0] : campo.ejemplo) ?? "";
    for (const campo of op.controles) {
      if (campo.opciones) settings[campo.nombre] ??= valor(campo);
    }
    if (pagina === "transformaciones" && usaEntradaTransformacion(activo, op.valor)) {
      ajustes.transformacion ??= {modo: "matriz", dimension: "2"};
      settings.modo = ajustes.transformacion.modo;
      settings.dimension = ajustes.transformacion.dimension;
    }
    if (activo === "determinante") settings.eje ??= "auto";
    const extra = camposAdicionales(pagina, activo, op.valor, settings);
    const campos = [...extra.campos, ...op.campos];
    const controles = [...op.controles, ...extra.controles];
    for (const campo of controles) {
      if (campo.opciones) settings[campo.nombre] ??= valor(campo);
      else datos[campo.nombre] ??= valor(campo);
    }
    const incisos = op.repetible ? incisosPorOperacion[clave] ??= [{...datos}] : null;
    return {grupo, op, settings, campos, controles, incisos};
  }

  function editar(foco) {
    const {grupo, op, settings, campos, controles, incisos} = prepararCampos();
    const esVector = Boolean(entradaVectores);
    const estudio = esEstudio();
    form.classList.toggle("transformaciones-estudio", estudio);
    if (entradaTransformaciones) {
      const ampliacion = form.querySelector("[data-ampliacion-transformacion]");
      ampliacion.hidden = !estudio;
      if (!estudio) for (const panel of ampliacion.children) panel.replaceChildren();
      form.querySelector("[data-limpiar]").hidden = !estudio;
      form.querySelector('[type="submit"]').textContent = estudio ? "Resolver ejercicio" : "Realizar operación";
    }
    const selectorGrupo = {nombre: "grupo", etiqueta: "Tema", opciones: grupos.map(g => [g.valor, g.etiqueta])};
    const selectorOp = {nombre: "opcion", etiqueta: "¿Qué quieres calcular?", opciones: grupo.opciones.map(o => [o.valor, o.etiqueta])};
    const personalizada = entradaPersonalizada();
    const panelControles = base.querySelector(".alg-controles");
    const familia = esVector ? esOpcionPrincipalVectores : entradaMatrices ? esFamiliaMatrices : null;
    let selectorPrincipal = "";
    let selectorAdicional = "";
    if (familia) {
      const principales = grupos.filter(g => familia(g.valor)).map(g => [g.valor, g.etiqueta]);
      const principal = familia(activo);
      selectorPrincipal = campoHTML({nombre: "grupo", etiqueta: "¿Qué quieres calcular?",
        opciones: principal ? principales : [["", "Elige un cálculo"], ...principales]}, principal ? activo : "", prefijo, true);
      const extras = grupos.filter(g => !familia(g.valor)).map(g => [g.valor, g.etiqueta]);
      selectorAdicional = '<details class="ancho"' + (principal ? '' : ' open') + '><summary>Herramientas adicionales</summary>' +
        campoHTML({nombre: "herramienta_" + pagina, etiqueta: "Herramienta",
          opciones: [["", "Elige una herramienta"], ...extras]}, principal ? "" : activo, prefijo, true) + '</details>';
    }
    panelControles.innerHTML = selectorPrincipal + (personalizada || familia ? "" : campoHTML(selectorGrupo, activo, prefijo, true)) +
      (!personalizada && grupo.opciones.length > 1 ? campoHTML(selectorOp, op.valor, prefijo, true) : "") +
      (personalizada ? personalizada.controles(activo, op.valor) : controles.map(campo => campoHTML(campo,
        (campo.opciones ? settings : datos)[campo.nombre], prefijo,
        campo.opciones?.some(([, t]) => t.length > 24) || campo.nombre === "modo")).join("")) + selectorAdicional;
    if (personalizada) {
      const especiales = familia ? [] : grupos.filter(g =>
        g.valor !== activo && !["reduccion","determinante","definir","analisis"].includes(g.valor));
      if (especiales.length) {
        const lista = campoHTML({...selectorGrupo, etiqueta:"Herramienta", opciones:[[activo, grupo.etiqueta], ...especiales.map(g => [g.valor,g.etiqueta])]}, activo, prefijo);
        const herramientas = '<details class="ancho"><summary>Herramientas adicionales</summary>' + lista + '</details>';
        personalizada.dibujar();
        if (estudio) form.querySelector("[data-herramientas-transformacion]").innerHTML = herramientas;
        else panelControles.insertAdjacentHTML("beforeend", herramientas);
      } else personalizada.dibujar();
    }
    else {
      const entradas = base.querySelector(".alg-entradas");
      if (incisos) {
        entradas.innerHTML = incisos.map((valores, i) => `<fieldset class="alg-inciso ancho" data-inciso="${i}">
          ${incisos.length > 1 ? '<legend>Inciso ' + (i + 1) + '</legend>' : ""}
          ${campos.map(campo => campoHTML(campo, valores[campo.nombre] ?? "", prefijo + "-" + i,
            campo.tipo === "filas" || campos.length === 1)).join("")}
          ${incisos.length > 1 ? '<button type="button" class="btn-secundario" data-icon="limpiar" data-quitar-inciso>Quitar inciso</button>' : ""}
        </fieldset>`).join("") + `<button type="button" class="btn-secundario ancho" data-icon="otro-sistema"
          data-anadir-inciso ${incisos.length >= limiteIncisos ? "disabled" : ""}>Añadir inciso</button>`;
      } else {
        entradas.innerHTML = campos.map(campo =>
          campoHTML(campo, datos[campo.nombre] ?? "", prefijo, campo.tipo === "filas" || campos.length === 1)).join("");
      }
    }
    if (foco) (document.getElementById(prefijo + "-" + foco) ?? form.querySelector('[name="' + foco + '"]'))?.focus({preventScroll: true});
  }

  function marcarPendiente() {
    if (!entradaTransformaciones || !resultado || contenedor.hidden) return;
    contenedor.dataset.pendiente = "true";
    const estado = contenedor.querySelector("[data-estado-resultado]");
    estado.hidden = false;
    estado.textContent = "Datos editados. Resuelve el ejercicio para actualizar estos resultados.";
    contenedor.querySelector("[data-pdf]").disabled = true;
  }

  form.querySelector("[data-limpiar]")?.addEventListener("click", () => {
    if (!esEstudio()) return;
    revisionEntrada++;
    liberarGraficas();
    resultado = null;
    contenedor.hidden = true;
    contenedor.replaceChildren();
    entradaTransformaciones.limpiar();
    editar("definicion");
  });

  form.addEventListener("click", ({target}) => {
    const boton = target.closest("[data-anadir-inciso], [data-quitar-inciso]");
    if (!boton) return;
    const {incisos} = prepararCampos();
    const quitar = boton.closest("[data-inciso]");
    const indice = quitar ? Number(quitar.dataset.inciso) : incisos.length;
    if (quitar) incisos.splice(indice, 1);
    else incisos.push({});
    editar();
    form.querySelector(`[data-inciso="${Math.min(indice, incisos.length - 1)}"] [data-dato]`).focus();
  });

  form.addEventListener("input", ({target}) => {
    marcarPendiente();
    if (!target.matches("input[data-dato], textarea[data-dato]")) return;
    const inciso = target.closest("[data-inciso]");
    if (inciso) {
      prepararCampos().incisos[Number(inciso.dataset.inciso)][target.name] = target.value;
      return;
    }
    datos[target.name] = target.value;
    guardar();
  });
  form.addEventListener("change", ({target}) => {
    marcarPendiente();
    if (!target.matches("select[data-dato]")) return;
    if (["grupo", "herramienta_vectores", "herramienta_matrices"].includes(target.name)) {
      if (!target.value) { editar(target.name); return; }
      activo = target.value;
    }
    else if (target.name === "opcion") opciones[activo] = target.value;
    else {
      const {settings} = prepararCampos();
      settings[target.name] = target.value;
      if (ajustes.transformacion && usaEntradaTransformacion(activo, opciones[activo])) {
        ajustes.transformacion[target.name] = target.value;
      }
    }
    editar(target.name);
  });
  base.querySelector("[data-ejemplo]").addEventListener("click", () => {
    const personalizada = entradaPersonalizada();
    if (personalizada) {
      personalizada.ejemplo();
      editar();
      marcarPendiente();
      return;
    }
    const {campos, controles, settings, incisos} = prepararCampos();
    if (incisos) {
      incisos.splice(0, incisos.length, Object.fromEntries(campos.map(c => [c.nombre, c.ejemplo])));
      editar();
      return;
    }
    for (const campo of [...campos, ...controles]) {
      if (!campo.opciones) datos[campo.nombre] = campo.ejemplo;
    }
    if (pagina === "transformaciones" && ajustes.transformacion && usaEntradaTransformacion(activo, opciones[activo])) {
      ajustes.transformacion.dimension = "2";
      if (settings.modo === "imagenes") datos.base_imagenes = "";
    }
    if (pagina === "vectores" && activo === "subespacios" && opciones[activo] === "ecuaciones") settings.dimension = "3";
    if (pagina === "transformaciones" && activo === "composicion" && ["reflexion", "proyeccion"].includes(opciones[activo])) {
      settings.eje = "1";
    }
    guardar();
    editar();
    marcarPendiente();
  });

  form.addEventListener("submit", async evento => {
    evento.preventDefault();
    let aviso = base.querySelector("[data-error-entrada]");
    if (!aviso) { aviso = document.createElement("p"); aviso.dataset.errorEntrada = ""; aviso.setAttribute("role","alert"); form.append(aviso); }
    aviso.textContent = "";
    const {op, grupo, settings, campos, controles, incisos} = prepararCampos();
    const valores = {};
    for (const campo of [...campos, ...controles]) {
      valores[campo.nombre] = campo.opciones ? settings[campo.nombre] : datos[campo.nombre] ?? "";
    }
    const boton = form.querySelector('[type="submit"]');
    setBusy(boton, true, "Calculando…");
    form.querySelector("fieldset").disabled = true;
    let campoInvalido;
    const revision = revisionEntrada;
    try {
      const entrada = entradaPersonalizada()?.solicitud() ?? (incisos
        ? {incisos: incisos.map(v => Object.fromEntries(campos.map(({nombre}) => [nombre, v[nombre] ?? ""])))}
        : valores);
      const solicitud = {accion: "algebra", pagina, grupo: grupo.valor, opcion: op.valor, ...entrada};
      const calculado = await ejecutarTema(solicitud);
      if (revision !== revisionEntrada) return;
      liberarGraficas();
      contenedor.replaceChildren();
      resultado = calculado;
      mostrarResultados(op.etiqueta);
      registrarEjercicio(pagina, solicitud, op.etiqueta);
    } catch (error) {
      if (revision !== revisionEntrada) return;
      const nombre = error.message?.match(/(?:escalar |vector )(\b[vc]\d+\b)/i)?.[1];
      const campo = form.elements.namedItem(nombre || "expresion") || form.querySelector("[name=definicion], [name=expresion_matricial], textarea, input");
      const aviso = base.querySelector("[data-error-entrada]");
      aviso.textContent = error.message;
      campo?.insertAdjacentElement("afterend", aviso);
      campoInvalido = campo;

    } finally {
      setBusy(boton, false);
      form.querySelector("fieldset").disabled = false;
      campoInvalido?.focus();
    }
  });

  function restaurarEntrada(d) {
    const grupo = grupos.find(g => g.valor === d.grupo);
    if (!grupo?.opciones.some(o => o.valor === d.opcion)) return false;
    revisionEntrada++;
    const {accion, pagina: _pagina, grupo: id, opcion, incisos, ...valores} = d;
    activo = id;
    opciones[activo] = opcion;
    if (grupo.opciones.find(o => o.valor === opcion).repetible) {
      incisosPorOperacion[activo + "/" + opcion] = Array.isArray(incisos) && incisos.length
        ? incisos.map(v => ({...v})) : [{...valores}];
    }
    const personalizada = entradaPersonalizada();
    if (personalizada) personalizada.recuperar(d);
    else {
      Object.assign(datos, valores);
      Object.assign(ajustes[activo + "/" + opcion] ??= {}, valores);
    }
    if (pagina === "transformaciones" && usaEntradaTransformacion(activo, opcion)) {
      ajustes.transformacion = {modo: d.modo, dimension: d.dimension};
    }
    liberarGraficas();
    contenedor.replaceChildren();
    resultado = null;
    contenedor.hidden = true;
    form.hidden = false;
    editar();
    return true;
  }

  document.addEventListener("nexo:recuperar", ({detail}) => {
    if (detail.vista !== pagina) return;
    if (restaurarEntrada(actualizarEjercicio({...detail.datos, pagina}))) form.requestSubmit();
  });

  document.addEventListener("nexo:ejemplo-taller", ({detail}) => {
    if (detail !== "vectores" || pagina !== "vectores") return;
    restaurarEntrada({
      grupo: "expresion", opcion: "calcular", expresion: "punto(v1,v2)", escalares: [],
      vectores: [{dimension: 2, valor: "(1,3)"}, {dimension: 2, valor: "(3,1)"}],
    });
  });

  document.addEventListener("nexo:precargar", ({detail: {e, datos: valores}}) => {
    if (vistaActual !== pagina || rutasGuia[e.operacion] !== pagina) return;
    const entrada = entradaAlgebraGuia(e, valores);
    if (entrada) restaurarEntrada(entrada);
  });

  let activarGrafica;
  document.addEventListener("nexo:tema", () => {
    if (base.offsetWidth && !contenedor.hidden && contenedor.querySelector('[data-panel="grafica"]:not([hidden])')) {
      void activarGrafica?.("grafica");
    }
  });

  function liberarGraficas() {
    if (!moduloGrafica) return;
    const graficas = panelesGrafica(resultado ?? {});
    contenedor.querySelectorAll("[data-plot]").forEach(el =>
      moduloGrafica.liberarAlgebra(el, graficas[Number(el.dataset.plot)]));
  }

  function mostrarResultados(tema) {
    const r = resultado;
    const estudio = esEstudio();
    const graficas = panelesGrafica(r);
    const paneles = {};
    let tabs;
    if (r.pestanas_matrices) {
      tabs = r.pestanas_matrices.map(([id, etiqueta, fichas]) => {
        paneles[id] = fichas;
        return [id, etiqueta, "matrices"];
      });
    } else if (estudio) {
      paneles.linealidad = r.linealidad;
      paneles.solucion = [...r.solucion.slice(1), ...r.procedimiento, ...r.comprobacion];
      if (!paneles.solucion.length) paneles.solucion.push({titulo: "Evaluación de la regla", formulas: [],
        nota: "Ingresa un vector en el formulario para evaluarla."});
      paneles.analisis = r.analisis;
      paneles.grafica = r.geometria;
      tabs = [["linealidad", "Linealidad", "matrices"], ["solucion", "Representación y evaluación", "reduccion"],
        ...(r.analisis?.length ? [["analisis", "Núcleo e imagen", "escalonar"]] : []),
        ["grafica", "Geometría", "grafica-sistema"]];
    } else if (activo === "analisis_vectores") {
      paneles.componentes = r.componentes;
      paneles.solucion = [...r.solucion, ...r.procedimiento, ...r.comprobacion];
      paneles.grafica = r.geometria;
      tabs = [["componentes", "Componentes y dirección", "matrices"], ["solucion", "Operaciones", "escalonar"],
        ["grafica", "Gráfica", "grafica-sistema"]];
    } else if (pagina === "vectores" && esOpcionPrincipalVectores(activo)) {
      paneles.resumen = activo === "espacio" ?
        [...r.resumen, ...r.comprobacion, ...r.procedimiento, ...r.solucion] : r.resumen;
      tabs = [secciones[0], ...(graficas.length ? [secciones.at(-1)] : [])];
    } else {
      tabs = secciones.filter(([id]) => id === "grafica" ? graficas.length : id === "solucion" || r[id]?.length);
      if (r.propiedades?.length) {
        paneles.propiedades = r.propiedades;
        tabs.push(["propiedades", "Propiedades", "matrices"]);
      }
    }
    const panelInicial = r.pestanas_matrices || estudio || pagina === "vectores" && esOpcionPrincipalVectores(activo) ? tabs[0][0] : "solucion";
    const panelHTML = id => {
      const fichas = paneles[id] ?? (id === "grafica" ? [] : r[id] ?? []);
      let cuerpo = fichas.map(f => fichaHTML(f, id === "solucion" ? "solucion" : "")).join("");
      if (id === "grafica") cuerpo += graficas.map(({titulo}, j) =>
        '<article class="sis-result-card alg-ancho"><h3>' + escapar(titulo) + '</h3>' +
        '<div class="alg-grafica" data-plot="' + j + '" aria-label="' + escapar(titulo) + '"></div></article>').join("");
      if (id === "solucion" && !paneles[id] && r.comprobacion.length) {
        cuerpo += '<h2 class="sis-section-title" data-comprobacion>Comprobación</h2>' + r.comprobacion.map(ficha => fichaHTML(ficha)).join("");
      }
      return '<section class="alg-panel" id="' + prefijo + '-' + id + '" role="tabpanel" data-panel="' + id +
        '" aria-labelledby="' + prefijo + '-tab-' + id + '"' + (id !== panelInicial ? ' hidden' : '') + '>' + cuerpo + '</section>';
    };
    contenedor.innerHTML =
      '<div class="sis-result-toolbar"><div class="system-result-tabs" role="tablist" aria-label="Pestañas de resultados">' +
      tabs.map(([id, etiqueta, icono]) => '<button type="button" role="tab" class="system-result-tab' +
        (id === panelInicial ? ' system-result-tab-active' : '') + '" data-icon="' + icono + '" data-tab="' + id +
        '" id="' + prefijo + '-tab-' + id + '" aria-controls="' + prefijo + '-' + id +
        '" aria-selected="' + (id === panelInicial) + '" tabindex="' + (id === panelInicial ? "0" : "-1") + '">' + etiqueta + '</button>').join("") +
      '</div><div class="sis-result-actions">' +
      '<button type="button" data-pdf class="btn-secundario" data-icon="pdf-sistema">Exportar a PDF</button>' +
      (estudio ? "" : '<button type="button" data-otro class="btn-secundario" data-icon="otro-sistema">Resolver otro ejercicio</button>') +
      '</div></div><p data-estado-resultado role="status" hidden></p>' + tabs.map(([id]) => panelHTML(id)).join("");
    delete contenedor.dataset.pendiente;
    renderMath(contenedor);
    contenedor.hidden = false;
    instalarAyudasResultado(contenedor);
    form.hidden = !estudio;
    const botones = Array.from(contenedor.querySelectorAll("[data-tab]"));
    let dibujando;
    async function cambiarTab(id) {
      for (const btn of botones) {
        const visible = btn.dataset.tab === id;
        btn.setAttribute("aria-selected", String(visible));
        btn.tabIndex = visible ? 0 : -1;
        btn.classList.toggle("system-result-tab-active", visible);
      }
      contenedor.querySelectorAll("[data-panel]").forEach(p => p.hidden = p.dataset.panel !== id);
      if (id !== "grafica" || dibujando) return;
      dibujando = Promise.all(Array.from(contenedor.querySelectorAll("[data-plot]"), async el => {
        try {
          moduloGrafica ??= await import("./algebra-grafica.js");
          await moduloGrafica.dibujarAlgebra(el, graficas[Number(el.dataset.plot)]);
        } catch {
          el.textContent = "No se pudo dibujar la gráfica en este dispositivo.";
        }
      })).finally(() => { dibujando = null; });
      await dibujando;
    }
    activarGrafica = cambiarTab;
    for (const [i, btn] of botones.entries()) {
      btn.addEventListener("click", () => cambiarTab(btn.dataset.tab));
      btn.addEventListener("keydown", e => {
        const j = {ArrowRight: (i + 1) % botones.length, ArrowLeft: (i - 1 + botones.length) % botones.length,
          Home: 0, End: botones.length - 1}[e.key];
        if (j === undefined) return;
        e.preventDefault();
        botones[j].focus();
        cambiarTab(botones[j].dataset.tab);
      });
    }
    contenedor.querySelector("[data-otro]")?.addEventListener("click", async () => {
      const confirmar = await SwalNexo.fire({
        title: "¿Resolver otro ejercicio?", text: "Se limpiarán los datos y los resultados del ejercicio actual.",
        showCancelButton: true, confirmButtonText: "Resolver otro", cancelButtonText: "Cancelar", focusCancel: true,
      });
      if (!confirmar.isConfirmed) return;
      contenedor.hidden = true;
      await dibujando;
      if (moduloGrafica) {
        await Promise.all(Array.from(contenedor.querySelectorAll("[data-plot]"), el =>
          moduloGrafica.liberarAlgebra(el, graficas[Number(el.dataset.plot)])));
      }
      resultado = null;
      contenedor.replaceChildren();
      revisionEntrada++;
      datos = {};
      for (const clave of Object.keys(incisosPorOperacion)) delete incisosPorOperacion[clave];
      entradaPersonalizada()?.limpiar();
      guardar();
      form.hidden = false;
      editar("grupo");
      desplazarEjercicio(form);
    });
    const pdf = contenedor.querySelector("[data-pdf]");
    pdf.addEventListener("click", () => exportar(pdf, contenedor, config.titulo, pagina, tema, graficas));
    botones.find(b => b.dataset.tab === panelInicial).focus({preventScroll: true});
    desplazarEjercicio(contenedor);
  }

  editar();
}

async function exportar(boton, base, titulo, pagina, tema, graficas) {
  boton.disabled = true;
  SwalNexo.fire({
    title: "Exportando a PDF",
    html: '<div class="iter-progreso-caja"><progress max="100" value="0" aria-label="Progreso de exportación"></progress>' +
      '<strong>0%</strong></div><p aria-live="polite">Preparando el informe</p>',
    allowOutsideClick: false, allowEscapeKey: false, showConfirmButton: false,
  });
  const informar = (porcentaje, texto) => {
    const html = Swal.getHtmlContainer();
    if (html?.querySelector("progress")) {
      html.querySelector("p").textContent = texto;
      html.querySelector("progress").value = porcentaje;
      html.querySelector("strong").textContent = porcentaje + "%";
    }
  };
  try {
    await esperarPintura();
    const {exportarInforme} = await import("./sistemas-pdf.js");
    await exportarInforme({titulo, tema, nombre: "NexoLineal_" + pagina + ".pdf", preparar: async stage => {
      const bloques = [];
      for (const panel of base.querySelectorAll("[data-panel]")) {
        const tab = base.querySelector('[aria-controls="' + panel.id + '"]');
        const encabezado = document.createElement("h1");
        encabezado.textContent = tab.textContent;
        bloques.push(encabezado);
        for (const nodo of panel.children) {
          const copia = nodo.cloneNode(true);
          const desarrollos = [...copia.querySelectorAll("[data-desarrollo-pdf]")].flatMap(el => {
            const titulo = document.createElement("h2");
            titulo.textContent = el.querySelector("summary").textContent;
            return [titulo, ...el.querySelectorAll(":scope > article")];
          });
          copia.querySelectorAll("details").forEach(el => el.remove());
          if (nodo.matches("[data-comprobacion]")) {
            bloques.push(copia);
            continue;
          }
          const grafica = copia.querySelector("[data-plot]");
          if (grafica) {
            const chart = document.createElement("div");
            chart.className = "alg-grafica-estatica";
            stage.append(chart);
            let modulo;
            try {
              modulo = await import("./algebra-grafica.js");
              await modulo.dibujarAlgebra(chart, graficas[Number(grafica.dataset.plot)], true);
              const imagen = document.createElement("img");
              imagen.className = "alg-grafica-img";
              imagen.alt = grafica.getAttribute("aria-label");
              imagen.src = await Plotly.toImage(chart, {format: "png", width: 710, height: 400, scale: 1.4});
              grafica.replaceWith(imagen);
            } catch {
              grafica.replaceWith(document.createTextNode("La gráfica no pudo incorporarse al PDF en este dispositivo."));
            } finally {
              await modulo?.liberarAlgebra(chart, graficas[Number(grafica.dataset.plot)]);
              chart.remove();
            }
          }
          bloques.push(copia, ...desarrollos);
        }
      }
      return bloques;
    }}, informar);
    Swal.close();
  } catch (error) {
    mostrarError(error, "No se pudo generar el PDF");
  } finally {
    boton.disabled = base.dataset.pendiente === "true";
  }
}

for (const base of document.querySelectorAll("[data-algebra]")) iniciarPagina(base.dataset.algebra, base);
