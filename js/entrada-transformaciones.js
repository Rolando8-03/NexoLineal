import {limiteMatriz} from "./expresiones-matrices.js";

const claveBorrador = "nexolineal.transformacion.v1";
const definiciones = {
  formula: String.raw`T(x)=(x_{1}+2x_{3},x_{2}-x_{3})`,
  matriz: "1 0 2\n0 1 -1",
  imagenes: "(1,0)\n(0,1)\n(2,-1)",
};
const conjuntos = {vectores: "(1,2,3)\n(-1,1,0)", parametrica: String.raw`(1+t_{1},t_{2},t_{1}+t_{2})`};
const modos = [["auto", "Regla o imágenes de una base"], ["matriz", "Matriz estándar"]];

export function prepararEntradaTransformaciones(base, form) {
  const entradas = base.querySelector(".alg-entradas");
  const controles = base.querySelector(".alg-controles");
  const ampliacion = base.querySelector("[data-opciones-transformacion]");
  const esc = escapeHtml;
  const inicial = () => ({
    modo_transformacion: "auto", evaluacion: "vectores", dominio: 3, codominio: 2,
    definiciones: {}, conjuntos: {}, base_imagenes: "", base_origen: "", base_destino: "",
    calcular_preimagen: false, preimagen: "", cambiar_bases: false,
    segunda_transformacion: "",
  });
  let estado = inicial();
  try {
    const borrador = JSON.parse(localStorage.getItem(claveBorrador));
    if (borrador?.definiciones && borrador.conjuntos) Object.assign(estado, borrador);
  } catch { /* Se usa el formulario vacío si el borrador no está disponible. */ }

  if (estado.evaluacion !== "parametrica") estado.evaluacion = "vectores";
  if (estado.modo_transformacion !== "matriz" && estado.modo_transformacion !== "auto") {
    estado.definiciones.auto ??= estado.definiciones[estado.modo_transformacion];
    estado.modo_transformacion = "auto";
  }
  let opcionesAbiertas = false;

  function guardar() {
    try { localStorage.setItem(claveBorrador, JSON.stringify(estado)); }
    catch { /* Los cálculos funcionan sin almacenamiento local. */ }
  }

  function campo(nombre, etiqueta, valor, ejemplo, filas = 3) {
    const texto = 'class="input-nexo" name="' + nombre + '" id="estudio-' + nombre + '" data-texto-transformacion' +
      ' aria-describedby="guia-estudio-' + nombre + '" autocomplete="off" spellcheck="false" placeholder="' + esc(ejemplo) + '" maxlength="3200"';
    return '<div class="alg-campo"><label class="transformaciones-etiqueta" for="estudio-' + nombre + '">' +
      etiqueta + '</label>' + (filas === 1 ? '<input type="text" ' + texto + ' value="' + esc(valor) + '">' :
      '<textarea ' + texto + ' rows="' + filas + '">' + esc(valor) + '</textarea>') +
      '<small id="guia-estudio-' + nombre + '" data-guia="' + nombre + '"></small><div class="transformaciones-previa" data-previa="' + nombre +
      '" aria-label="Vista previa en LaTeX" hidden></div></div>';
  }

  function lista(nombre, etiqueta, opciones) {
    return '<label class="alg-campo ancho"><span>' + etiqueta + '</span><select class="select-nexo" name="' + nombre +
      '" data-config-transformacion>' + contenidoSelector + opciones.map(([v, l]) => '<option value="' + v + '"' +
      (estado[nombre] === v ? " selected" : "") + '>' + l + '</option>').join("") + '</select></label>';
  }
  function dimension(nombre, etiqueta) {
    return '<label class="alg-campo"><span>' + etiqueta + '</span><input class="input-nexo" type="number" min="1" max="' +
      limiteMatriz + '" step="1" value="' + esc(String(estado[nombre])) + '" name="' + nombre +
      '" data-dimension-transformacion required></label>';
  }
  function casilla(nombre, etiqueta, attrs = "") {
    return '<label' + attrs + '><input type="checkbox" name="' + nombre + '" data-opcion-transformacion' +
      (estado[nombre] ? " checked" : "") + '> ' + etiqueta + '</label>';
  }

  function mostrarControles() {
    return dimension("dominio", "Dominio n") + dimension("codominio", "Codominio m") +
      '<div class="transformaciones-mapa ancho" data-mapa-transformacion aria-label="Dominio y codominio"></div>';
  }

  function previa(caja) {
    const panel = caja.parentElement.querySelector('[data-previa="' + caja.name + '"]');
    const texto = caja.value.trim();
    panel.hidden = !texto || typeof katex === "undefined";
    if (panel.hidden) return;
    const latex = texto.replace(/([xebvt])_?(\d+)/g, "$1_{$2}").replace(/\^([+-]?\d+)/g, "^{$1}");
    const lineas = latex.split("\n").map(l => l.trim()).filter(Boolean);
    let expresion = latex;
    if (!latex.startsWith("\\begin")) {
      if (caja.name === "definicion" && estado.modo_transformacion === "matriz") {
        const celda = /[+-]?\s*\\[dt]?frac\s*\{[^{}]+\}\s*\{[^{}]+\}|[^\s]+/g;
        expresion = "\\begin{bmatrix}" + lineas.map(l => (l.match(celda) ?? []).join("&")).join("\\\\") + "\\end{bmatrix}";
      } else if (lineas.length > 1) {
        expresion = "\\begin{gathered}" + lineas.join("\\\\") + "\\end{gathered}";
      }
    }
    katex.render(expresion, panel, {throwOnError: false, trust: false});
  }

  function actualizarDimensiones() {
    const {dominio: n, codominio: m, modo_transformacion: modo, evaluacion} = estado;
    const mapa = controles.querySelector("[data-mapa-transformacion]");
    if (typeof katex !== "undefined") {
      katex.render(String.raw`T:\mathbb R^{${n}}\longrightarrow\mathbb R^{${m}}`, mapa, {trust: false});
    } else mapa.textContent = "T: ℝ^" + n + " → ℝ^" + m;
    const guias = {
      definicion: {
        auto: "Escribe T(x) como una tupla o las imágenes T(e1), T(e2), … una por línea.",
        formula: "Escribí " + m + (m === 1 ? " componente." : " componentes.") +
          " Usá variables como x1 y x2, una componente por línea o una tupla T(x). En la tupla, usá punto decimal.",
        matriz: m + (m === 1 ? " fila" : " filas") + " por " + n + (n === 1 ? " columna." : " columnas.") +
          " Separá las entradas con espacios o pegá una matriz en LaTeX.",
        imagenes: "Escribí " + n + (n === 1 ? " imagen" : " imágenes") + " de " + m +
          (m === 1 ? " componente." : " componentes.") + " Una tupla por línea, en el orden de la base.",
      }[modo],
      segunda_transformacion: "Escribe S(x) o una matriz con " + m + " columnas.",
      base_imagenes: "Un vector por línea, de " + n + " componentes. Vacía usa la base estándar.",
      conjunto: evaluacion === "parametrica" ? "Escribí " + n +
        " componentes en términos de parámetros, por ejemplo t1 o t2." :
        "Ingresa " + n + " componentes. Para varios vectores, usa uno por línea.",
      preimagen: "Tupla de " + m + (m === 1 ? " componente en el codominio." : " componentes en el codominio."),
      base_origen: n + " vectores de " + n + " componentes. Vacía usa la base estándar.",
      base_destino: m + " vectores de " + m + " componentes. Vacía usa la base estándar.",
    };
    form.querySelectorAll("[data-guia]").forEach(el => { el.textContent = guias[el.dataset.guia]; });
  }

  function dibujar() {
    const {modo_transformacion: modo, evaluacion} = estado;
    const etiqueta = modo === "matriz" ? "Matriz estándar de T" : "Regla T(x)";
    entradas.innerHTML =
      campo("definicion", etiqueta, estado.definiciones[modo] ?? "", definiciones[modo] ?? definiciones.formula, 2) +
      campo("conjunto", evaluacion === "parametrica" ? "Familia a evaluar (opcional)" : "Vector a evaluar (opcional)",
        estado.conjuntos[evaluacion] ?? "", "(1,2,3)", 2);
    ampliacion.innerHTML = '<details' + (opcionesAbiertas || modo !== "auto" && modo !== "formula" ||
      estado.base_imagenes || estado.calcular_preimagen || estado.cambiar_bases || estado.segunda_transformacion ? " open" : "") +
      '><summary>Bases, preimagen y composición</summary><div class="alg-opciones-transformacion">' +
      lista("modo_transformacion", "Formato de la regla", modos) +
      (modo !== "matriz" ? campo("base_imagenes", "Base para definir T (opcional)", estado.base_imagenes,
        "(1,0,0)\n(0,1,0)\n(0,0,1)") : "") +
      '<div class="alg-campo transformaciones-opciones">' +
      casilla("calcular_preimagen", "Preimagen de un vector") + casilla("cambiar_bases", "Cambio de bases") + '</div>' +
      (estado.calcular_preimagen ? campo("preimagen", "Vector objetivo b", estado.preimagen, "(2,1)", 1) : "") +
      (estado.cambiar_bases ?
        campo("base_origen", "Base de origen B", estado.base_origen, "(1,0,0)\n(1,1,0)\n(0,0,1)") +
        campo("base_destino", "Base de destino C", estado.base_destino, "(1,1)\n(1,-1)") : "") +
      campo("segunda_transformacion", "Segunda regla S (opcional)", estado.segunda_transformacion, "S(x)=(x1,x2)") +
      '</div></details>';
    actualizarDimensiones();
    form.querySelectorAll("[data-texto-transformacion]").forEach(previa);
  }

  form.addEventListener("input", ({target}) => {
    const k = target.name;
    if (target.matches("[data-texto-transformacion]")) {
      if (k === "definicion") estado.definiciones[estado.modo_transformacion] = target.value;
      else if (k === "conjunto") estado.conjuntos[estado.evaluacion] = target.value;
      else estado[k] = target.value;
      previa(target);
    } else if (target.matches("[data-dimension-transformacion]") && target.validity.valid) {
      estado[k] = target.valueAsNumber;
      actualizarDimensiones();
    } else return;
    guardar();
  });

  form.addEventListener("change", ({target}) => {
    if (!target.matches("[data-config-transformacion], [data-opcion-transformacion]")) return;
    estado[target.name] = target.type === "checkbox" ? target.checked : target.value;
    opcionesAbiertas = true;
    dibujar();
    form.elements.namedItem(target.name)?.focus({preventScroll: true});
    guardar();
  });

  function solicitud() {
    const {modo_transformacion, evaluacion, dominio, codominio, cambiar_bases} = estado;
    const definicion = estado.definiciones[modo_transformacion] ?? "";
    if (!definicion.trim()) throw new Error("Escribí la regla, la matriz o las imágenes para definir T.");
    const conjunto = estado.conjuntos[evaluacion] ?? "";
    if (estado.calcular_preimagen && !estado.preimagen.trim()) throw new Error("Ingresá el vector objetivo b para encontrar la preimagen.");
    return {modo_transformacion, evaluacion: "auto", dominio, codominio, definicion, conjunto, mostrar_analisis: true,
      mostrar_procedimiento: true, mostrar_grafica: true, cambiar_bases,
      segunda_transformacion: estado.segunda_transformacion,
      ...(modo_transformacion !== "matriz" && {base_imagenes: estado.base_imagenes}),
      ...(estado.calcular_preimagen && {preimagen: estado.preimagen}),
      ...(cambiar_bases && {base_origen: estado.base_origen, base_destino: estado.base_destino}),
    };
  }

  function recuperar(d) {
    const modo = d.modo_transformacion === "matriz" ? "matriz" : "auto";
    const {evaluacion} = d;
    estado.modo_transformacion = modo;
    estado.evaluacion = evaluacion === "parametrica" ? "parametrica" : "vectores";
    estado.definiciones[modo] = d.definicion;
    estado.conjuntos[estado.evaluacion] = d.conjunto ?? "";
    estado.cambiar_bases = Boolean(d.cambiar_bases);
    estado.segunda_transformacion = d.segunda_transformacion ?? "";
    estado.calcular_preimagen = typeof d.preimagen === "string";
    estado.base_imagenes = d.base_imagenes ?? "";
    for (const k of ["dominio", "codominio", "preimagen", "base_origen", "base_destino"]) {
      if (Object.hasOwn(d, k)) estado[k] = d[k];
    }
    guardar();
  }

  function ejemplo() {
    const {modo_transformacion: modo, evaluacion} = estado;
    Object.assign(estado, {dominio: 3, codominio: 2, base_imagenes: "", preimagen: "(2,1)",
      base_origen: "(1,0,0)\n(1,1,0)\n(0,0,1)", base_destino: "(1,1)\n(1,-1)"});
    estado.definiciones[modo] = definiciones[modo] ?? definiciones.formula;
    if (evaluacion !== "ninguna") estado.conjuntos[evaluacion] = conjuntos[evaluacion];
    guardar();
  }

  function limpiar() {
    estado = inicial();
    opcionesAbiertas = false;
    guardar();
  }

  return {controles: mostrarControles, dibujar, solicitud, recuperar, ejemplo, limpiar};
}
