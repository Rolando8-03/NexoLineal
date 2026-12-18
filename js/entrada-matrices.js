import {
  interpretarMatrices, latexMatriz, limiteEscalares, limiteExpresion, limiteMatriz, nombresMatrices, revisarMatrices,
} from "./expresiones-matrices.js";

export const esFamiliaMatrices = grupo => ["expresion", "determinante_inversa", "matriz_vector"].includes(grupo);

const claveBorrador = "nexolineal_matrices_expresion_v1";
const nuevo = () => ({filas: 2, columnas: 2, valores: []});
const ejemplos = {
  expresion: {
    matrices: {A: [["1","1"],["0","1"]], B: [["1","0"],["1","1"]]},
    expresion: "(AB)^T=B^T A^T",
  },
  determinante_inversa: {
    matrices: {A: [["3","4","1"],["1","1","2"],["2","2","1"]], B: [["1","2"],["2","4"]]},
  },
  matriz_vector: {matrices: {A: [["3","-2"],["4","1"]]}, vectores: {v: "(1,3)"}, escalares: {c1: "2"}},
};
const botones = [
  ["+", "Sumar", "suma"], ["−", "Restar", "resta"], ["×", "Multiplicar", "producto"],
  ["=", "Igualdad", "igualdad"], ["Aⁿ", "Potencia", "potencia"], ["Aᵀ", "Transpuesta", "trans"],
  ["det", "Determinante", "det"], ["A⁻¹", "Inversa", "inv"], ["I₂", "Identidad", "identidad"],
];

function referencias(arboles = []) {
  const matrices = new Set(), vectores = new Set(), escalares = new Map();
  function leer(nodo) {
    if (nodo.op === "matriz") matrices.add(nodo.nombre);
    if (nodo.op === "vector") vectores.add(nodo.nombre);
    if (nodo.op === "escalar" && Number(nodo.nombre.slice(1)) <= limiteEscalares) {
      escalares.set(nodo.nombre, nodo.simbolo ?? nodo.nombre);
    }
    nodo.args?.forEach(leer);
  }
  arboles.forEach(leer);
  return {matrices, vectores, escalares};
}

const limiteIncisos = 8;

function leerExpresiones(texto, grupo) {
  const expresiones = grupo === "expresion" ? texto.split(/\r?\n/).map(t => t.trim()).filter(Boolean)
    : texto.trim() ? [texto.trim()] : [];
  if (expresiones.length > limiteIncisos) throw new Error("Escribe hasta " + limiteIncisos + " expresiones.");
  return expresiones.map(expresion => {
    const arbol = interpretarMatrices(expresion);
    return {expresion, arbol, interpretada: latexMatriz(arbol)};
  });
}

