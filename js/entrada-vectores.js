const ejercicios = {
  propiedades_algebraicas: {cantidad: 3, nombres: ["u", "v", "w"], vectores: ["(1,0,0)", "(0,0,0)", "(2,1,-1)"], c: "2", d: "-3"},
  independencia: {cantidad: 2, vectores: ["(1,2,3)", "(1,2,3)"]},
  analisis_vectores: {cantidad: 2, nombres: ["u", "v"], vectores: ["(1,2,3)", "(2,0,3)"]},
};
export const esEjercicioVectorial = grupo => Object.hasOwn(ejercicios, grupo);
export const esOpcionPrincipalVectores = grupo => esEjercicioVectorial(grupo) || grupo === "espacio";
export const usaEntradaVectorial = grupo => esOpcionPrincipalVectores(grupo) || grupo === "expresion";

const ejemplos = {
  expresion: {
    vectores: [{dimension: 3, valor: "(1,2,-1)"}, {dimension: 3, valor: "(2,0,3)"}],
    escalares: ["2"],
    expresion: String.raw`c_{1}v_{1}-v_{2}`,
  },
  rn: {
    generadores: "(1,0,1)\n(0,1,1)\n(1,1,2)", ecuaciones: String.raw`x_{1}+x_{2}-x_{3}=0`,
    parametros: String.raw`(t_{1},t_{2},t_{1}+t_{2})`, objetivo: "(2,3,5)",
  },
  polinomios: {
    generadores: "1+x\nx^2", ecuaciones: String.raw`a_{0}-a_{1}=0`,
    parametros: String.raw`t_{1}+t_{1}x+t_{2}x^{2}`, objetivo: "2+2x+3x^2",
  },
};
const operadores = [
  ["+", "+", "Suma"], ["−", "-", "Resta"], ["·", " \\cdot ", "Producto punto"],
  ["×", " \\times ", "Producto cruz"], ["‖ · ‖", "\\|", "Norma"],
];
const opciones = (valores, actual) => valores.map(([v, texto]) =>
  '<option value="' + v + '"' + (v === actual ? " selected" : "") + '>' + texto + '</option>').join("");

