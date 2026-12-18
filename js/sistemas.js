(() => {
  function sistemaLatex(A, b) {
    const ecuaciones = A.map((fila, i) => ecuacionFilaLatex([...fila, b[i]], fila.length));
    return `\\begin{cases}${ecuaciones.join(" \\\\ ")}\\end{cases}`;
  }

  function vectorVariablesLatex(cantidad, simbolo = "x") {
    return `\\begin{pmatrix}${Array.from({ length: cantidad }, (_, i) => `${simbolo}_{${i + 1}}`).join(" \\\\ ")}\\end{pmatrix}`;
  }

  function ecuacionMatricialLatexSistema(r) {
    return `${matrixLatex(r.A)}${vectorVariablesLatex(r.numero_variables)}=${vectorLatex(r.b)}`;
  }

  function expresionLatex(indice, expresion, libres) {
    return `x_{${indice + 1}}=${derechaExpresionLatex(expresion, libres)}`;
  }

  function pasosContinuosSistema(pasos, numeroInicial = 1) {
    if (!pasos?.length) {
      return `<p class="rounded-2xl border border-slate-800 bg-slate-950/30 p-4 text-sm text-slate-500">No fueron necesarias operaciones adicionales.</p>`;
    }

    return `<div class="space-y-4">${pasos.map((paso, idx) => `
      <article class="sis-step overflow-hidden rounded-2xl border border-slate-800 bg-slate-950/30" data-pdf-block data-sis-help="${escapeHtml(explicacionPaso(paso))}" tabindex="0">
        <div class="flex items-center gap-3 border-b border-slate-800 bg-slate-900/45 px-4 py-3.5">
          <span class="rounded-full bg-sky-500/10 px-2.5 py-1 text-xs font-extrabold text-sky-400">Paso ${numeroInicial + idx}</span>
          <span class="min-w-0 flex-1 font-bold text-slate-100">${escapeHtml(paso.titulo || "Operación elemental")}</span>
        </div>
        <div class="px-4 py-4">
          <div class="overflow-x-auto rounded-xl border border-slate-800 bg-nexo-950/70 px-3 py-3 text-center">$$${operacionFilaLatex(paso.operacion)}$$</div>
          ${paso.mostrar_matriz !== false || paso.operacion.tipo === "pivote" ? `<div class="mt-3 overflow-x-auto rounded-xl border border-slate-800 bg-nexo-950/70 px-3 py-3 text-center">$$${matrizDelPaso(paso)}$$</div>` : ""}
        </div>
      </article>`).join("")}</div>`;
  }

  function derechaExpresionLatex(expresion, libres) {
    const constante = expresion.constante;
    let derecha = constante === "0" ? "" : formatFrac(constante);
    libres.forEach((libre, i) => {
      derecha += terminoCoefVariableLatex(expresion.terminos[libre], `t_{${i + 1}}`, !derecha);
    });
    return derecha || "0";
  }

  function terminoCoefVariableLatex(coeficiente, contenido, primero = false) {
    if (!coeficiente || coeficiente === "0") return "";
    const magnitud = fracAbsValor(coeficiente);
    const signo = coeficiente.startsWith("-") ? "-" : primero ? "" : "+";
    return `${signo}${magnitud === "1" ? "" : formatFrac(magnitud)}${contenido}`;
  }

  function ecuacionFilaLatex(fila, numeroVariables) {
    let izquierda = "";

    for (let j = 0; j < numeroVariables; j++) {
      const coef = fila[j];
      if (coef === "0") continue;
      izquierda += terminoCoefVariableLatex(coef, `x_{${j + 1}}`, izquierda === "");
    }

    return `${izquierda || "0"}=${formatFrac(fila[numeroVariables])}`;
  }

  function ecuacionConSustitucionesLatex(fila, paso, r) {
    const numeroVariables = r.numero_variables;
    const pivot = paso.variable;
    let izquierda = "";

    for (let j = 0; j < numeroVariables; j++) {
      const coef = fila[j];
      if (coef === "0") continue;

      let contenido = `x_{${j + 1}}`;

      if (j > pivot && r.expresiones_gauss?.[j]) {
        contenido = `\\left(${derechaExpresionLatex(r.expresiones_gauss[j], r.variables_libres || [])}\\right)`;
      }

      izquierda += terminoCoefVariableLatex(coef, contenido, izquierda === "");
    }

    return `${izquierda || "0"}=${formatFrac(fila[numeroVariables])}`;
  }

  function despejeRegresivoLatex(fila, paso, r) {
    const numeroVariables = r.numero_variables;
    const pivot = paso.variable;
    const coefPivot = fila[pivot];

    let derecha = formatFrac(fila[numeroVariables]);

    for (let j = pivot + 1; j < numeroVariables; j++) {
      const coef = fila[j];
      if (coef === "0") continue;

      const expr = r.expresiones_gauss?.[j];
      const contenido = expr
        ? `\\left(${derechaExpresionLatex(expr, r.variables_libres || [])}\\right)`
        : `x_{${j + 1}}`;
      const opuesto = coef.startsWith("-") ? coef.slice(1) : `-${coef}`;
      derecha += terminoCoefVariableLatex(opuesto, contenido);
    }

    const final = derechaExpresionLatex(paso.expresion, r.variables_libres || []);

    if (coefPivot === "1") {
      return `x_{${pivot + 1}}=${derecha}=${final}`;
    }

    if (coefPivot === "-1") {
      return `x_{${pivot + 1}}=-\\left(${derecha}\\right)=${final}`;
    }

    return `x_{${pivot + 1}}=\\dfrac{${derecha}}{${formatFrac(coefPivot)}}=${final}`;
  }

  function sustitucionRegresivaDetalladaSistema(r) {
    const pasos = r.pasos_sustitucion || [];
    if (!pasos.length) {
      return `<p class="rounded-2xl border border-slate-800 bg-slate-950/30 p-4 text-sm text-slate-500">No fue necesaria sustitución regresiva.</p>`;
    }

    return `<div class="space-y-4">${pasos.map((paso, i) => {
      const fila = r.matriz_escalonada?.[paso.fila] || [];
      const tieneSustitucion = fila.slice(paso.variable + 1, r.numero_variables)
        .some(v => v !== "0");

      return `
        <article class="sis-step rounded-2xl border border-slate-800 bg-slate-950/30 p-4 sm:p-5" data-pdf-block data-sis-help="Sustituye las incógnitas ya despejadas, pasa los términos conocidos y divide por el pivote." tabindex="0">
          <div class="mb-4 flex flex-wrap items-center gap-3">
            <span class="grid h-8 w-8 place-items-center rounded-full bg-sky-500/10 text-xs font-extrabold text-sky-400">${i + 1}</span>
            <div>
              <p class="font-extrabold text-white">Despeje de $x_{${paso.variable + 1}}$</p>
            </div>
          </div>

          <div class="grid gap-3 xl:grid-cols-2">
            <div>
              <p class="mb-2 text-xs font-extrabold uppercase tracking-[.16em] text-slate-500">Ecuación de la fila</p>
              <div class="math-card">$$${ecuacionFilaLatex(fila, r.numero_variables)}$$</div>
            </div>

            <div>
              <p class="mb-2 text-xs font-extrabold uppercase tracking-[.16em] text-slate-500">${tieneSustitucion ? "Sustitución de valores conocidos" : "Despeje inicial"}</p>
              <div class="math-card">$$${ecuacionConSustitucionesLatex(fila, paso, r)}$$</div>
            </div>
          </div>

          <div class="mt-3">
            <p class="mb-2 text-xs font-extrabold uppercase tracking-[.16em] text-slate-500">Despeje y resultado</p>
            <div class="math-card">$$${despejeRegresivoLatex(fila, paso, r)}$$</div>
          </div>
        </article>`;
    }).join("")}</div>`;
  }


  const limite = Number($("#sel-ecuaciones").max);
  const celdasMaximas = Number($("#sel-orden").max) ** 2;
  const estado = {
    entrada: "matriz",
    filas: 3,
    columnas: 3,
    A: crearMatrizVacia(limite, limite),
    b: Array(limite).fill(""),
    factores: {L: crearMatrizVacia(limite, limite), U: crearMatrizVacia(limite, limite)},
    entradaLU: false,
    soloLU: false,
  };
  const formulario = $("#sistema-configuracion");
  const campos = $("#sistema-campos");
  const salida = $("#resultado-sistema");
  const metodo = $("#sistema-metodo");
  const editor = $("#sistema-texto");
  const rejilla = $("#sistema-grid");
  const cajasDimension = [$("#sel-ecuaciones"), $("#sel-variables")];
  const cajaOrden = $("#sel-orden");
  const factores = $("#sistema-factores");
  const esIterativo = () => ["iterativos", "gauss-seidel", "jacobi"].includes(metodo.value);
  const esLU = () => metodo.value === "lu";
  const exigeCuadrada = () => ["igualacion", "sustitucion", "reduccion", "inversa", "cramer"].includes(metodo.value);
  const usaFactores = () => esLU() && estado.entradaLU;
  const soloLU = () => esLU() && estado.soloLU;
  const usaEcuaciones = () => !usaFactores() && estado.entrada === "ecuaciones";
  const etiquetaMetodo = () => metodo.selectedOptions[0]?.textContent ?? "";
  const pintar = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  let limpiarGrafica;

  const avisoModo = SwalNexo.mixin({
    toast: true,
    position: "bottom-end",
    timer: 3000,
    showConfirmButton: false,
    width: "min(18rem, calc(100vw - 1.5rem))",
    customClass: {popup: "sis-toast"},
    showClass: {popup: ""},
    hideClass: {popup: ""},
  });
  let traslado;
  let revisionEntrada = 0;

  function notificarModo() {
    void avisoModo.fire({
      title: usaEcuaciones() ? "Modo ecuaciones lineales" : "Modo matriz aumentada",
      text: usaEcuaciones() ? "Escribe x1 para x₁. Enter añade una línea." : "",
    });
  }

  function dibujarMatriz() {
    const {filas, columnas, A, b} = estado;
    const datos = Array.from({length: filas}, (_, i) => `<tr>
      <th scope="row">F<sub>${i + 1}</sub></th>
      ${Array.from({length: columnas}, (_, j) => `<td><input class="matrix-grid-input"
        aria-label="Ecuación ${i + 1}, coeficiente de x${j + 1}" data-fila="${i}" data-columna="${j}"
        value="${escapeHtml(A[i][j])}" placeholder="0" maxlength="40" inputmode="text" autocomplete="off"></td>`).join("")}
      <td class="sis-matrix-b" ${soloLU() ? "hidden" : ""}><input class="matrix-grid-input matrix-b" aria-label="Ecuación ${i + 1}, término independiente"
        data-fila="${i}" value="${escapeHtml(b[i])}" placeholder="0" maxlength="40" inputmode="text" autocomplete="off"></td></tr>`).join("");
    rejilla.innerHTML = `<table class="sis-matrix"><thead><tr><th scope="col" aria-label="Fila"></th>
      ${Array.from({length: columnas}, (_, j) => `<th scope="col">x<sub>${j + 1}</sub></th>`).join("")}
      <th scope="col" class="sis-matrix-b" ${soloLU() ? "hidden" : ""}>b</th></tr></thead><tbody>${datos}</tbody></table>`;
  }

  function dibujarFactores() {
    if (!usaFactores()) return;
    const {filas: orden, columnas} = estado;
    const celdas = (nombre, i, j, valor, fijo = false) => `<input class="matrix-grid-input"
      aria-label="${nombre}, fila ${i+1}, columna ${j+1}"
      data-factor="${nombre}" data-fila="${i}" data-columna="${j}" value="${escapeHtml(valor)}"
      maxlength="40" autocomplete="off" ${fijo ? "readonly" : 'placeholder="0"'}>`;
    factores.innerHTML = ["L", "U"].map(nombre => {
      const filas = Array.from({length: orden}, (_, i) => `<tr><th scope="row">F<sub>${i+1}</sub></th>${
        Array.from({length: nombre === "L" ? orden : columnas}, (_, j) => {
          const fijo = nombre === "L" && j >= i;
          const valor = fijo ? (nombre === "L" && i === j ? "1" : "0") : estado.factores[nombre][i][j];
          return "<td>" + celdas(nombre, i, j, valor, fijo) + "</td>";
        }).join("")}</tr>`).join("");
      return `<section><h3>Matriz ${nombre}</h3><div class="sis-matrix-viewport scroll-thin"><table class="sis-matrix"
        aria-label="Matriz ${nombre}"><tbody>${filas}</tbody></table></div></section>`;
    }).join("");
  }

  function leerFactores() {
    const {filas: orden, columnas} = estado;
    const {A, b} = matrizDirecta();
    if (b.some(v => !v.trim())) throw new Error("Completa el vector b.");
    const resultado = {b};
    if (A.some(fila => fila.some(v => v.trim()))) {
      if (A.some(fila => fila.some(v => !v.trim()))) {
        throw new Error("Completa A para comprobar los factores o deja A vacía para calcularla como LU.");
      }
      resultado.A = A;
    }
    for (const nombre of ["L", "U"]) {
      const valores = $$(`[data-factor="${nombre}"]`, factores).map(input => input.value);
      if (valores.some(v => !v.trim())) throw new Error("Completa las matrices L y U.");
      const ancho = nombre === "U" ? columnas : orden;
      resultado[nombre] = Array.from({length: orden}, (_, i) => valores.slice(i * ancho, (i + 1) * ancho));
    }
    return resultado;
  }


  function dimensionValida(input) {
    return Number.isInteger(input.valueAsNumber) && input.valueAsNumber >= 1 && input.valueAsNumber <= Number(input.max);
  }

  function errorDimensiones() {
    if (cajasDimension.some(input => !dimensionValida(input))) {
      return "Ingresa entre 1 y " + limite + " ecuaciones y variables.";
    }
    if ((usaFactores() && cajasDimension[0].valueAsNumber ** 2 > celdasMaximas) ||
        cajasDimension[0].valueAsNumber * cajasDimension[1].valueAsNumber > celdasMaximas) {
      return "La matriz admite hasta " + celdasMaximas + " coeficientes. Ajusta las filas o columnas.";
    }
    return "";
  }

  function mostrarErrorTamano(mensaje = "") {
    const etiqueta = $("#sistema-tamano");
    etiqueta.textContent = mensaje;
    etiqueta.hidden = !mensaje;
  }

  function sincronizarDimensiones() {
    cajasDimension[0].value = estado.filas;
    cajasDimension[1].value = estado.columnas;
    cajaOrden.value = esIterativo() ? programa8Sistemas.ordenActual() : Math.min(estado.filas, Number(cajaOrden.max));
    [...cajasDimension, cajaOrden].forEach(input => input.removeAttribute("aria-invalid"));
    mostrarErrorTamano();
  }

  function normalizarSubindices(texto) {
    return texto.toLowerCase().replace(/[₀-₉]/g, d => "₀₁₂₃₄₅₆₇₈₉".indexOf(d));
  }

  function latexEditor(linea) {
    const texto = normalizarSubindices(linea).replace(/[−]/g, "-");
    if (!/^[0-9xyzc.,_e=+\-*/×÷\s]+$/.test(texto)) return null;
    return texto
      .replace(/([xc])_?(\d+)/g, "$1_{$2}")
      .replace(/x(?![_\d])/g, "x_{1}")
      .replace(/y/g, "x_{2}").replace(/z/g, "x_{3}")
      .replace(/\bx_\{(\d+)\}\s*[\/÷]\s*(\d+)/g, "\\frac{x_{$1}}{$2}")
      .replace(/(\d+)\s*[\/÷]\s*(\d+)/g, "\\frac{$1}{$2}")
      .replace(/[×*]/g, "\\cdot ").replace(/÷/g, "\\div ")
      .replace(/(?<=[0-9])e([+-]?\d+)/g, "\\times 10^{$1}")
      .replace(/_/g, (s, indice, cadena) => cadena[indice + 1] === "{" ? s : "\\_")
      .replace(/,/g, "{,}");
  }

  function actualizarVistaPrevia() {
    const vista = $("#sistema-vista-previa");
    const lineas = editor.value.split("\n").filter(linea => linea.trim());
    vista.hidden = lineas.length === 0;
    vista.replaceChildren(...lineas.map(linea => {
      const fila = document.createElement("div");
      const latex = latexEditor(linea);
      const render = typeof katex !== "undefined" && latex;
      if (render) katex.render(latex, fila, {throwOnError: false});
      else fila.textContent = linea;
      return fila;
    }));
    if (!usaEcuaciones()) return;
    const indices = [...normalizarSubindices(editor.value).matchAll(/[xc]_?(\d+)|[xyz]/g)]
      .map(([variable, i]) => Number(i || {y: 2, z: 3}[variable] || 1));
    const orden = indices.reduce((max, indice) => Math.max(max, indice), 0);
    cajasDimension[0].value = lineas.length || "";
    cajasDimension[1].value = orden || "";
    cajaOrden.value = orden || "";
    if (esIterativo()) {
      programa8Sistemas.adaptarOrden(orden);
      programa8Sistemas.limpiarResultado();
    }
  }

  function actualizarModo() {
    const ecuaciones = usaEcuaciones();
    const iterativo = esIterativo();
    $("#btn-resolver-sistema").dataset.icon = iterativo ? "iterar" : "resolver-sistema";
    const entradaFactores = usaFactores();
    const cuadrada = exigeCuadrada() || iterativo;
    const switchModo = $("#sistema-modo");
    if (exigeCuadrada() && !ecuaciones && (estado.filas !== estado.columnas || estado.filas > Number(cajaOrden.max))) {
      estado.filas = estado.columnas = Math.min(estado.filas, Number(cajaOrden.max));
    }
    sincronizarDimensiones();
    if (!ecuaciones && !cuadrada) mostrarErrorTamano(errorDimensiones());
    switchModo.disabled = entradaFactores;
    switchModo.setAttribute("aria-checked", String(ecuaciones));
    $("#sistema-modo-texto").textContent = ecuaciones ? "Ecuaciones lineales" : soloLU() ? "Matriz de coeficientes" : "Matriz aumentada";
    $("#sistema-entrada-titulo").textContent = ecuaciones ? "Sistema de ecuaciones lineales" : soloLU() ? "Matriz de coeficientes A" : "Matriz aumentada [A | b]";
    $("#sistema-ecuaciones").hidden = !ecuaciones;
    rejilla.hidden = ecuaciones || iterativo;
    factores.hidden = !entradaFactores;
    $("#sistema-factor-ayuda").hidden = !entradaFactores;
    $("#sistema-factores-campo").hidden = !esLU();
    $("#sistema-usar-factores").disabled = soloLU();
    $("#sistema-usar-factores").checked = entradaFactores;
    $("#sistema-solo-lu").disabled = !esLU() || entradaFactores;
    $("#sistema-solo-lu").checked = soloLU();
    $("#sistema-minimos-campo").hidden = $("#sistema-minimos").disabled = metodo.value !== "gauss-jordan";
    $("#iter-matriz").hidden = ecuaciones || !iterativo;
    $("#iter-vector-entrada").hidden = !iterativo;
    $("#iter-opciones").hidden = !iterativo;
    for (const input of $$("#iter-campos :is(input, select)")) input.disabled = !iterativo;
    cajaOrden.disabled = ecuaciones || !cuadrada;
    $("#sistema-cuadrada").hidden = !cuadrada;
    $("#sistema-solo-lu").closest("label").hidden = !esLU();
    $("#iter-campos").hidden = !iterativo;
    $("#sistema-dimensiones").hidden = cuadrada && !ecuaciones;
    $("#sistema-avanzadas").hidden = metodo.value !== "gauss-jordan" && !esLU();
    cajasDimension.forEach(input => { input.disabled = ecuaciones || cuadrada; });
    programa8Sistemas.limpiarResultado();
    if (ecuaciones) actualizarVistaPrevia();
    else if (!iterativo) dibujarMatriz();
    dibujarFactores();
  }

  function matrizDirecta() {
    return {
      A: estado.A.slice(0, estado.filas).map(fila => fila.slice(0, estado.columnas)),
      b: estado.b.slice(0, estado.filas),
    };
  }

  function cargarMatrizDirecta(A, b) {
    estado.filas = A.length;
    estado.columnas = A[0].length;
    estado.A = ajustarMatriz(A, limite, limite);
    estado.b = Array.from({length: limite}, (_, i) => b[i] ?? "");
    sincronizarDimensiones();
    dibujarMatriz();
  }

  function textoDeMatriz(A, b) {
    const ultima = A[0].length - 1;
    const anotarDimension = A.every(fila => String(fila[ultima]) === "0");
    return A.map((fila, i) => {
      const terminos = fila.flatMap((valor, j) => {
        const coef = String(valor);
        if (coef === "0" && !(i === 0 && j === ultima && anotarDimension)) return [];
        const signo = coef.startsWith("-") ? "-" : "+";
        const magnitud = fracAbsValor(coef);
        return [signo + (magnitud === "1" ? "" : magnitud) + "x" + (j + 1)];
      });
      const izquierda = terminos.join(" ").replace(/^\+/, "").replace(/ ([+-])/g, " $1 ");
      return (izquierda || "0") + " = " + b[i];
    }).join("\n");
  }

  async function cambiarModo() {
    if (campos.disabled || usaFactores()) return;
    const desdeEcuaciones = usaEcuaciones();
    const iterativo = esIterativo();
    campos.disabled = true;
    try {
      if (desdeEcuaciones) {
        const sinCambios = traslado?.texto === editor.value && traslado.iterativo === iterativo && traslado.solo === soloLU();
        if (!sinCambios && editor.value.trim()) {
          const {A, b} = await ejecutarTema({accion: "leer_ecuaciones", ecuaciones: editor.value});
          if (exigeCuadrada() && A.length !== A[0].length) {
            throw new Error("Este método requiere la misma cantidad de ecuaciones y variables.");
          }
          if (iterativo) programa8Sistemas.cargarMatriz(A, b);
          else cargarMatrizDirecta(A, soloLU() ? estado.b : b);
        } else if (!sinCambios) {
          if (iterativo) programa8Sistemas.vaciarMatriz();
          else cargarMatrizDirecta(crearMatrizVacia(estado.filas, estado.columnas), soloLU() ? estado.b : []);
        }
      } else {
        if (!iterativo) {
          const error = exigeCuadrada()
            ? (dimensionValida(cajaOrden) ? "" : "Revisa el orden de A.")
            : errorDimensiones();
          if (error) throw new Error(error);
        }
        const {A, b} = iterativo ? programa8Sistemas.leerEntrada() : matrizDirecta();
        const terminos = soloLU() ? b.map(() => "0") : b;
        const firma = JSON.stringify([A, terminos]);
        let texto = "";
        if (traslado?.firma === firma && traslado.iterativo === iterativo && traslado.solo === soloLU()) {
          texto = traslado.texto;
        } else if ([...A.flat(), ...terminos].some(v => String(v).trim())) {
          const valor = v => String(v).trim() || "0";
          const matriz = await ejecutarTema({
            accion: "leer_ecuaciones", textos_A: A.map(fila => fila.map(valor)), textos_b: terminos.map(valor),
          });
          texto = textoDeMatriz(matriz.A, matriz.b);
          if (texto.length > editor.maxLength) throw new Error("El sistema excede el espacio del editor de ecuaciones.");
        }
        editor.value = texto;
        traslado = {texto, iterativo, solo: soloLU(), firma};
      }
      if (desdeEcuaciones) {
        const {A, b} = iterativo ? programa8Sistemas.leerEntrada() : matrizDirecta();
        traslado = {texto: editor.value, iterativo, solo: soloLU(),
          firma: JSON.stringify([A, soloLU() ? b.map(() => "0") : b])};
      }
      estado.entrada = desdeEcuaciones ? "matriz" : "ecuaciones";
      campos.disabled = false;
      actualizarModo();
      (usaEcuaciones() ? editor : $("#sistema-modo")).focus();
      notificarModo();
    } catch (error) {
      campos.disabled = false;
      await SwalNexo.fire({icon: "warning", title: "Revisa el sistema antes de cambiar de modo", text: error.message});
      (desdeEcuaciones ? editor : $("#sistema-modo")).focus();
    } finally {
      campos.disabled = false;
    }
  }

  function cargarEjemploDirecto() {
    const A = esLU() ? [["3","-7","-2"],["-3","5","1"],["6","-4","0"]] : [["1", "2", "-1"], ["2", "-1", "1"], ["3", "1", "2"]];
    const b = esLU() ? ["-7","5","2"] : ["4", "5", "11"];
    if (usaFactores()) {
      estado.filas = estado.columnas = 3;
      const L = [["1","0","0"],["-1","1","0"],["2","-5","1"]];
      const U = [["3","-7","-2"],["0","-2","-1"],["0","0","-1"]];
      estado.factores.L = ajustarMatriz(L, limite, limite);
      estado.factores.U = ajustarMatriz(U, limite, limite);
      cargarMatrizDirecta(A, b);
      dibujarFactores();
      $("input:not([readonly])", factores)?.focus();
    } else if (usaEcuaciones()) {
      traslado = null;
      editor.value = textoDeMatriz(A, soloLU() ? b.map(() => "0") : b);
      actualizarVistaPrevia();
      editor.focus();
    } else {
      cargarMatrizDirecta(A, soloLU() ? estado.b : b);
      $("input", rejilla).focus();
    }
  }

  function reiniciarSistema() {
    limpiarGrafica?.();
    limpiarGrafica = null;
    estado.filas = estado.columnas = 3;
    estado.A = crearMatrizVacia(limite, limite);
    estado.b = Array(limite).fill("");
    estado.entradaLU = estado.soloLU = false;
    $("#sistema-minimos").checked = false;
    estado.factores = {L: crearMatrizVacia(limite, limite), U: crearMatrizVacia(limite, limite)};
    editor.value = "";
    traslado = null;
    actualizarModo();
    salida.classList.add("hidden");
    salida.replaceChildren();
    formulario.hidden = false;
    (usaEcuaciones() ? editor : usaFactores() ? $("input:not([readonly])", factores) : $("input", rejilla))?.focus();
    desplazarEjercicio($("#vista-sistemas"));
  }

  function abrirProgreso(titulo, mensaje) {
    void SwalNexo.fire({
      title: titulo,
      html: `<div class="iter-progreso-caja"><progress data-sis-progress max="100" value="0"
        aria-label="Progreso de la operación"></progress><strong data-sis-percent>0%</strong></div>
        <p data-sis-status role="status">${escapeHtml(mensaje)}</p>`,
      showConfirmButton: false,
      allowOutsideClick: false,
      allowEscapeKey: false,
    });
    return (porcentaje, texto) => {
      const modal = Swal.getHtmlContainer();
      if (!$("[data-sis-progress]", modal || document)) return;
      $("[data-sis-progress]", modal).value = porcentaje;
      $("[data-sis-percent]", modal).textContent = `${porcentaje}%`;
      $("[data-sis-status]", modal).textContent = texto;
    };
  }

  function leerEntradaDirecta() {
    const minimos = metodo.value === "gauss-jordan" && $("#sistema-minimos").checked
      ? {minimos_no_negativos: true} : {};
    if (exigeCuadrada() && !usaEcuaciones() && !dimensionValida(cajaOrden)) {
      throw new Error("El orden de A debe ser un entero entre 1 y " + cajaOrden.max + ".");
    }
    if (usaFactores()) {
      const error = errorDimensiones();
      if (error) throw new Error(error);
      return {factores: leerFactores()};
    }
    if (usaEcuaciones()) {
      if (!editor.value.trim()) throw new Error("Escribe al menos una ecuación.");
      return {ecuaciones: editor.value, ...minimos, ...(soloLU() && {solo_lu: true})};
    }
    const error = !exigeCuadrada() && errorDimensiones();
    if (error) throw new Error(error);
    const {A: textos_A, b: textos_b} = matrizDirecta();
    if ([...textos_A.flat(), ...(soloLU() ? [] : textos_b)].some(v => !v.trim())) {
      throw new Error("Completa todas las celdas de la matriz aumentada. Escribe 0 donde no haya coeficiente.");
    }
    return soloLU() ? {textos_A, solo_lu: true} : {textos_A, textos_b, ...minimos};
  }

  async function resolverDirecto() {
    let datos;
    try {
      datos = leerEntradaDirecta();
    } catch (error) {
      await SwalNexo.fire({icon: "warning", title: "Revisa la entrada", text: error.message});
      const dimensiones = exigeCuadrada() ? [cajaOrden] : cajasDimension;
      (usaEcuaciones() ? editor : dimensiones.find(input => !dimensionValida(input)) ||
        $$("input", usaFactores() ? factores : rejilla).find(input => !input.value.trim()))?.focus();
      return;
    }
    const revision = revisionEntrada;
    const informar = abrirProgreso("Resolviendo el sistema", "Preparando los datos");
    campos.disabled = true;
    try {
      await pintar();
      if (revision !== revisionEntrada) { Swal.close(); return; }
      const seleccionado = metodo.value;
      const resultado = await ejecutarConProgreso({accion: "sistemas", metodo: seleccionado, ...datos}, informar);
      if (revision !== revisionEntrada) { Swal.close(); return; }
      resultado.metodoEtiqueta = etiquetaMetodo();
      resultado.metodoSeleccionado = seleccionado;
      informar(92, "Preparando las expresiones y los procedimientos");
      limpiarGrafica?.();
      renderResultadoSistema(resultado);
      registrarEjercicio("sistemas", {metodo: seleccionado, entrada: datos}, etiquetaMetodo() + " · " +
        resultado.A.length + "×" + resultado.numero_variables);
      informar(100, "Sistema resuelto");
      await pintar();
      Swal.close();
      formulario.hidden = true;
      salida.classList.remove("hidden");
      const tab = resultado.detalleMetodo ? "metodo" : metodo.value === "gauss-jordan" ? "gauss-jordan" : "gauss";
      activarTabResultado(tab, true);
      desplazarEjercicio(salida);
    } catch (error) {
      if (revision === revisionEntrada) mostrarError(error, "No se pudo resolver el sistema");
      else Swal.close();
    } finally {
      campos.disabled = false;
    }
  }

  cajasDimension.forEach(input => input.addEventListener("input", () => {
    const mensaje = errorDimensiones();
    for (const caja of cajasDimension) {
      if (mensaje) caja.setAttribute("aria-invalid", "true");
      else caja.removeAttribute("aria-invalid");
    }
    mostrarErrorTamano(mensaje);
    if (mensaje) return;
    estado.filas = cajasDimension[0].valueAsNumber;
    estado.columnas = cajasDimension[1].valueAsNumber;
    dibujarMatriz();
    dibujarFactores();
  }));

  cajaOrden.addEventListener("input", () => {
    if (!dimensionValida(cajaOrden)) {
      cajaOrden.setAttribute("aria-invalid", "true");
      return;
    }
    if (esIterativo()) {
      programa8Sistemas.adaptarOrden(cajaOrden.valueAsNumber);
      return;
    }
    estado.filas = estado.columnas = cajaOrden.valueAsNumber;
    sincronizarDimensiones();
    dibujarMatriz();
    dibujarFactores();
  });
  factores.addEventListener("input", ({target}) => {
    const {factor, fila, columna} = target.dataset;
    if (factor) estado.factores[factor][fila][columna] = target.value;
  });
  rejilla.addEventListener("input", ({target}) => {
    if (!target.matches("input[data-fila]")) return;
    const {fila, columna} = target.dataset;
    if (columna === undefined) estado.b[fila] = target.value;
    else estado.A[fila][columna] = target.value;
  });
  function limpiarResultado() {
    limpiarGrafica?.();
    limpiarGrafica = null;
    salida.replaceChildren();
    salida.classList.add("hidden");
    formulario.hidden = false;
  }

  metodo.addEventListener("change", () => {
    revisionEntrada++;
    limpiarResultado();
    actualizarModo();
  });
  document.addEventListener("nexo:vista", ({detail}) => {
    if (detail !== "sistemas" || document.documentElement.dataset.pagina !== "iterativos" ||
        esIterativo()) return;
    revisionEntrada++;
    limpiarResultado();
    metodo.value = "iterativos";
    actualizarModo();
  });
  $("#sistema-modo").addEventListener("click", cambiarModo);
  $("#sistema-solo-lu").addEventListener("change", ({target}) => {
    estado.soloLU = target.checked;
    actualizarModo();
  });
  $("#sistema-usar-factores").addEventListener("change", ({target}) => {
    estado.entradaLU = target.checked;
    if (target.checked && estado.filas > Number(cajaOrden.max)) estado.filas = Number(cajaOrden.max);
    actualizarModo();
  });
  editor.addEventListener("input", actualizarVistaPrevia);
  $("#btn-ejemplo-sistema").addEventListener("click", async () => {
    revisionEntrada++;
    if (!esIterativo()) return cargarEjemploDirecto();
    const boton = $("#btn-ejemplo-sistema");
    boton.disabled = true;
    const enEcuaciones = usaEcuaciones();
    try {
      const ejemplo = await programa8Sistemas.ejemplo(enEcuaciones);
      if (!ejemplo || !usaEcuaciones() || !esIterativo()) return;
      traslado = null;
      editor.value = textoDeMatriz(ejemplo.A, ejemplo.b);
      actualizarVistaPrevia();
      editor.focus();
    } finally {
      boton.disabled = false;
    }
  });
  formulario.addEventListener("submit", evento => {
    evento.preventDefault();
    if (campos.disabled) return;
    if (esIterativo()) {
      void programa8Sistemas.resolver(usaEcuaciones() ? editor.value : null, "iterativos", undefined, metodo.value);
    } else void resolverDirecto();
  });

  function restaurarSistema({metodo: id, entrada}) {
    const opcion = id === "sor" ? "iterativos" : id;
    if (!Array.from(metodo.options).some(op => op.value === opcion)) return false;
    revisionEntrada++;
    limpiarResultado();
    metodo.value = opcion;
    traslado = null;
    estado.entrada = entrada.ecuaciones ? "ecuaciones" : "matriz";
    estado.entradaLU = Boolean(entrada.factores);
    estado.soloLU = Boolean(entrada.solo_lu);
    $("#sistema-minimos").checked = Boolean(entrada.minimos_no_negativos);
    editor.value = entrada.ecuaciones ?? "";
    if (entrada.factores) {
      const {L, U, A, b} = entrada.factores;
      estado.filas = L.length;
      estado.columnas = U[0].length;
      estado.factores = {L: ajustarMatriz(L, limite, limite), U: ajustarMatriz(U, limite, limite)};
      cargarMatrizDirecta(A ?? crearMatrizVacia(L.length, U[0].length), b);
    } else if (entrada.textos_A) cargarMatrizDirecta(entrada.textos_A, entrada.textos_b ?? []);
    actualizarModo();
    if (esIterativo()) programa8Sistemas.restaurarEntrada(entrada);
    return true;
  }

  document.addEventListener("nexo:recuperar", ({detail}) => {
    if (detail.vista !== "sistemas" || campos.disabled || !restaurarSistema(detail.datos)) return;
    if (esIterativo()) {
      const id = detail.datos.metodo;
      void programa8Sistemas.resolver(usaEcuaciones() ? editor.value : null, id === "sor" ? id : "iterativos",
        detail.datos.entrada.omega, id);
    } else formulario.requestSubmit();
  });

  document.addEventListener("nexo:ejemplo-taller", ({detail}) => {
    if (detail === "sistemas") restaurarSistema({metodo: "gauss", entrada: {
      textos_A: [["2", "1"], ["1", "-1"]], textos_b: ["5", "1"],
    }});
  });

  document.addEventListener("nexo:precargar", ({detail: {e, datos, sistema}}) => {
    if (vistaActual === "sistemas") restaurarSistema(entradaSistemaGuia(e, datos, sistema));
  });

  dibujarMatriz();
  actualizarModo();


  function formula(latex) {
    return `<div class="sis-formula">$$${escapeHtml(latex)}$$</div>`;
  }

  function ficha(titulo, contenido, ayuda, tono = "") {
    return `<section class="sis-result-card"${tono ? ` data-tono="${tono}"` : ""} data-sis-help="${escapeHtml(ayuda)}" data-pdf-block tabindex="0">
      <h3>${titulo}</h3>${contenido}</section>`;
  }

  function fila(columnas, ...fichas) {
    return `<div class="sis-result-row sis-cols-${columnas}" data-pdf-group="${columnas}">${fichas.join("")}</div>`;
  }

  const listaLatex = valores => valores.join(",\\;") || "\\varnothing";
  const tupla = valores => `\\left(${valores.join(",\\;")}\\right)`;
  const tituloSeccion = titulo => `<h2 class="sis-section-title" data-pdf-heading>${titulo}</h2>`;
  const ayudaExpresiones = "Lee las incógnitas de las filas con pivote y asigna un parámetro real a cada incógnita libre.";

  function conjuntoSistema(r) {
    if (r.tipo === "inconsistente") return "S=\\varnothing";
    const elementos = r.expresiones_rref.map(e => derechaExpresionLatex(e, r.variables_libres));
    const condicion = r.variables_libres.length ? `\\mid t\\in\\mathbb R^{${r.variables_libres.length}}` : "";
    return `S=\\left\\{${tupla(elementos)}${condicion}\\right\\}\\subseteq\\mathbb R^{${r.numero_variables}}`;
  }

  function solucionHorizontal(r, expresiones = r.expresiones_rref) {
    if (!expresiones) {
      const contradiccion = r.fila_contradiccion_datos?.at(-1);
      return formula(contradiccion ? `0=${formatFrac(contradiccion)},\\qquad S=\\varnothing` : "S=\\varnothing");
    }
    const variables = expresiones.map((e, i) =>
      `<span>$${escapeHtml(expresionLatex(i, e, r.variables_libres))}$</span>`
    );
    if (r.variables_libres.length) {
      variables.push(`<span>$t\\in\\mathbb R^{${r.variables_libres.length}}$</span>`);
    }
    return `<div class="sis-horizontal">${variables.join("")}</div>`;
  }

  function parametrizacion(r) {
    if (r.tipo === "inconsistente") return "S=\\varnothing";
    let latex = `\\boldsymbol{x}=${tupla(r.solucion_particular.map(formatFrac))}`;
    r.direcciones.forEach((direccion, i) => {
      latex += `+t_{${i + 1}}${tupla(direccion.map(formatFrac))}`;
    });
    return latex;
  }


  function resumenSistema(r) {
    const m = r.numero_ecuaciones;
    const n = r.numero_variables;
    return `
      ${fila(2,
        ficha("Matriz aumentada", formula(matrixLatex(r.matriz_inicial, true)), "Cada fila representa una ecuación. La última columna contiene el término independiente."),
        ficha("Sistema de ecuaciones", formula(sistemaLatex(r.A, r.b)), "Cada fila reúne los coeficientes y el término independiente de una ecuación."))}
      ${fila(2,
        ficha("Tipo de matriz", `<p>${n === m ? "Cuadrada" : "Rectangular"} en A</p><p>${escapeHtml(r.forma_inicial.clasificacion)} en [A | b]</p>`,
          "Compara filas y columnas de A. En la aumentada, examina la posición de los pivotes y los ceros que los rodean."),
        ficha("Tamaño de la matriz", formula(`A:\\ ${m}\\times${n}\\qquad [A\\mid b]:\\ ${m}\\times${n + 1}`),
          "Las ecuaciones determinan las filas y las variables determinan las columnas de A. La aumentada suma la columna b."))}
      ${fila(2,
        ficha("Matriz de coeficientes", formula(`A=${matrixLatex(r.A)}`), "Una incógnita ausente tiene coeficiente cero."),
        ficha("Vector b", formula(`b=${vectorLatex(r.b)}`), "Reúne los términos independientes en el orden de las ecuaciones."))}`;
  }

  function solucionSistema(r) {
    const n = r.numero_variables;
    const incompatible = r.tipo === "inconsistente";
    const tipo = {unica: "Solución única", infinitas: "Infinitas soluciones", inconsistente: "Sin solución"}[r.tipo];
    const a = `\\operatorname{rg}(A)`;
    const ab = `\\operatorname{rg}([A\\mid b])`;
    const rango = `${a}=${r.rango_A},\\quad ${ab}=${r.rango_aumentada}`;
    const criterio = incompatible ? `${a}=${r.rango_A}<${r.rango_aumentada}=${ab}`
      : `${a}=${ab}=${r.rango_A}${r.tipo === "unica" ? "=n" : "<" + n + "=n"}`;
    const cuenta = incompatible ? "" : formula(`n-${a}=${n}-${r.rango_A}=${n - r.rango_A}`);
    const geometria = r.rango_A === 0 ? "Todo el espacio" : ["Un punto", "Una recta", "Un plano"][n - r.rango_A];
    const interseccion = n <= 3 && r.numero_ecuaciones >= 2 ? (incompatible ? "Vacía" : geometria) : "";
    const xIndices = indices => listaLatex(indices.map(i => `x_{${i + 1}}`));
    const escalonada = matrixLatex(r.matriz_escalonada, true, (valor, i) =>
      i === r.fila_contradiccion ? resaltarEntrada(valor, "aviso") : formatFrac(valor));
    const pivotes = new Set(r.posiciones_pivote.map(([i, j]) => `${i},${j}`));
    const reducida = matrixLatex(r.matriz_rref, true, (valor, i, j) => {
      const contradictoria = incompatible && r.matriz_rref[i].slice(0, -1).every(v => v === "0") &&
        r.matriz_rref[i].at(-1) !== "0";
      const entrada = contradictoria ? resaltarEntrada(valor, "aviso") : formatFrac(valor);
      return pivotes.has(`${i},${j}`) ? `\\htmlClass{sis-pivote}{${entrada}}` : entrada;
    });
    const homogeneidad = r.es_homogeneo ? (r.tiene_solucion_no_trivial
      ? "<p>La solución trivial y soluciones no triviales.</p>"
      : "<p>Únicamente la solución trivial.</p>") + formula("\\mathbf x=\\mathbf 0") : "";
    const comprobacion = incompatible
      ? ficha("Fila contradictoria", formula(matrixLatex([r.fila_contradiccion_datos], true,
        valor => resaltarEntrada(valor, "aviso"))) + solucionHorizontal(r),
        "Todos los coeficientes de la fila son cero y el término independiente es distinto de cero.")
      : fila(2, ...r.comprobaciones.map((comp, i) => ficha(`Ecuación ${comp.ecuacion}`,
        formula(comprobacionLatex(comp, r, i)),
        r.tipo === "infinitas"
          ? "Sustituye las expresiones paramétricas. Los coeficientes de los parámetros se anulan."
          : "Sustituye cada valor resuelto y compara el resultado con el término independiente.")));
    return `
      ${fila(3,
        ficha(`Conjunto solución en R<sup>${n}</sup>`, formula(conjuntoSistema(r)), "Reúne las coordenadas de la solución en una tupla."),
        ficha("Tipo de solución", `<p>${tipo}</p>` + formula(criterio) +
          (interseccion ? `<p><strong>Intersección</strong> · ${interseccion}</p>` : ""),
          "Compara los rangos y, si coinciden, compáralos con la cantidad de variables."),
        ficha("Homogeneidad", `<p>${escapeHtml(r.naturaleza_sistema)}</p>` + homogeneidad, "Cuando b es cero, la solución trivial siempre existe. Una variable libre permite soluciones no triviales."))}
      ${fila(2,
        ficha("Forma escalonada (REF)", formula(escalonada), "Gauss coloca ceros debajo de los pivotes. Una fila contradictoria se destaca en ámbar."),
        ficha("Forma escalonada reducida (RREF)", formula(reducida), "Los círculos indican los pivotes normalizados a 1. Gauss-Jordan coloca ceros por encima y por debajo."))}
      ${fila(4,
        ficha("Columnas pivote", formula(listaLatex(r.columnas_pivote.map(i => `C_{${i + 1}}`))), "Ubica las entradas principales dentro de las columnas de A."),
        ficha("Variables básicas", formula(xIndices(r.variables_basicas)), "Son las incógnitas asociadas a las columnas pivote de A."),
        ficha("Variables libres", incompatible ? "<p>Sin parametrización</p>" : formula(xIndices(r.variables_libres)) + cuenta,
          "Para un sistema compatible, su cantidad es el número de incógnitas menos el rango de A."),
        ficha("Rango", formula(rango), "Cuenta los pivotes en A y en la matriz aumentada."))}
      ${ficha(r.tipo === "infinitas" ? "Solución parametrizada" : tipo, solucionHorizontal(r), ayudaExpresiones, r.tipo === "inconsistente" ? "" : "solucion")}
      ${r.generador_entero ? ficha(r.generador_positivo ? "Generador entero positivo mínimo" : "Generador entero primitivo",
        formula(`\\mathbf x=t${tupla(r.generador_entero.map(formatFrac))},\\quad t\\in\\mathbb R`),
        "Multiplica por el mínimo común múltiplo de los denominadores y divide los enteros por su máximo común divisor.") : ""}
      ${minimosSistema(r.minimos_no_negativos)}
      ${tituloSeccion("Comprobación")}
      ${comprobacion}`;
  }

  function minimosSistema(minimos) {
    if (!minimos) return "";
    const contenido = minimos.estado === "calculado"
      ? formula(`(\\min x_1,\\ldots,\\min x_{${minimos.valores.length}})=${tupla(minimos.valores.map(formatFrac))}`) +
        "<p>Cada mínimo se calcula por separado y puede alcanzarse en una solución distinta.</p>"
      : `<p>${minimos.estado === "inviable" ? "El sistema carece de soluciones con todas las componentes no negativas."
        : "El sistema supera el límite de combinaciones de columnas de este cálculo."}</p>`;
    return ficha("Mínimos de las variables con x ≥ 0", contenido,
      "Se comparan las soluciones básicas no negativas para minimizar cada variable entre las soluciones de Ax = b.");
  }

  function comprobacionLatex(comp, r, i) {
    const productos = comp.terminos.map((t, j) => {
      const derecha = r.tipo === "infinitas"
        ? derechaExpresionLatex(r.expresiones_rref[j], r.variables_libres)
        : formatFrac(t.valor);
      if (t.coeficiente === "0") return "";
      const negativo = t.coeficiente.startsWith("-");
      return `${negativo ? "-" : "+"}${formatFrac(fracAbsValor(t.coeficiente))}\\left(${derecha}\\right)`;
    }).join("").replace(/^\+/, "") || "0";
    const componentes = r.comprobaciones_parametricas?.[i] ?? [];
    const valor = componentes.reduce((expr, c, j) => c === "0" ? expr :
      `${expr}${c.startsWith("-") ? "" : "+"}${formatFrac(c)}t_{${j + 1}}`, formatFrac(comp.resultado));
    const cumple = comp.cumple && componentes.every(c => c === "0");
    const b = formatFrac(comp.esperado);
    return `\\begin{gathered}${productos}\\\\=${valor}` +
      `${cumple ? "=" : "\\ne"}b_{${comp.ecuacion}}${cumple ? `=${b}\\;\\checkmark` : `\\;\\left(b_{${comp.ecuacion}}=${b}\\right)`}\\end{gathered}`;
  }


  function resaltarEntrada(valor, tipo) {
    const color = tipo === "aviso" ? "#f9c682" : "#9accf0";
    return `{\\color{${color}}${formatFrac(valor)}}`;
  }

  function matrizDelPaso(paso) {
    const op = paso.operacion;
    const filas = op.tipo === "intercambio" ? [Number(op.fila_a), Number(op.fila_b)]
      : [Number(op.destino ?? op.fila)];
    const col = Number(op.columna);
    const pivote = Number(op.origen ?? op.fila);
    return matrixLatex(paso.matriz, true, (valor, i, j) => {
      if (j === col && (i === pivote || i === Number(op.destino))) return resaltarEntrada(valor, "aviso");
      return filas.includes(i) ? resaltarEntrada(valor, "fila") : formatFrac(valor);
    });
  }

  function explicacionPaso(paso) {
    const op = paso.operacion;
    if (op.tipo === "pivote") {
      const disponibles = paso.matriz.slice(Number(op.desde_fila)).map(fila => fila[op.columna]).filter(v => v !== "0");
      const columna = op.aumentada ? "la columna aumentada" : "la columna " + (Number(op.columna) + 1);
      return `En ${columna}, los candidatos no nulos son ${disponibles.join(", ")}. Se usa ${op.valor} en F${Number(op.fila) + 1}, de menor valor absoluto.`;
    }
    if (op.tipo === "combinacion") {
      return `En F${Number(op.destino) + 1} se elimina ${op.b} usando el pivote ${op.p} de F${Number(op.origen) + 1} y el multiplicador ${op.k}.`;
    }
    return {
      inicial: "La aumentada reúne los coeficientes y términos independientes.",
      intercambio: "Las dos filas resaltadas cambian de posición y conservan un sistema equivalente.",
      mcm: `La fila resaltada se multiplica por ${op.multiplo} para eliminar denominadores.`,
      normalizacion: `Se divide la fila resaltada entre ${op.pivote} para que el pivote valga uno.`,
    }[op.tipo] || "Aplica una operación elemental a las ecuaciones del sistema.";
  }

  function componentesVectoriales(r) {
    if (!r.direcciones?.length) return "";
    const direcciones = r.direcciones.map((d, i) =>
      `\\mathbf v_{${i + 1}}=${tupla(d.map(formatFrac))}`);
    return formula(`\\begin{gathered}\\mathbf p=${tupla(r.solucion_particular.map(formatFrac))}\\\\${direcciones.join(",\\quad ")}\\end{gathered}`);
  }

  function procedimientoSistema(r, jordan) {
    const gauss = r.pasos_gauss;
    const reduccion = r.pasos_jordan.filter(paso => paso.operacion.tipo !== "retomar");
    const inicial = tituloSeccion("Eliminación de Gauss") + (r.procedimiento_compacto
      ? '<p class="sis-metodo-nota">Para este tamaño se muestran las matrices finales de la reducción, los pivotes y la comprobación.</p>'
      : pasosContinuosSistema(gauss));
    if (jordan) {
      return inicial + tituloSeccion("Reducción de Gauss-Jordan") +
        (reduccion.length ? pasosContinuosSistema(reduccion, gauss.length + 1) : "") +
        ficha("Forma escalonada reducida (RREF)", formula(matrixLatex(r.matriz_rref, true)),
          "Lee la matriz después de normalizar los pivotes y eliminar las entradas que quedan por encima.") +
        tituloSeccion("Soluciones de Gauss-Jordan") +
        fila(2,
          ficha("Por incógnitas", solucionHorizontal(r), ayudaExpresiones),
          ficha("Forma vectorial", formula(parametrizacion(r)) + componentesVectoriales(r), "Agrupa los términos constantes y los coeficientes de cada parámetro en tuplas."));
    }
    return inicial + ficha("Forma escalonada (REF)", formula(matrixLatex(r.matriz_escalonada, true)),
      "Lee la matriz después de eliminar las entradas situadas debajo de cada pivote.") +
      (r.pasos_sustitucion?.length ? tituloSeccion("Sustitución regresiva") + sustitucionRegresivaDetalladaSistema(r) : "") +
      ficha("Solución por Gauss", solucionHorizontal(r, r.expresiones_gauss),
        "Despeja desde la última fila con pivote y sustituye esas expresiones en las ecuaciones anteriores.");
  }


  function vectorColumna(valores) {
    return `\\begin{bmatrix}${valores.join(" \\\\ ")}\\end{bmatrix}`;
  }

  function combinacionesSistema(r) {
    const columnas = r.columnas_vectores.map(v => vectorColumna(v.map(formatFrac)));
    const b = vectorColumna(r.b.map(formatFrac));
    const compatible = r.es_combinacion_lineal;
    const vectorial = columnas.map((v, j) => `x_{${j + 1}}${v}`).join("+");
    const ecuacion = formula(vectorial + "=" + b);
    let sustitucion = "";
    let desarrollo = "";
    if (compatible) {
      const productos = r.comprobaciones.map((c, i) => c.terminos.map((t, j) =>
        derechaExpresionLatex({
          constante: t.producto, terminos: r.productos_parametricos?.[i]?.[j] ?? {},
        }, r.variables_libres)));
      const abreviado = columnas.map((_, j) => vectorColumna(productos.map(f => f[j]))).join("+");
      const filas = productos.map((fila, i) => {
        const terminos = fila.map(v => `\\left(${v}\\right)`).join("+");
        return `F_{${i + 1}}&:\\quad ${terminos}=${formatFrac(r.b[i])}`;
      });
      const conSolucion = columnas.map((v, j) =>
        `\\left(${derechaExpresionLatex(r.expresiones_rref[j], r.variables_libres)}\\right)${v}`).join("+");
      sustitucion = ficha("Sustitución de los coeficientes", formula(`${conSolucion}=${b}\\quad\\Longrightarrow\\quad ${abreviado}=${b}`),
        "Se reemplaza cada incógnita por su valor o por su expresión en función de los parámetros.");
      desarrollo = formula(`\\begin{aligned}${filas.join("\\\\")}\\end{aligned}`);
    } else {
      sustitucion = "<p>El sistema es incompatible. No existe un conjunto de coeficientes que produzca b.</p>";
    }
    const independiente = r.columnas_linealmente_independientes;
    const relacion = r.relacion_columnas.map((coef, j) =>
      terminoCoefVariableLatex(coef, `\\mathbf a_{${j + 1}}`, true)).filter(Boolean)
      .map((t, i) => i && !t.startsWith("-") ? "+" + t : t).join("");
    const m = r.numero_ecuaciones;
    const generaTodo = r.rango_A === m;
    const generadoras = r.columnas_pivote.map(j => `\\mathbf a_{${j + 1}}=${columnas[j]}`);
    return tituloSeccion("Combinación lineal") +
      fila(2,
        ficha("Ecuación matricial", formula(ecuacionMatricialLatexSistema(r)),
          "Multiplica la matriz de coeficientes por el vector de incógnitas para obtener b."),
        ficha("Ecuación vectorial", ecuacion,
          "Expresa el producto Ax como suma de las columnas de A ponderadas por las incógnitas.")) +
      sustitucion +
      (desarrollo ? ficha("Desarrollo por filas", desarrollo,
        "Suma los productos de la misma fila y compara con la componente de b.") : "") +
      tituloSeccion("Independencia lineal") +
      ficha("Columnas de A", `<p>El conjunto es linealmente ${independiente ? "independiente" : "dependiente"}.</p>` +
        formula(`\\operatorname{rg}(A)=${r.rango_A}${independiente ? "=n" : "<" + r.numero_variables + "=n"}`) +
        (relacion ? formula(relacion + "=\\mathbf 0") : ""),
        "Si el rango es menor que el número de columnas, existe una relación lineal con al menos un coeficiente no nulo.") +
      tituloSeccion("Espacio generado") +
      ficha("Columnas generadoras", `<p>${generaTodo ? "Las columnas generan todo" : "Las columnas generan un subespacio propio de"} ℝ<sup>${m}</sup>.</p>` +
        formula(`\\operatorname{rg}(A)=${r.rango_A}${generaTodo ? "=m" : "<" + m + "=m"}`) +
        (generadoras.length ? formula(generadoras.join(",\\qquad ")) : formula("\\operatorname{Col}(A)=\\{\\mathbf 0\\}")) +
        formula(`\\mathbf b${compatible ? "\\in" : "\\notin"}\\operatorname{Col}(A)`) +
        `<p>b ${compatible ? "es" : "no es"} una combinación lineal de las columnas de A.</p>`,
        "Las columnas originales de A que ocupan posiciones pivote forman una base del espacio columna.");
  }

  const pestanas = [
    ["resumen", "Resumen", "analizar", resumenSistema],
    ["solucion", "Solución", "comprobar", solucionSistema],
    ["gauss", "Gauss", "escalonar", r => procedimientoSistema(r, false)],
    ["gauss-jordan", "Gauss-Jordan", "reduccion", r => procedimientoSistema(r, true)],
    ["combinaciones", "Combinaciones Lineales", "combinaciones", combinacionesSistema],
    ["grafica", "Gráfica", "grafica-sistema", r => ficha("Conjunto solución",
      `${r.numero_variables <= 3 ? `<label class="sis-graph-toggle" data-sis-graph-controls>
        <input id="sistema-ver-ecuaciones" type="checkbox" checked> Mostrar ecuaciones originales</label>` : ""}
      <div id="sistema-grafica" aria-label="Gráfica del conjunto solución"></div>`,
      "La dimensión de la gráfica es el número de incógnitas. El punto particular y las direcciones libres definen el conjunto solución.") + formula(conjuntoSistema(r))],
  ];

  function activarTabResultado(id, enfocar = false) {
    $$('[role="tab"]', salida).forEach(tab => {
      const activo = tab.dataset.systemResultTab === id;
      tab.classList.toggle("system-result-tab-active", activo);
      tab.setAttribute("aria-selected", String(activo));
      tab.tabIndex = activo ? 0 : -1;
      if (activo && enfocar) tab.focus({preventScroll: true});
    });
    $$('[role="tabpanel"]', salida).forEach(panel => {
      panel.hidden = panel.dataset.systemResultPanel !== id;
    });
    if (id === "grafica") salida.dispatchEvent(new Event("graficar-sistema"));
  }


  function despliegue(titulo, contenido, abierto = false) {
    return `<details class="sis-metodo-detalle" ${abierto ? "open" : ""}>
      <summary data-pdf-heading>${escapeHtml(titulo)}</summary>${contenido}</details>`;
  }

  function matrizConCorte(matriz, corte) {
    if (corte === matriz[0].length - 1) return matrixLatex(matriz, true);
    const formato = "c".repeat(corte) + "|" + "c".repeat(matriz[0].length - corte);
    return "\\left[\\begin{array}{" + formato + "}" +
      matriz.map(f => f.map(formatFrac).join("&")).join("\\\\") + "\\end{array}\\right]";
  }

  function etapaMatricial(titulo, etapa, etiquetaInicial, etiquetaFinal, corte, abierta = false) {
    const mat = A => corte ? matrizConCorte(A, corte) : matrixLatex(A);
    const pasos = [];
    if (etapa.pasos[0]?.matriz) {
      pasos.push(...etapa.pasos.map(p => ficha(escapeHtml(p.descripcion), formula(mat(p.matriz)), "")));
    } else {
      for (let i = 0; i < etapa.pasos.length; i += 12) {
        const operaciones = etapa.pasos.slice(i, i + 12).map(p => "<li>" + escapeHtml(p.descripcion) + "</li>");
        pasos.push(ficha("Operaciones de fila", "<ol class='sis-operaciones' start='" + (i + 1) + "'>"
          + operaciones.join("") + "</ol>", ""));
      }
    }
    return despliegue(titulo, ficha("Matriz inicial", formula(etiquetaInicial + "=" + mat(etapa.inicial)), "") +
      pasos.join("") + ficha("Reducción final", formula(etiquetaFinal + "=" + mat(etapa.reducida)), ""), abierta);
  }

  function productosFila(fila, columna) {
    return fila.map((a, k) => a === "0" || columna[k] === "0" ? "" :
      `\\left(${formatFrac(a)}\\right)\\left(${formatFrac(columna[k])}\\right)`
    ).filter(Boolean).join("+") || "0";
  }

  function comprobarAx(r, vector) {
    if (!vector) return "";
    const formulas = r.comprobaciones.map((comp, i) => ficha("Ecuación " + (i + 1),
      formula(comprobacionLatex(comp, r, i)), ""));
    return ficha("Comprobación en el sistema original",
      formula(`Ax=${vectorLatex(vector)}=b`), "") + despliegue("Comprobar cada ecuación", formulas.join(""));
  }

  function procedimientoLU(r) {
    const d = r.detalleMetodo;
    const lado = d.usa_permutacion ? "PA" : "A";
    const derecha = d.usa_permutacion ? "Pb" : "b";
    const multiplicadores = (d.construccion_L ?? []).map(col => {
      const datos = col.cocientes.slice(1).map((m, i) =>
        formula(`m_{${col.columna_L+i+1},${col.columna_L}}=\\frac{${formatFrac(col.entradas[i+1])}}{${formatFrac(col.pivote)}}=${formatFrac(m)}`));
      return ficha("Pivote en la fila " + col.columna_L,
        formula(`u_{${col.columna_L},${col.columna_pivote_U}}=${formatFrac(col.pivote)}`) + datos.join(""), "");
    }).join("");
    const cambios = d.intercambios?.length ? ficha("Se requieren intercambios",
      d.intercambios.map(([i, j]) => formula(`F_{${i}}\\leftrightarrow F_{${j}}`)).join("") +
      "<p>El pivote disponible en la fila actual es cero. El intercambio también permuta las entradas ya calculadas de L en esas filas.</p>", "") : "";
    const factorizacion = (d.b
      ? fila(2, ficha("Matriz de coeficientes", formula("A=" + matrixLatex(r.A)), ""),
        ficha("Vector independiente", formula("b=" + vectorLatex(r.b)), ""))
      : ficha("Matriz de coeficientes", formula("A=" + matrixLatex(r.A)), "")) +
      fila(2, ficha("Factor L", formula("L=" + matrixLatex(d.L)), ""),
        ficha("Factor U", formula("U=" + matrixLatex(d.U)), "")) +
      cambios +
      (d.P ? ficha("Permutación", formula("P=" + matrixLatex(d.P)) +
        (d.usa_permutacion && d.b_permutado ? formula("Pb=" + vectorLatex(d.b_permutado)) : ""),
        "P recoge los intercambios de filas.") : "") +
      (multiplicadores ? despliegue("Pivotes y multiplicadores", multiplicadores) : "") +
      (d.pasos?.length ? etapaMatricial("Eliminación y permutaciones", {inicial: r.A, reducida: d.U, pasos: d.pasos},
        "A", "U") : "") +
      ficha("Identidad de la factorización", formula(`LU=${matrixLatex(d.producto_LU)}=${lado}`) +
        (d.usa_permutacion ? formula("PA=" + matrixLatex(d.PA)) : ""), "");
    const columnas = d.U[0].map((_, j) => d.U.map(f => f[j]));
    const porFila = d.producto_LU.map((filaLU, i) => ficha("Fila " + (i + 1),
      filaLU.map((valor, j) => formula(`(LU)_{${i+1},${j+1}}=${productosFila(d.L[i], columnas[j])}
        =${formatFrac(valor)}=(${lado})_{${i+1},${j+1}}`)).join(""), ""));
    const verificacion = despliegue("Comprobar LU entrada por entrada", porFila.join(""));
    if (r.solo_lu) return factorizacion + verificacion;
    const matrizFinal = r.tipo === "unica" && r.numero_ecuaciones === r.numero_variables
      ? "[I\\mid x]" : "\\operatorname{rref}([U\\mid y])";
    return factorizacion + verificacion +
      ficha("Sustituciones triangulares", formula("Ly=" + derecha + ",\\quad y=" + vectorLatex(d.y) + ",\\quad Ux=y") +
        (r.tipo === "unica" ? formula("x=" + vectorLatex(d.solucion)) : ""),
        "Resuelve primero con L y usa el vector obtenido para resolver con U.") +
      etapaMatricial("Reducción de la primera aumentada", d.etapa_Ly, "[L\\mid " + derecha + "]", "[I\\mid y]", d.L.length) +
      etapaMatricial("Reducción de la segunda aumentada", d.etapa_Ux, "[U\\mid y]", matrizFinal, r.numero_variables) +
      ficha("Conjunto solución", formula(conjuntoSistema(r)) + "<p>" + escapeHtml(r.clasificacion) + "</p>", "") + comprobarAx(r, d.comprobacion?.map(f => f[0]));
  }

  function procedimientoInversa(r) {
    const d = r.detalleMetodo;
    const reduccion = etapaMatricial("Operaciones de Gauss-Jordan", d.reduccion, "[A\\mid I]",
      d.inversa ? "[I\\mid A^{-1}]" : "\\text{Reducción en las columnas de A}", r.numero_variables, true);
    if (!d.inversa) return reduccion + ficha("Matriz singular",
      formula("\\det(A)=0") + "<p>Faltan pivotes en A y la parte izquierda no llega a I. El método requiere una inversa.</p>" +
      formula(`\\operatorname{rg}(A)=${r.rango_A},\\quad \\operatorname{rg}([A\\mid b])=${r.rango_aumentada}`) +
      "<p>" + escapeHtml(r.clasificacion) + "</p>", "");
    return reduccion + ficha("Producto por la inversa",
      formula("x=A^{-1}b=" + matrixLatex(d.inversa) + vectorLatex(r.b) + "=" + vectorLatex(d.solucion)), "") +
      despliegue("Productos fila por columna", d.inversa.map((f, i) =>
        ficha("Componente " + (i + 1),
          formula(`x_{${i+1}}=${productosFila(f, r.b)}=${formatFrac(d.solucion[i])}`), "")).join("")) +
      comprobarAx(r, d.comprobacion);
  }

  function desarrolloSarrus(s) {
    const producto = factores => factores.map(v => `\\left(${formatFrac(v)}\\right)`).join("\\cdot ");
    return ficha("Regla de Sarrus",
      s.diagonales.map((d, i) => formula(`p_{${i+1}}^{${d.sentido === "positiva" ? "+" : "-"}}=
        ${producto(d.factores)}=${formatFrac(d.producto)}`)).join("") +
      formula(`\\det=\\left(${formatFrac(s.suma_positivas)}\\right)-\\left(${formatFrac(s.suma_negativas)}\\right)
        =${formatFrac(s.determinante)}`), "");
  }

  function desarrolloCramer(r, A, desarrollo) {
    const n = A.length;
    if (n === 1) return ficha("Única entrada", formula("\\det=" + formatFrac(A[0][0])), "");
    if (n === 2) {
      const [[a, b], [c, d]] = A.map(f => f.map(formatFrac));
      return ficha("Producto cruzado", formula(`\\det=ad-bc=(${a})(${d})-(${b})(${c})=${formatFrac(desarrollo.valor)}`), "");
    }
    if (desarrollo?.sarrus) return desarrolloSarrus(desarrollo.sarrus);
    if (!desarrollo) {
      const indice = r.menoresPendientes.push(A) - 1;
      return `<div class="sis-cramer-pendiente"><button type="button" class="btn-secundario" data-icon="reduccion" data-cramer="${indice}">
        Desarrollar por cofactores</button><p role="status"></p></div>`;
    }
    const {eje, indice, terminos, valor} = desarrollo;
    const factores = terminos.map(t => `\\left(${formatFrac(t.elemento)}\\right)\\left((-1)^{${t.fila}+${t.columna}}
      \\left(${formatFrac(t.det_menor)}\\right)\\right)`);
    return ficha(`Expansión por ${eje} ${indice}`,
      formula(`\\det=${factores.join("+") || "0"}=${formatFrac(valor)}`) +
      "<p>Los coeficientes cero aportan un término nulo.</p>", "") +
      terminos.map(t => despliegue(`Menor (${t.fila}, ${t.columna})`,
        ficha("Matriz del menor",
          formula(`M_{${t.fila},${t.columna}}=${matrixLatex(t.menor)}\\quad\\det(M_{${t.fila},${t.columna}})=${formatFrac(t.det_menor)}`), "") +
        desarrolloCramer(r, t.menor, t.sarrus ? {sarrus: t.sarrus} : null))).join("");
  }

  function procedimientoCramer(r) {
    const d = r.detalleMetodo;
    r.menoresPendientes = [];
    const D = formatFrac(d.determinante);
    const inicial = ficha("Determinante de A", formula("A=" + matrixLatex(r.A)) + formula("D=\\det(A)=" + D), "") +
      despliegue("Calcular D", desarrolloCramer(r, r.A, d.desarrollos[0]), r.numero_variables <= 3);
    if (!d.solucion) return inicial + ficha("Sistema singular",
      formula(`D=0,\\quad\\operatorname{rg}(A)=${r.rango_A},\\quad\\operatorname{rg}([A\\mid b])=${r.rango_aumentada}`) +
      "<p>" + escapeHtml(r.clasificacion) + "</p>", "El cociente de Cramer requiere un denominador distinto de cero.");
    return inicial + d.matrices_cramer.map((A, i) => {
      const j = i + 1;
      const Di = formatFrac(d.determinantes_cramer[i]);
      const nueva = matrixLatex(A, false, (v, _, k) => k === i ? resaltarEntrada(v, "fila") : formatFrac(v));
      return ficha("Sustituir la columna " + j + " por b",
        formula(`A_{${j}}=${nueva}`) +
        formula(`x_{${j}}=\\frac{D_{${j}}}{D}=\\frac{${Di}}{${D}}=${formatFrac(d.solucion[i])}`), "") +
        despliegue("Calcular D" + j, desarrolloCramer(r, A, d.desarrollos[j]), r.numero_variables <= 3);
    }).join("") + comprobarAx(r, d.comprobacion.map(f => f[0]));
  }

  function contenidoMetodo(r) {
    if (r.metodoSeleccionado === "lu") return procedimientoLU(r);
    if (r.metodoSeleccionado === "inversa") return procedimientoInversa(r);
    if (r.metodoSeleccionado === "cramer") return procedimientoCramer(r);
    return r.detalleMetodo.pasos.map(p => ficha(escapeHtml(p.titulo),
      p.formulas.map(formula).join("") + (p.nota ? "<p>" + escapeHtml(p.nota) + "</p>" : ""), "")).join("");
  }

  async function cargarMenorCramer(evento, r) {
    const boton = evento.target.closest("[data-cramer]");
    if (!boton) return;
    const contenedor = boton.parentElement;
    const mensaje = $("p", contenedor);
    const A = r.menoresPendientes[Number(boton.dataset.cramer)];
    boton.disabled = true;
    mensaje.textContent = "Calculando los menores…";
    try {
      const desarrollo = await ejecutarTema({accion: "desarrollo_cramer", textos_A: A});
      const bloque = document.createElement("div");
      bloque.className = "sis-metodo-bloques";
      bloque.innerHTML = desarrolloCramer(r, A, desarrollo);
      contenedor.replaceWith(bloque);
      renderMath(bloque);
      $("section", bloque)?.focus();
    } catch (error) {
      mensaje.textContent = error.message;
      boton.disabled = false;
    }
  }

  function renderResultadoSistema(r) {
    const tabsDisponibles = r.solo_lu ? [] : pestanas.filter(([id]) => {
      if (r.metodoSeleccionado === "gauss-jordan") return true;
      if (id === "gauss") return r.metodoSeleccionado === "gauss";
      return id !== "gauss-jordan";
    });
    if (r.detalleMetodo) tabsDisponibles.splice(2, 0, ["metodo", r.metodoEtiqueta, "reduccion", contenidoMetodo]);
    salida.innerHTML = `<article class="system-result-shell sis-card">
      <header class="sis-result-toolbar">
        <nav class="system-result-tabs scroll-thin" role="tablist" aria-label="Resultados del sistema">
          ${tabsDisponibles.map(([id, titulo, icono]) => `<button type="button" class="system-result-tab"
            data-system-result-tab="${id}" data-icon="${icono}" role="tab" id="sis-tab-${id}" aria-controls="sis-panel-${id}">${titulo}</button>`).join("")}
        </nav>
        <div class="sis-result-actions">
          ${r.metodoSeleccionado === "lu" && !r.solo_lu ? '<button id="sistema-cambiar-b" type="button" class="btn-secundario" data-icon="editar">Cambiar vector b</button>' : ""}
          <button id="sistema-exportar" type="button" class="btn-secundario" data-icon="pdf-sistema">Exportar a PDF</button>
          <button id="btn-otro-sistema" type="button" class="btn-primario" data-icon="otro-sistema">Resolver otro ejercicio</button>
        </div>
      </header>

      ${tabsDisponibles.map(([id, , , contenido]) => `<section class="sis-result-panel" id="sis-panel-${id}"
        data-system-result-panel="${id}" role="tabpanel" aria-labelledby="sis-tab-${id}" hidden>${contenido(r)}</section>`).join("")}
    </article>`;
    $("#sistema-cambiar-b")?.addEventListener("click", () => {
      limpiarGrafica?.();
      limpiarGrafica = null;
      salida.classList.add("hidden");
      salida.replaceChildren();
      formulario.hidden = false;
      const campo = usaEcuaciones() ? editor : $(".matrix-b", rejilla);
      campo.focus();
      campo.select();
    });
    $("#btn-otro-sistema").addEventListener("click", async () => {
      const confirmacion = await SwalNexo.fire({
        title: "¿Resolver otro ejercicio?",
        text: "Se limpiará el sistema actual.",
        showCancelButton: true,
        focusCancel: true,
        confirmButtonText: "Resolver otro",
        cancelButtonText: "Cancelar",
        reverseButtons: true,
      });
      if (confirmacion.isConfirmed) reiniciarSistema();
    });
    $("#sistema-exportar").addEventListener("click", () => exportarSistema(r));
    if (r.metodoSeleccionado === "cramer") {
      $("#sis-panel-metodo", salida).addEventListener("click", evento => cargarMenorCramer(evento, r));
    }
    const tabs = $$('[role="tab"]', salida);
    tabs.forEach((tab, i) => {
      tab.addEventListener("click", () => activarTabResultado(tab.dataset.systemResultTab));
      tab.addEventListener("keydown", evento => {
        const posiciones = {ArrowLeft: (i + tabs.length - 1) % tabs.length, ArrowRight: (i + 1) % tabs.length,
          Home: 0, End: tabs.length - 1};
        if (!(evento.key in posiciones)) return;
        evento.preventDefault();
        activarTabResultado(tabs[posiciones[evento.key]].dataset.systemResultTab, true);
      });
    });
    const contenedor = $("#sistema-grafica");
    const ecuaciones = $("#sistema-ver-ecuaciones", salida);
    let grafica;
    ecuaciones?.addEventListener("change", () => grafica?.mostrarEcuaciones(contenedor, ecuaciones.checked));
    const dibujar = async () => {
      try {
        if (!grafica) grafica = await cargarModulo("sistemas-grafica.js");
        if (!contenedor.isConnected) return;
        await grafica.dibujarGrafica(contenedor, r);
        if (ecuaciones) grafica.mostrarEcuaciones(contenedor, ecuaciones.checked);
      } catch (error) {
        contenedor.textContent = error.message;
      }
    };
    const redibujar = () => { if (contenedor?.offsetWidth) void dibujar(); };
    if (contenedor) {
      salida.addEventListener("graficar-sistema", dibujar);
      document.addEventListener("nexo:tema", redibujar);
    }
    limpiarGrafica = () => {
      salida.removeEventListener("graficar-sistema", dibujar);
      document.removeEventListener("nexo:tema", redibujar);
      grafica?.retirarGrafica(contenedor);
    };
    renderMath(salida);
    instalarAyudasResultado(salida);
  }

  const cargarModulo = archivo => import(`./${archivo}`);

  async function exportarSistema(r) {
    const boton = $("#sistema-exportar");
    boton.disabled = true;
    const informar = abrirProgreso("Exportando a PDF", "Preparando el documento");
    try {
      await pintar();
      const modulo = await cargarModulo("sistemas-pdf.js");
      await modulo.exportarResultado(salida, r, informar);
      await pintar();
      Swal.close();
    } catch (error) {
      mostrarError(error, "No se pudo generar el PDF");
    } finally {
      boton.disabled = false;
    }
  }
  })();