export function prepararEntradaMatrices(base, form, anterior) {
  const entradas = base.querySelector(".alg-entradas");
  const esc = escapeHtml;
  const estado = {
    matrices: {}, escalares: {}, vectores: {}, expresiones: {},
    incluirB: true, metodo_determinante: "cofactores", metodo_inversa: "gauss", factor: "",
  };
  let grupo = "expresion";
  let refs = referencias();
  let firmaOperandos = "";
  let ejercicioAnterior = null;

  const expresion = () => estado.expresiones[grupo] ?? "";
  const matriz = letra => estado.matrices[letra] ??= nuevo();

  function guardar() {
    try { localStorage.setItem(claveBorrador, JSON.stringify(estado)); }
    catch { /* Los cálculos también funcionan sin almacenamiento local. */ }
  }

  function cargarMatrices(datos) {
    for (const [letra, valores] of Object.entries(datos ?? {})) {
      if (!nombresMatrices.includes(letra) || letra.length !== 1 || !valores[0]?.length) continue;
      estado.matrices[letra] = {filas: valores.length, columnas: valores[0].length, valores: valores.map(f => [...f])};
    }
  }

  function recuperar(d) {
    estado.matrices = {};
    cargarMatrices(d.matrices);
    estado.escalares = {...d.escalares};
    estado.vectores = {...d.vectores};
    estado.expresiones[d.grupo] = d.expresion ?? "";
    estado.incluirB = d.incluirB ?? Boolean(d.matrices?.B);
    estado.factor = d.factor ?? "";
    estado.metodo_determinante = d.metodo_determinante === "sarrus" ? "sarrus" : "cofactores";
    estado.metodo_inversa = d.metodo_inversa === "adjunta" ? "adjunta" : "gauss";
    ejercicioAnterior = d.grupo === "expresion" && !d.familia_matrices ? d : null;
    guardar();
  }

  try {
    const borrador = JSON.parse(localStorage.getItem(claveBorrador));
    if (borrador?.matrices && borrador?.escalares) {
      Object.assign(estado, borrador);
      if (typeof borrador.expresion === "string") {
        estado.expresiones.expresion ??= borrador.expresion;
        delete estado.expresion;
      }
    } else {
      for (const letra of nombresMatrices.slice(0, 3)) {
        const texto = typeof anterior[letra] === "string" ? anterior[letra].trim() : "";
        if (!texto) continue;
        const filas = texto.split(/\s*\n\s*/).map(f => f.split(/\s+/));
        if (filas.length > limiteMatriz || filas[0].length > limiteMatriz || filas.some(f => f.length !== filas[0].length)) continue;
        cargarMatrices({[letra]: filas});
      }
      if (anterior.c) estado.escalares.c1 = anterior.c;
      if (anterior.d) estado.escalares.c2 = anterior.d;
    }
  } catch { /* Se conservan los valores iniciales si el borrador no se puede leer. */ }
  if (!["cofactores","sarrus"].includes(estado.metodo_determinante)) estado.metodo_determinante = "cofactores";
  if (!["gauss","adjunta"].includes(estado.metodo_inversa)) estado.metodo_inversa = "gauss";

  function celdas(letra) {
    const {filas, columnas, valores} = matriz(letra);
    return '<div class="matrices-cuadricula" style="--columnas:' + columnas + '">' +
      Array.from({length: filas}, (_, i) => Array.from({length: columnas}, (_, j) =>
        '<input type="text" class="input-nexo" aria-label="' + letra + ', fila ' + (i + 1) + ', columna ' + (j + 1) +
        '" data-celda-matriz="' + i + ',' + j + '" value="' + esc(valores[i]?.[j] ?? "") +
        '" inputmode="text" spellcheck="false" autocomplete="off" maxlength="80" placeholder="0">'
      ).join("")).join("") + "</div>";
  }

  function tarjeta(letra) {
    const m = matriz(letra);
    const dimension = (campo, etiqueta) => '<label class="alg-campo"><span>' + etiqueta + '</span><input type="number" ' +
      'name="' + campo + "-" + letra + '" class="input-nexo" min="1" max="' + limiteMatriz + '" step="1" required ' +
      'data-medida-matriz="' + campo + '" value="' + esc(m[campo]) + '"></label>';
    return '<section class="matrices-editor" data-editor-matriz="' + letra + '" aria-labelledby="titulo-matriz-' + letra + '">' +
      '<div class="matrices-titulo"><h2 id="titulo-matriz-' + letra + '">Matriz ' + letra + '</h2>' +
      dimension("filas", "Filas") + dimension("columnas", "Columnas") +
      '</div><div class="matrices-desborde" data-celdas>' + celdas(letra) + '</div></section>';
  }

  function letrasVisibles() {
    if (grupo === "matriz_vector") return ["A"];
    if (grupo === "determinante_inversa") return estado.incluirB ? ["A","B"] : ["A"];
    return [...nombresMatrices].filter(letra => letra === "A" || letra === "B" || refs.matrices.has(letra));
  }

  function controlesExtra() {
    const vectores = new Set(refs.vectores);
    const escalares = new Map(refs.escalares);
    if (grupo === "matriz_vector") {
      vectores.add("v");
      if (!escalares.has("c1")) escalares.set("c1","c");
    }
    return {vectores, escalares};
  }

  function dibujarOperandos() {
    const letras = letrasVisibles();
    const {vectores, escalares} = controlesExtra();
    const firma = JSON.stringify([letras,[...vectores],[...escalares]]);
    if (firma === firmaOperandos) return;
    firmaOperandos = firma;
    const zona = entradas.querySelector("[data-operandos-matriz]");
    zona.innerHTML = letras.map(tarjeta).join("");
    const campos = [];
    for (const nombre of ["v","u"]) {
      if (!vectores.has(nombre)) continue;
      campos.push('<label class="alg-campo"><span>Vector ' + nombre + ' <small data-vector-medida></small></span><input name="vector_' +
        nombre + '" data-vector-matriz="' + nombre + '" class="input-nexo" maxlength="1600" spellcheck="false" autocomplete="off" ' +
        'value="' + esc(estado.vectores[nombre] ?? "") + '" placeholder="(1,2)"></label>');
    }
    for (const [nombre, simbolo] of escalares) {
      campos.push('<label class="alg-campo"><span>Escalar ' +
        (simbolo.length === 1 ? simbolo : "c<sub>" + nombre.slice(1) + "</sub>") +
        '</span><input type="text" class="input-nexo" name="' + nombre +
        '" data-escalar-matriz maxlength="80" spellcheck="false" autocomplete="off" value="' +
        esc(estado.escalares[nombre] ?? "") + '"></label>');
    }
    if (campos.length) zona.insertAdjacentHTML("beforeend",
      '<div class="matrices-editor matrices-panel-escalares"><div class="matrices-escalares">' + campos.join("") + '</div></div>');
  }

  function selector(nombre, etiqueta, opciones) {
    return '<label class="alg-campo ancho"><span>' + etiqueta + '</span><select name="' + nombre +
      '" class="select-nexo" data-metodo-matriz>' + contenidoSelector + opciones.map(([valor, texto]) =>
        '<option value="' + valor + '"' + (valor === estado[nombre] ? " selected" : "") + '>' + texto + '</option>').join("") + '</select></label>';
  }

  function actualizarVista() {
    const texto = expresion();
    const previa = entradas.querySelector("[data-previa-matriz]");
    const aviso = entradas.querySelector("[data-aviso-matriz]");
    let calculos = [], error;
    if (previa) {
      previa.hidden = true;
      aviso.textContent = "";
      aviso.classList.remove("matrices-error");
      try { calculos = leerExpresiones(texto, grupo); }
      catch (e) { error = e; }
    }
    refs = referencias(calculos.map(({arbol}) => arbol));
    dibujarOperandos();
    const n = matriz("A").columnas;
    entradas.querySelectorAll("[data-vector-medida]").forEach(el => { el.textContent = "(" + n + " componentes)"; });
    if (!previa || !texto.trim()) return;
    if (calculos.length) {
      if (typeof katex !== "undefined") {
        const formulas = calculos.map(c => c.interpretada);
        const latex = formulas.length === 1 ? formulas[0] : String.raw`\begin{gathered}` + formulas.join(String.raw`\\`) + String.raw`\end{gathered}`;
        katex.render(latex, previa, {throwOnError:false,trust:false});
        previa.hidden = false;
      }
      try {
        const dimensiones = Object.fromEntries(letrasVisibles().map(l => [l,[matriz(l).filas,matriz(l).columnas]]));
        const vectores = Object.fromEntries([...refs.vectores].map(v => [v,[n,1]]));
        const revisiones = calculos.map(({arbol}) => revisarMatrices(arbol, dimensiones, limiteEscalares, vectores));
        const orden = forma => forma ? forma.join(" × ") : "escalar";
        aviso.textContent = revisiones.map(revision => revision.lados
          ? "Miembro izquierdo " + orden(revision.lados[0]) + " · Miembro derecho " + orden(revision.lados[1])
          : "Resultado " + orden(revision.forma)).join(" · ");
      } catch (e) { error = e; }
    }
    if (error) {
      aviso.textContent = error.message;
      aviso.classList.add("matrices-error");
    }
  }

  function dibujar() {
    firmaOperandos = "";
    const texto = esc(expresion());
    const attrs = 'class="input-nexo" name="expresion_matricial" spellcheck="false" autocomplete="off" aria-describedby="matrices-ayuda"';
    const control = grupo === "expresion"
      ? '<textarea ' + attrs + ' rows="' + Math.min(limiteIncisos, expresion().split("\n").length) + '" maxlength="' +
        (limiteExpresion + 1) * limiteIncisos + '" placeholder="(AB)^T=B^T A^T">' + texto + '</textarea>'
      : '<input ' + attrs + ' maxlength="' + limiteExpresion + '" value="' + texto + '" placeholder="A(u+v)=Au+Av">';
    const editor = grupo === "determinante_inversa" ? "" : '<div class="matrices-editor matrices-expresion">' +
      '<label class="alg-campo"><span>Expresión <small>(opcional)</small></span>' + control + '</label>' +
      (grupo === "expresion" ? '<button type="button" class="btn-secundario" data-icon="otro-sistema" data-anadir-expresion>Añadir inciso</button>' : "") +
      '<div class="matrices-operadores" aria-label="Insertar operaciones">' +
      botones.map(([texto, etiqueta, id]) => '<button type="button" class="btn-secundario" data-insertar-matriz="' +
        id + '" aria-label="' + etiqueta + '" title="' + etiqueta + '">' + texto + '</button>').join("") +
      '</div><small id="matrices-ayuda">' + (grupo === "matriz_vector" ?
        "Escribe la igualdad si tienes un segundo vector u. Se habilitará su campo." :
        "Escribe AB para multiplicar. Para varios incisos, escribe una expresión por línea.") + '</small>' +
      '<div class="matrices-previa" data-previa-matriz aria-label="Vista previa en LaTeX" hidden></div>' +
      '<small data-aviso-matriz role="status"></small></div>';
    entradas.innerHTML = editor + '<div class="matrices-operandos" data-operandos-matriz></div>';
    actualizarVista();
  }

  function mostrarControles(actual) {
    grupo = actual;
    if (grupo !== "determinante_inversa") return "";
    return selector("metodo_determinante", "Método del determinante", [["cofactores","Cofactores"],["sarrus","Sarrus (3 × 3)"]]) +
      selector("metodo_inversa", "Método de la inversa", [["gauss","Gauss-Jordan"],["adjunta","Adjunta"]]) +
      '<label class="alg-campo ancho"><span>Factor para las propiedades <small>(opcional)</small></span>' +
      '<input name="factor" class="input-nexo" type="text" maxlength="80" autocomplete="off" data-factor-matriz value="' +
      esc(estado.factor) + '" placeholder="2"></label><label class="matrices-opcional ancho">' +
      '<input type="checkbox" name="incluirB" data-incluir-b' + (estado.incluirB ? " checked" : "") +
      '> Incluir matriz B</label>';
  }

  form.addEventListener("input", ({target}) => {
    if (target.name === "expresion_matricial") {
      estado.expresiones[grupo] = target.value;
      if (grupo === "expresion") target.rows = Math.min(limiteIncisos, target.value.split("\n").length);
      actualizarVista();
    } else if (target.matches("[data-medida-matriz]") && target.validity.valid) {
      const tarjeta = target.closest("[data-editor-matriz]");
      const letra = tarjeta.dataset.editorMatriz;
      matriz(letra)[target.dataset.medidaMatriz] = target.valueAsNumber;
      tarjeta.querySelector("[data-celdas]").innerHTML = celdas(letra);
      actualizarVista();
    } else if (target.matches("[data-celda-matriz]")) {
      const letra = target.closest("[data-editor-matriz]").dataset.editorMatriz;
      const [i,j] = target.dataset.celdaMatriz.split(",").map(Number);
      (matriz(letra).valores[i] ??= [])[j] = target.value;
    } else if (target.matches("[data-escalar-matriz]")) estado.escalares[target.name] = target.value;
    else if (target.matches("[data-vector-matriz]")) estado.vectores[target.dataset.vectorMatriz] = target.value;
    else if (target.matches("[data-metodo-matriz], [data-factor-matriz]")) estado[target.name] = target.value;
    else if (target.matches("[data-incluir-b]")) {
      estado.incluirB = target.checked;
      actualizarVista();
    } else return;
    ejercicioAnterior = null;
    guardar();
  });

  form.addEventListener("click", ({target}) => {
    if (target.closest("[data-anadir-expresion]")) {
      const caja = entradas.querySelector("[name=expresion_matricial]");
      if (!caja.value.endsWith("\n") && caja.value.trim()) caja.value += "\n";
      caja.focus();
      caja.setSelectionRange(caja.value.length, caja.value.length);
      caja.dispatchEvent(new Event("input", {bubbles: true}));
      return;
    }
    const boton = target.closest("[data-insertar-matriz]");
    if (!boton) return;
    const caja = entradas.querySelector("[name=expresion_matricial]");
    const inicio = caja.selectionStart, fin = caja.selectionEnd;
    const seleccionado = caja.value.slice(inicio,fin);
    const fragmentos = {
      suma: [" + ","",""], resta: [" - ","",""], producto: [" \\cdot ","",""], igualdad: [" = ","",""],
      potencia: ["(",")^{2}","A"], det: ["\\det(",")","A"], inv: ["(",")^{-1}","A"],
      trans: ["(",")^{T}","A"], identidad: ["I_{","}","2"],
    };
    const [antes,despues,defecto] = fragmentos[boton.dataset.insertarMatriz];
    const interior = defecto ? seleccionado || defecto : "";
    caja.setRangeText(antes + interior + despues,inicio,fin,"end");
    caja.focus();
    if (!seleccionado && interior) caja.setSelectionRange(inicio + antes.length,inicio + antes.length + interior.length);
    caja.dispatchEvent(new Event("input",{bubbles:true}));
  });

  function solicitud() {
    const texto = grupo === "determinante_inversa" ? "" : expresion();
    const calculos = leerExpresiones(texto, grupo);
    const {arbol = null, interpretada = ""} = calculos[0] ?? {};
    const matrices = Object.fromEntries(letrasVisibles().map(l => {
      const {filas, columnas, valores} = matriz(l);
      return [l,Array.from({length:filas},(_,i) => Array.from({length:columnas},(_,j) => valores[i]?.[j] ?? ""))];
    }));
    const anterior = ejercicioAnterior;
    return {matrices, escalares: estado.escalares, vectores: estado.vectores, arbol, expresion: texto,
      interpretada, ...(calculos.length > 1 && {expresiones: calculos}), familia_matrices: !anterior,
      estudio_completo: anterior?.estudio_completo ?? Boolean(anterior),
      metodo_determinante: grupo === "determinante_inversa" ? estado.metodo_determinante :
        anterior?.metodo_determinante ?? "reduccion",
      metodo_inversa: grupo === "determinante_inversa" ? estado.metodo_inversa : anterior?.metodo_inversa ?? "gauss",
      incluirB:estado.incluirB, factor:estado.factor};
  }

  function ejemplo() {
    const d = ejemplos[grupo];
    const {A,B} = d.matrices;
    cargarMatrices({A, ...(B && (grupo !== "determinante_inversa" || estado.incluirB) && {B})});
    Object.assign(estado.vectores,d.vectores);
    Object.assign(estado.escalares,d.escalares);
    estado.expresiones[grupo] = d.expresion ?? "";
    ejercicioAnterior = null;
    guardar();
  }

  function limpiar() {
    for (const m of Object.values(estado.matrices)) m.valores = [];
    estado.escalares = {};
    estado.vectores = {};
    estado.expresiones = {};
    estado.factor = "";
    ejercicioAnterior = null;
    firmaOperandos = "";
    guardar();
  }

  return {dibujar, controles:mostrarControles, solicitud, recuperar, ejemplo, limpiar};
}