export function prepararEntradaVectores(base, form, editar) {
  const esc = escapeHtml;
  const entradas = base.querySelector(".alg-entradas");
  let vectores = [{dimension: 3, valor: ""}, {dimension: 3, valor: ""}];
  let escalares = [];
  let cantidadVectores = 2;
  let cantidadEscalares = 0;
  let expresion = "";
  let matriz = "";
  let ambiente = "rn";
  const dimensiones = {rn: 3, polinomios: 2};
  const espacios = {rn: {}, polinomios: {}};
  const mostrar = {procedimiento: true, comprobacion: true, grafica: true};
  const borradores = Object.fromEntries(Object.entries(ejercicios).map(([grupo, e]) =>
    [grupo, {dimension: 3, cantidad: e.cantidad, vectores: e.vectores.map(() => ""), c: "", d: ""}]));
  let estado;

  function campoNumero(nombre, etiqueta, valor, min, max, extra = "") {
    return '<label class="alg-campo"><span>' + etiqueta + '</span><input class="input-nexo" type="number" min="' +
      min + '" max="' + max + '" step="1" value="' + esc(String(valor)) + '" name="' + nombre +
      '" data-vector-control' + extra + ' required></label>';
  }

  function campoLatex(nombre, etiqueta, valor, ejemplo, multilinea, descripcion = "") {
    const id = "vectores-" + nombre;
    const attrs = 'id="' + id + '" name="' + nombre + '" data-vector-latex class="input-nexo" ' +
      (descripcion ? 'aria-describedby="' + id + '-ejemplo" ' : "") + 'spellcheck="false" autocomplete="off" placeholder="' + esc(ejemplo) + '"';
    const control = multilinea
      ? '<textarea ' + attrs + ' rows="3" maxlength="3200">' + esc(valor) + '</textarea>'
      : '<input ' + attrs + ' type="text" maxlength="750" value="' + esc(valor) + '">';
    return '<div class="alg-campo"><label class="vectores-etiqueta" for="' + id + '">' + etiqueta + '</label>' + control +
      (descripcion ? '<small id="' + id + '-ejemplo">' + esc(descripcion) + '</small>' : '') +
      '<div class="vectores-previa" data-previa="' + nombre + '" aria-label="Vista previa de ' + etiqueta + '" hidden></div></div>';
  }

  function entradasExpresion() {
    const editarVectores = vectores.slice(0, cantidadVectores).map((v, i) => {
      const indice = i + 1;
      return '<div class="vectores-fila">' +
        campoLatex("v" + indice, "Vector v<sub>" + indice + "</sub>", v.valor, indice === 1 ? "(1,2,-1)" : "(2,0,3)", false) +
        campoNumero("dimension" + indice, "Dimensión", v.dimension, 1, 32, ' data-vector-dimension="' + i + '"') + '</div>';
    }).join("");
    const editarEscalares = escalares.slice(0, cantidadEscalares).map((valor, i) =>
      campoLatex("c" + (i+1), "Escalar c<sub>" + (i+1) + "</sub>", valor, "2", false)).join("");
    return '<div class="vectores-editor ancho"><h2>Vectores</h2><small>Separa las componentes con comas.</small>' + editarVectores + '</div>' +
      (editarEscalares ? '<div class="vectores-editor vectores-escalares ancho">' + editarEscalares + '</div>' : "") +
      '<div class="vectores-editor ancho">' +
      campoLatex("expresion", "Expresión", expresion, ejemplos.expresion.expresion, false) +
      '<div class="vectores-operadores" aria-label="Operadores">' + operadores.map(([texto, valor, titulo]) =>
        '<button type="button" class="btn-secundario" aria-label="' + titulo + '" title="' + titulo + '" data-exp-operador="' +
        esc(valor) + '">' + texto + '</button>').join("") + '</div>' +
      '<div data-matriz-ax' + (/^\s*ax\s*\(/i.test(expresion) ? "" : " hidden") + '>' +
      campoLatex("A", "Matriz A", matriz, "1 0\n0 1", true, "Una fila por línea, con espacios entre entradas.") + '</div>' +
      '<small>Para geometría usá recta(v1,v2) o plano(v1,v2,v3). Para aditividad y homogeneidad, ax(A,v1,v2,c1).</small>' +
      '<small>También podés escribir norma(v1), unitario(v1), proy(v1,v2), distancia(v1,v2) o angulo(v1,v2).</small></div>';
  }

  function entradasEjercicio() {
    const {grupo} = estado;
    const {cantidad, vectores: entradas, c, d} = borradores[grupo];
    const ejemplo = ejercicios[grupo];
    const campos = Array.from({length: cantidad}, (_, i) => campoLatex("v" + (i+1),
      "Vector " + (ejemplo.nombres?.[i] ?? "v<sub>" + (i+1) + "</sub>"), entradas[i] ?? "",
      ejemplo.vectores[i] ?? "(0,0,1)", false)).join("");
    return '<div class="vectores-editor ancho">' + campos + '</div>' +
      (grupo === "propiedades_algebraicas" ? '<div class="vectores-editor vectores-escalares">' +
        campoLatex("c", "Escalar c", c, "2", false) + campoLatex("d", "Escalar d", d, "-3", false) + '</div>' : "");
  }

  function entradasEspacio() {
    const {opcion} = estado;
    const {objetivo = "", definicion = ""} = espacios[ambiente][opcion] ?? {};
    const indicacion = opcion === "auto" ? "Escribe una condición o un generador por línea. Para una familia afín usa parámetros t1, t2, …" : opcion === "generadores" ? "Escribe un generador por línea." : opcion === "ecuaciones"
      ? "Escribe una ecuación por línea." + (ambiente === "polinomios" ? " Usa a0, a1, … para los coeficientes." : " Usa x1, x2, …")
      : ambiente === "polinomios" ? "Usa x como variable del polinomio y t1, t2, … como parámetros."
        : "Escribe una tupla y usa t1, t2, … como parámetros.";
    return '<div class="vectores-editor ancho">' +
      campoLatex("definicion", {auto: "Definición del conjunto", generadores: "Generadores", ecuaciones: "Ecuaciones", parametros: "Forma paramétrica"}[opcion],
        definicion, ejemplos[ambiente][opcion === "auto" ? "ecuaciones" : opcion], true, indicacion) +
      '<details' + (objetivo ? ' open' : '') + '><summary>Comprobar un elemento</summary>' +
      campoLatex("objetivo", 'Elemento de prueba <small>(opcional)</small>', objetivo, ejemplos[ambiente].objetivo, false,
        "Comprueba pertenencia y calcula sus coordenadas.") + '</details></div>';
  }

  function controles(grupo, opcion) {
    estado = {grupo, opcion};
    if (grupo === "propiedades_algebraicas") return "";
    if (esEjercicioVectorial(grupo)) {
      const {dimension, cantidad} = borradores[grupo];
      return campoNumero("dimension_comun", "Dimensión común n", dimension, 1, 32) +
        (grupo === "independencia" ? campoNumero("cantidadVectores", "Cantidad de vectores", cantidad, 1, 12) : "");
    }
    if (grupo === "expresion") {
      return campoNumero("cantidadVectores", "Vectores", cantidadVectores, 1, 12) +
        campoNumero("cantidadEscalares", "Escalares", cantidadEscalares, 0, 12);
    }
    const variables = espacios[ambiente][opcion]?.variables ?? "";
    return campoNumero("dimension_espacio", ambiente === "rn" ? "Dimensión n" : "Grado máximo k",
      dimensiones[ambiente], ambiente === "rn" ? 1 : 0, ambiente === "rn" ? 32 : 12) +
      '<label class="alg-campo"><span>Variables</span><input name="variables" class="input-nexo" type="text" data-vector-variables' +
      ' autocomplete="off" maxlength="160" value="' + esc(variables) + '" placeholder="' +
      (ambiente === "rn" ? "x y z" : "a0 a1 a2") + '"><small>Sepáralas con espacios.</small></label>' +
      '<details class="ancho"' + (ambiente === "polinomios" || opcion !== "auto" ? ' open' : '') +
      '><summary>Espacio ambiente y formato</summary><div class="alg-opciones-espacio">' +
      '<label class="alg-campo"><span>Espacio ambiente</span><select class="select-nexo" name="ambiente" data-vector-control>' + contenidoSelector +
      opciones([["rn", "Vectores en ℝⁿ"], ["polinomios", "Polinomios en Pₖ"]], ambiente) + '</select></label>' +
      '<label class="alg-campo"><span>Definición</span><select class="select-nexo" name="opcion" data-dato>' + contenidoSelector +
      opciones([["auto", "Reconocer automáticamente"], ["generadores", "Generadores"], ["ecuaciones", "Condiciones"],
        ["parametros", "Parámetros"]], opcion) + '</select></label></div></details>';
  }

  function vistaPrevia(input) {
    const panel = entradas.querySelector('[data-previa="' + input.name + '"]');
    if (!panel) return;
    const texto = input.value.trim();
    panel.hidden = !texto || typeof katex === "undefined";
    if (panel.hidden) return;
    const latex = texto.replace(/([avctx])_?(\d+)/g, "$1_{$2}").replace(/\\\|/g, "\\Vert ").replace(/\|\|/g, "\\Vert ")
      .replace(/(^|[^\\])\b(norma|unitario|punto|cruz|proy|distancia|angulo)\(/g, "$1\\operatorname{$2}(");
    const lineas = latex.split("\n").filter(l => l.trim());
    katex.render(lineas.length > 1 ? "\\begin{gathered}" + lineas.join("\\\\") + "\\end{gathered}" : latex, panel,
      {throwOnError: false, trust: false});
  }

  function dibujar() {
    const {grupo} = estado;
    entradas.innerHTML = grupo === "expresion" ? entradasExpresion() :
      grupo === "espacio" ? entradasEspacio() : entradasEjercicio();
    entradas.querySelectorAll("[data-vector-latex]").forEach(vistaPrevia);
  }

  form.addEventListener("input", ({target}) => {
    if (!estado || !target.matches("[data-vector-latex], [data-vector-control], [data-vector-variables]")) return;
    const k = target.name;
    if (target.matches("[data-vector-variables]")) {
      (espacios[ambiente][estado.opcion] ??= {}).variables = target.value;
      return;
    }
    if (esEjercicioVectorial(estado.grupo)) {
      const borrador = borradores[estado.grupo];
      if (target.matches("[data-vector-latex]")) {
        if (k.startsWith("v")) borrador.vectores[Number(k.slice(1))-1] = target.value;
        else borrador[k] = target.value;
        vistaPrevia(target);
      } else if (target.validity.valid) {
        if (k === "dimension_comun") borrador.dimension = target.valueAsNumber;
        else {
          borrador.cantidad = target.valueAsNumber;
          dibujar();
        }
      }
      return;
    }
    if (target.matches("[data-vector-latex]")) {
      if (k === "expresion") {
        expresion = target.value;
        entradas.querySelector("[data-matriz-ax]").hidden = !/^\s*ax\s*\(/i.test(expresion);
      } else if (k === "A") matriz = target.value;
      else if (k.startsWith("v")) vectores[Number(k.slice(1))-1].valor = target.value;
      else if (k.startsWith("c")) escalares[Number(k.slice(1))-1] = target.value;
      else (espacios[ambiente][estado.opcion] ??= {})[k] = target.value;
      vistaPrevia(target);
    } else if (target.type === "checkbox") {
      mostrar[k] = target.checked;
    } else if (target.validity.valid) {
      if (k === "cantidadVectores") {
        cantidadVectores = target.valueAsNumber;
        while (vectores.length < cantidadVectores) vectores.push({dimension: 3, valor: ""});
        dibujar();
      } else if (k === "cantidadEscalares") {
        cantidadEscalares = target.valueAsNumber;
        while (escalares.length < cantidadEscalares) escalares.push("");
        dibujar();
      } else if (k === "dimension_espacio") dimensiones[ambiente] = target.valueAsNumber;
      else if (target.dataset.vectorDimension !== undefined) {
        vectores[Number(target.dataset.vectorDimension)].dimension = target.valueAsNumber;
      }
    }
  });

  form.addEventListener("change", ({target}) => {
    if (!target.matches("select[name=ambiente][data-vector-control]")) return;
    ambiente = target.value;
    editar("ambiente");
  });

  form.addEventListener("click", ({target}) => {
    const boton = target.closest("[data-exp-operador]");
    if (!boton) return;
    const caja = entradas.querySelector("[name=expresion]");
    const [a, b] = [caja.selectionStart, caja.selectionEnd];
    const operador = boton.dataset.expOperador;
    if (operador === "\\|") {
      const interior = caja.value.slice(a, b);
      caja.setRangeText(operador + interior + operador, a, b);
      caja.setSelectionRange(a + operador.length, b + operador.length);
    } else caja.setRangeText(operador, a, b, "end");
    caja.focus();
    caja.dispatchEvent(new Event("input", {bubbles: true}));
  });

  function solicitud() {
    if (esEjercicioVectorial(estado.grupo)) {
      const {dimension, cantidad, vectores: entradas, c, d} = borradores[estado.grupo];
      return {vectores: Array.from({length: cantidad}, (_, i) => entradas[i] ?? ""),
        ...(estado.grupo === "propiedades_algebraicas" ? {c, d} : {dimension})};
    }
    if (estado.grupo === "expresion") return {
      expresion, ...(/^\s*ax\s*\(/i.test(expresion) && {A: matriz}),
      vectores: vectores.slice(0, cantidadVectores).map(v => ({...v})),
      escalares: escalares.slice(0, cantidadEscalares),
      ...mostrar,
    };
    return {ambiente, dimension_espacio: dimensiones[ambiente], definicion: "", objetivo: "",
      ...espacios[ambiente][estado.opcion], ...mostrar};
  }

  function recuperar(d) {
    if (esEjercicioVectorial(d.grupo)) {
      borradores[d.grupo] = {dimension: d.dimension, cantidad: d.vectores.length,
        vectores: [...d.vectores], c: d.c ?? "", d: d.d ?? ""};
    } else if (d.grupo === "expresion") {
      vectores = d.vectores.map(v => ({...v}));
      escalares = [...d.escalares];
      cantidadVectores = vectores.length;
      cantidadEscalares = escalares.length;
      expresion = d.expresion;
      matriz = d.A ?? "";
    } else {
      ambiente = d.ambiente;
      dimensiones[ambiente] = d.dimension_espacio;
      espacios[ambiente][d.opcion] = {definicion: d.definicion, objetivo: d.objetivo, variables: d.variables ?? ""};
    }

  }

  function ejemplo() {
    if (esEjercicioVectorial(estado.grupo)) {
      recuperar({...ejercicios[estado.grupo], grupo: estado.grupo, dimension: 3});
    } else if (estado.grupo === "expresion") recuperar({...ejemplos.expresion, grupo: "expresion", ...mostrar});
    else recuperar({grupo: "espacio", ambiente, opcion: estado.opcion, dimension_espacio: ambiente === "rn" ? 3 : 2,
      definicion: ambiente === "rn" && ["auto", "ecuaciones"].includes(estado.opcion)
        ? "x=2y" : ejemplos[ambiente][estado.opcion === "auto" ? "ecuaciones" : estado.opcion],
      variables: ambiente === "rn" ? "x y z" : "a0 a1 a2", objetivo: "", ...mostrar});
  }

  function limpiar() {
    vectores.forEach(v => { v.valor = ""; });
    escalares = escalares.map(() => "");
    expresion = matriz = "";
    for (const borrador of Object.values(borradores)) {
      borrador.vectores = borrador.vectores.map(() => "");
      borrador.c = borrador.d = "";
    }
    espacios.rn = {};
    espacios.polinomios = {};
  }

  return {controles, dibujar, solicitud, recuperar, ejemplo, limpiar};
}
