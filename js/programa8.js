// Sistemas iterativos: entrada, alertas y presentación de los resultados Python.
const programa8Sistemas = (() => {
  const buscar = id => document.getElementById(id);
  const formulario = buscar("sistema-configuracion");
  const salida = buscar("iter-resultados");
  const orden = buscar("sel-orden");
  const criterio = buscar("iter-criterio");
  const ordenar = buscar("iter-reordenar");
  const campos = buscar("sistema-campos");
  let ordenDibujado = 3;
  let borrador = {A: [], b: [], x0: []};
  let entradaCalculada = null;
  let version = 0;
  const metodos = ["Gauss-Seidel", "Jacobi"];
  const nombresMetodo = {sor: "SOR","gauss-seidel": "Gauss-Seidel", jacobi: "Jacobi", iterativos: "Gauss-Seidel y Jacobi"};
  const estados = {
    convergencia: "Tolerancia alcanzada",
    estancamiento: "Estancamiento numérico",
    maximo: "Máximo de iteraciones alcanzado",
    no_finito: "Cálculo detenido por un valor no finito",
  };

  function matematicas(latex, bloque = true) {
    const delimitador = bloque ? "$$" : "$";
    return `<div class="iter-formula">${delimitador}${escapeHtml(latex)}${delimitador}</div>`;
  }

  function numero(x) {
    if (x === null || x === undefined) return "—";
    return Number(x).toLocaleString("es-NI", {maximumSignificantDigits: 10});
  }

  function valorLatex(x) {
    if (x === null || x === undefined) return "\\mathrm{no\\ definido}";
    const texto = typeof x === "number" ? Number(x.toPrecision(10)).toString() : String(x);
    if (texto.includes("/")) return formatFrac(texto);
    const partes = texto.toLowerCase().split("e");
    return partes.length > 1 ? `${partes[0]}\\times 10^{${Number(partes[1])}}` : texto;
  }

  function vectorLatexIterativo(x) {
    return "\\left(" + x.map(valorLatex).join(",\\;") + "\\right)";
  }

  function limpiarResultado(reiniciarOrden = false) {
    version++;
    salida.hidden = true;
    salida.replaceChildren();
    entradaCalculada = null;
    if (reiniciarOrden) {
      ordenar.checked = false;
    }
  }

  function dibujarEntrada(n, datos = {}) {
    const celda = (etiqueta, valor, campo) =>
      `<input class="matrix-grid-input" aria-label="${etiqueta}" data-iter-campo="${campo}"
        value="${escapeHtml(String(valor))}" inputmode="decimal" maxlength="40" autocomplete="off" required>`;
    ordenDibujado = n;

    const encabezado = Array.from({length: n}, (_, j) =>
      `<th scope="col">x<sub>${j+1}</sub></th>`).join("");
    const filas = Array.from({length: n}, (_, i) => `<tr>
      <th scope="row">F<sub>${i+1}</sub></th>
      ${Array.from({length: n}, (_, j) => `<td>${celda(`Fila ${i+1}, columna ${j+1}`, datos.A?.[i]?.[j] ?? "0", "A")}</td>`).join("")}
      <td class="iter-b">${celda(`b, fila ${i+1}`, datos.b?.[i] ?? "0", "b")}</td>
      </tr>`).join("");
    buscar("iter-matriz").innerHTML = `<div class="iter-corchetes"><table class="iter-entrada">
      <thead><tr><th scope="col" aria-label="Fila"></th>${encabezado}<th scope="col" class="iter-b">b</th></tr></thead>
      <tbody>${filas}</tbody></table></div>`;
    buscar("iter-inicial").innerHTML = Array.from({length: n}, (_, i) =>
      `<label><span>x<sub>${i+1}</sub></span>${celda(`x inicial, componente ${i+1}`, datos.x0?.[i] ?? "0", "x0")}</label>`
    ).join("");
    limpiarResultado(true);
  }

  function leerEntrada() {
    const n = ordenDibujado;
    const valores = campo => [...formulario.querySelectorAll(`[data-iter-campo="${campo}"]`)].map(e => e.value);
    const celdas = valores("A");
    return {
      accion: "iterativos",
      A: Array.from({length: n}, (_, i) => celdas.slice(i*n, (i+1)*n)),
      b: valores("b"), x0: valores("x0"),
      tolerancia_residuo: buscar("iter-residuo").value,
      criterio: criterio.value,
      tolerancia: buscar("iter-tolerancia").value,
      maximo: buscar("iter-maximo").value,
      reordenar: ordenar.checked,
    };
  }

  function actualizarProgreso(porcentaje, mensaje) {
    const barra = document.getElementById("iter-progreso");
    if (!barra) return;
    barra.value = porcentaje;
    buscar("iter-progreso-valor").textContent = porcentaje + "%";
    buscar("iter-progreso-texto").textContent = mensaje;
  }

  function abrirProgreso(titulo) {
    SwalNexo.fire({
      title: titulo,
      html: '<div class="iter-progreso-caja"><progress id="iter-progreso" max="100" value="0" aria-label="Progreso"></progress><strong id="iter-progreso-valor">0%</strong></div><p id="iter-progreso-texto" role="status">Preparando los datos</p>',
      showConfirmButton: false, allowOutsideClick: false, allowEscapeKey: false,
    });
  }

  async function mostrarError(error) {
    Swal.close();
    if (error.codigo === "diagonal_cero" || /Hay ceros en la diagonal/.test(error.message)) {
      await SwalNexo.fire({
        icon: "warning", title: "División entre cero",
        html: "Al despejar cada incógnita se divide por su coeficiente diagonal. <strong>La división entre cero no está definida.</strong><br><br>Activa <strong>Reordenar ecuaciones si hace falta</strong> para buscar un intercambio de ecuaciones que permita continuar y luego presioná <strong>Resolver sistema</strong>.",
        confirmButtonText: "Entendido",
      });
      ordenar.focus();
      return;
    }
    await SwalNexo.fire({icon: "error", title: "Revisá los datos",
      text: error.message, confirmButtonText: "Entendido"});
  }

  function matrizResumen(r) {
    const p = r.presentacion;
    const matrices = `<div class="iter-matrices ${r.reordenado ? "iter-dos" : ""}">
      <section class="iter-superficie"><h3>Matriz aumentada original</h3>${matematicas(p.matriz_original)}</section>
      ${r.reordenado ? `<section class="iter-superficie"><h3>Matriz aumentada ordenada</h3>${matematicas(p.matriz_ordenada)}</section>` : ""}</div>`;
    const pasos = p.pasos_orden.map((paso, i) => `<section class="iter-paso-orden">
      <h4>Intercambio ${i+1}</h4>${matematicas(paso.operacion)}${matematicas(paso.matriz)}</section>`).join("");
    const componentes = `<div class="iter-matrices iter-dos">
      <section class="iter-superficie"><h3>Sistema de ecuaciones</h3>${matematicas(p.ecuaciones)}</section>
      <section class="iter-superficie"><h3>Coeficientes y vector independiente</h3>
        ${matematicas("A=" + p.coeficientes + "\\qquad b=" + p.vector_b)}</section>
    </div>`;
    return matrices + componentes + (r.reordenado ? `<p>Orden efectivo de las ecuaciones: ${r.orden.join(", ")}.</p>
      <details class="iter-desplegable"><summary>Procedimiento de ordenamiento por filas</summary>
        <div class="iter-paso-contenido">${pasos}</div></details>` : "");
  }

  function resumen(r, seleccionado) {
    const p = r.presentacion;
    const combinado = seleccionado === "iterativos";
    const nombre = nombresMetodo[seleccionado];
    const conclusion = r.diagonal.dominante
      ? '<p class="iter-conclusion iter-cumple">La matriz es estrictamente diagonal dominante. ' +
        (combinado ? "Ambos métodos convergen." : nombre + " converge.") + "</p>"
      : '<p class="iter-conclusion iter-atencion">La matriz no es estrictamente diagonal dominante. Se puede aplicar el procedimiento y observar si alcanza la tolerancia.</p>';
    return `<article class="iter-panel">
      ${matrizResumen(r)}
      <h2 class="iter-seccion-titulo">Prueba de convergencia</h2>
      <div class="iter-tres">${p.pruebas.map((prueba, i) => `<section class="iter-superficie"><h3>Coeficiente diagonal ${i+1}</h3>${matematicas(prueba)}</section>`).join("")}</div>
      ${seleccionado === "sor" ? "Relajación sucesiva con ω = " + numero(r.omega) : conclusion}
      ${r.porcentual ? `<p>Se detiene en la primera fila en que todos los errores porcentuales son menores que ${numero(r.tolerancia)} %.</p>
        ${matematicas("\\varepsilon_{a,i}=100\\left|\\frac{x_i^{(k)}-x_i^{(k-1)}}{x_i^{(k)}}\\right|\\%")}
        <p>Una componente con valor actual cero tiene error porcentual indefinido. Esa fila queda fuera del criterio. El residuo se mide aparte.</p>`
        : `<p>Se requieren cambio absoluto ≤ ${numero(r.tolerancia)} y residuo dividido por máx(1, ‖b‖∞) ≤ ${numero(r.tolerancia_residuo)}.</p>`}
      <h2 class="iter-seccion-titulo">Despeje de las ecuaciones</h2>
      <div class="iter-tres">${p.despejes.map(despeje => `<section class="iter-superficie" data-sis-help="Deja el término de la incógnita diagonal en un miembro, pasa los demás términos al otro y divide entre su coeficiente diagonal, que debe ser distinto de cero.">${matematicas(despeje)}</section>`).join("")}</div>
      <h2 class="iter-seccion-titulo">Forma matricial</h2>
      <div class="iter-matrices iter-dos">${p.formas.filter(f => combinado || f.metodo === nombre).map(f => `<section class="iter-superficie"><h3>${f.metodo}</h3>${matematicas(f.latex)}</section>`).join("")}</div>
      <h2 class="iter-seccion-titulo">Fórmulas de los procedimientos</h2>
      <div class="iter-formulas">${p.formulas.filter(f => combinado || f.titulo !== metodos.find(m => m !== nombre)).map(f => `<section class="iter-superficie"><h3>${f.titulo}</h3>${matematicas(f.latex)}</section>`).join("")}</div>
    </article>`;
  }

  function tabla(metodo, r) {
    const valorDeTabla = v => r.porcentual && typeof v === "number" && Math.abs(v) < 1e21
      ? v.toFixed(6) : valorLatex(v);
    const columnas = r.x.map((_, i) => `<th scope="col">x<sub>${i+1}</sub></th>`).join("");
    const porcentajes = r.porcentual ? r.x.map((_, i) => `<th scope="col">${
      matematicas("\\varepsilon_{a," + (i+1) + "}\\,(\\%)", false)}</th>`).join("") : "";
    const filas = r.tabla.map(f => `<tr${f.cumple_porcentaje ? ' class="iter-fila-cumple"' : ""}>
      <th scope="row">${f.k}${f.cumple_porcentaje ? "<small>Cumple</small>" : ""}</th>
      ${f.x.map(v => `<td>${matematicas(valorDeTabla(v), false)}</td>`).join("")}
      ${r.porcentual ? f.porcentajes.map((v, i) => `<td>${f.k === 0 ? "—" :
        v !== null ? matematicas(valorDeTabla(v), false) : f.x[i] === 0 ? "Indefinido" : "Fuera de rango"}</td>`).join("") : ""}
      <td>${f.error === null ? "—" : matematicas(valorLatex(f.error), false)}</td>
      <td>${f.error2 === null ? "—" : matematicas(valorLatex(f.error2), false)}</td>
      <td>${f.residuo === null ? "No finito" : matematicas(valorLatex(f.residuo), false)}</td></tr>`).join("");
    return `<div class="iter-tabla-scroll" tabindex="0" aria-label="Tabla de ${metodo}">
      <table class="iter-tabla"><thead><tr><th scope="col">k</th>${columnas}${porcentajes}
      <th scope="col">${matematicas("\\|\\Delta\\mathbf{x}\\|_\\infty", false)}</th>
      <th scope="col">${matematicas("\\|\\Delta\\mathbf{x}\\|_2", false)}</th>
      <th scope="col">Residuo ${matematicas("\\|A\\mathbf{x}-\\mathbf{b}\\|_\\infty", false)}</th>
      </tr></thead><tbody>${filas}</tbody></table></div>`;
  }

  function metodoHTML(metodo, r, pagina = 0) {
    const porPagina = Math.min(30, Math.max(8, Math.floor(480 / (r.x.length * (r.porcentual ? 2 : 1) + 4))));
    const inicio = pagina * porPagina;
    const filas = r.tabla.slice(inicio, inicio + porPagina);
    const paginas = Math.ceil(r.tabla.length / porPagina);
    const navegacion = paginas > 1 ? `<nav class="iter-paginacion" aria-label="Páginas de iteraciones">
      <button type="button" class="btn-secundario" data-icon="anterior" data-iter-pagina="${pagina - 1}" ${pagina === 0 ? "disabled" : ""}>Anterior</button>
      <span>Iteraciones ${filas[0].k}–${filas[filas.length - 1].k}</span>
      <button type="button" class="btn-secundario" data-icon="siguiente" data-iter-pagina="${pagina + 1}" ${pagina === paginas - 1 ? "disabled" : ""}>Siguiente</button>
    </nav>` : "";
    const avisos = r.avisos.length ? `<ul class="iter-aviso">${r.avisos.map(a => `<li>${escapeHtml(a)}</li>`).join("")}</ul>` : "";
    return `<article class="iter-panel">
      <p class="iter-estado" data-estado="${r.estado}">${estados[r.estado]} · ${r.iteraciones} iteraciones</p>
      <div class="iter-aproximacion"><strong>Aproximación</strong>${matematicas("\\mathbf{x}\\simeq" + vectorLatexIterativo(r.x))}</div>
      ${avisos}${tabla(metodo, {...r, tabla: filas})}${navegacion}
      ${r.porcentual ? '<p class="iter-nota">Las aproximaciones y los porcentajes de la tabla se muestran con seis decimales. La parada se comprueba con la precisión completa.</p>' : ""}
      <h2 class="iter-seccion-titulo">Procedimiento por iteración</h2>
      <p class="iter-nota">Las sustituciones se muestran con diez cifras significativas. El cálculo conserva la precisión completa.</p>
      ${filas.map(f => `<details class="iter-desplegable" data-metodo="${metodo}" data-iter-k="${f.k}">
        <summary>${f.k === 0 ? "Vector inicial" : "Iteración " + f.k}</summary>
        <div class="iter-paso-contenido"></div></details>`).join("")}
      </article>`;
  }

  async function cargarPaso(evento) {
    const detalle = evento.target;
    if (!detalle.matches("details[data-iter-k]") || !detalle.open || detalle.dataset.cargado) return;
    const contenido = detalle.querySelector(".iter-paso-contenido");
    const actual = version;
    detalle.dataset.cargado = "cargando";
    contenido.textContent = "Cargando procedimiento…";
    try {
      const paso = await ejecutarTema({
        accion: "detalle_iterativo", entrada: entradaCalculada,
        metodo: detalle.dataset.metodo, k: Number(detalle.dataset.iterK),
      });
      if (actual !== version) return;
      const grupo = (nombre, formulas) => formulas.length ? `<h3>${nombre}</h3>${formulas.map(f => matematicas(f)).join("")}` : "";
      contenido.innerHTML = (paso.k === 0 ? `<p>Vector inicial</p>${matematicas("\\mathbf{x}^{(0)}=" + vectorLatexIterativo(resultado.x0))}<p>Todavía no existe un cambio entre iteraciones.</p>` : "")
        + grupo("Sustitución por incógnita", paso.variables)
        + grupo("Normas del cambio entre iteraciones", paso.normas)
        + grupo("Residuo en el sistema original", paso.residuos);
      renderMath(contenido);
      instalarAyudasResultado(contenido);
      detalle.dataset.cargado = "listo";
    } catch (error) {
      delete detalle.dataset.cargado;
      contenido.textContent = "No se pudo cargar el procedimiento. Cerrá y volvé a abrir esta iteración.";
      await mostrarError(error);
    }
  }

  function comparacion(r) {
    const columna = valores => "\\begin{pmatrix}" + valores.map(valorLatex).join("\\\\") + "\\end{pmatrix}";
    const conjuntos = metodos.map(nombre => {
      const m = r.resultados[nombre];
      const conjunto = m.estado === "convergencia"
        ? "S_{" + (nombre === "Jacobi" ? "J" : "GS") + "}\\simeq\\left\\{" + columna(m.x) + "\\right\\}"
        : "\\mathbf{x}^{(" + m.iteraciones + ")}=" + columna(m.x);
      return `<section class="iter-superficie"><h3>${nombre}</h3>
        ${matematicas(conjunto)}
        <p class="iter-nota">${estados[m.estado]}</p></section>`;
    }).join("");
    const gauss = `<section class="iter-superficie"><h3>Gauss-Jordan</h3>
      ${r.referencia ? matematicas("S=\\left\\{" + columna(r.referencia) + "\\right\\}") : "<p>El sistema no tiene una solución única.</p>"}</section>`;
    const restas = metodos.map(nombre => {
      const m = r.resultados[nombre];
      const sigla = nombre === "Jacobi" ? "J" : "GS";
      return `<section class="iter-superficie"><h3>${nombre}</h3>
        ${m.resta_referencia ? matematicas("\\mathbf{x}_{" + sigla + "}-\\mathbf{x}_{GJ}=" + columna(m.x) + "-" + columna(r.referencia)
          + "\\simeq " + columna(m.resta_referencia)) : "<p>No hay una referencia numérica única para realizar la resta.</p>"}</section>`;
    }).join("");
    const porcentajes = metodos.map(nombre => {
      const m = r.resultados[nombre];
      const tex = m.porcentaje_referencia === null ? "\\mathrm{Indefinido}" : valorLatex(m.porcentaje_referencia) + "\\%";
      return `<section class="iter-superficie"><h3>${nombre}</h3>${matematicas(tex)}
        ${m.porcentaje_referencia === null ? "<p class='iter-nota'>Se necesita una referencia numérica única con norma distinta de cero.</p>" : ""}</section>`;
    }).join("");
    return `<article class="iter-panel">
      <div class="iter-tres">${conjuntos}${gauss}</div>
      <h2 class="iter-seccion-titulo">Diferencia con la solución de Gauss-Jordan</h2>
      <div class="iter-dos iter-matrices">${restas}</div>
      <h2 class="iter-seccion-titulo">Diferencia relativa en porcentaje</h2>
      ${matematicas("\\frac{\\|\\mathbf{x}_{\\mathrm{método}}-\\mathbf{x}_{GJ}\\|_\\infty}{\\|\\mathbf{x}_{GJ}\\|_\\infty}\\times 100\\%")}
      <div class="iter-dos iter-matrices">${porcentajes}</div>
      <h2 class="iter-seccion-titulo">Gráfica comparativa del error</h2>
      ${grafica(r)}
    </article>`;
  }

  function cambiarPestana(id, enfocar = false) {
    salida.querySelectorAll('[role="tab"]').forEach(boton => {
      const activo = boton.dataset.iterTab === id;
      boton.setAttribute("aria-selected", String(activo));
      boton.tabIndex = activo ? 0 : -1;
      if (activo && enfocar) boton.focus();
    });
    salida.querySelectorAll('[role="tabpanel"]').forEach(p => { p.hidden = p.id !== "iter-tabpanel-" + id; });
    renderMath(buscar("iter-tabpanel-" + id));
  }

  function renderizar(r, seleccionado) {
    const resultadoMetodo = nombre => ({...r.resultados[nombre], porcentual: r.porcentual});
    const pestanas = [["resumen", "Resumen"]];
    if (seleccionado === "sor") pestanas.push(["sor","SOR"]);
    if (["iterativos","gauss-seidel"].includes(seleccionado)) pestanas.push(["seidel", "Gauss-Seidel"]);
    if (["iterativos","jacobi"].includes(seleccionado)) pestanas.push(["jacobi", "Jacobi"]);
    if (seleccionado === "iterativos") pestanas.push(["comparacion", "Comparación"]);
    const iconos = {resumen: "analizar", comparacion: "comparar", seidel: "iterar", jacobi: "iterar", sor: "iterar"};
    salida.innerHTML = `<header class="sis-result-toolbar iter-toolbar"><div class="iter-pestanas" role="tablist" aria-label="Resultados del sistema">
      ${pestanas.map(([id, texto], i) => `<button type="button" role="tab" id="iter-tab-${id}" data-icon="${iconos[id]}" data-iter-tab="${id}"
      aria-controls="iter-tabpanel-${id}" aria-selected="${i === 0}" tabindex="${i === 0 ? 0 : -1}">${texto}</button>`).join("")}</div>
      <div class="sis-result-actions">
        <button id="iter-pdf" type="button" class="btn-secundario" data-icon="pdf-sistema">Exportar a PDF</button>
        <button id="iter-otro" type="button" class="btn-primario" data-icon="otro-sistema">Resolver otro ejercicio</button>
      </div></header>
      ${pestanas.map(([id], i) => `<section role="tabpanel" id="iter-tabpanel-${id}" aria-labelledby="iter-tab-${id}" ${i ? "hidden" : ""}>
        ${id === "resumen" ? resumen(r, seleccionado) : id === "comparacion" ? comparacion(r) : metodoHTML(id === "sor" ? "SOR" : id === "seidel" ? "Gauss-Seidel" : "Jacobi", resultadoMetodo(id === "sor" ? "SOR" : id === "seidel" ? "Gauss-Seidel" : "Jacobi"))}
      </section>`).join("")}`;
    formulario.hidden = true;
    salida.hidden = false;
    salida.querySelectorAll('[role="tab"]').forEach(boton => {
      boton.addEventListener("click", () => cambiarPestana(boton.dataset.iterTab));
      boton.addEventListener("keydown", e => {
        const direcciones = {ArrowRight: 1, ArrowLeft: -1};
        const actual = pestanas.findIndex(([id]) => id === boton.dataset.iterTab);
        let indice = actual;
        if (e.key in direcciones) indice = (actual + direcciones[e.key] + pestanas.length) % pestanas.length;
        else if (e.key === "Home") indice = 0;
        else if (e.key === "End") indice = pestanas.length-1;
        else return;
        e.preventDefault();
        cambiarPestana(pestanas[indice][0], true);
      });
    });
    for (const [id, metodo] of [["sor","SOR"], ["seidel", "Gauss-Seidel"], ["jacobi", "Jacobi"]]) {
      const panel = buscar("iter-tabpanel-" + id);
      if (!panel) continue;
      panel.addEventListener("toggle", cargarPaso, true);
      panel.addEventListener("click", e => {
        const boton = e.target.closest("[data-iter-pagina]");
        if (!boton) return;
        panel.innerHTML = metodoHTML(metodo, resultadoMetodo(metodo), Number(boton.dataset.iterPagina));
        renderMath(panel);
        instalarAyudasResultado(panel);
        const botones = panel.querySelectorAll("[data-iter-pagina]:enabled");
        const equivalente = [...botones].find(b => b.textContent === boton.textContent);
        (equivalente ?? botones[0])?.focus({preventScroll: true});
      });
    }
    buscar("iter-pdf").addEventListener("click", exportarPDF);
    buscar("iter-otro").addEventListener("click", async () => {
      const confirmacion = await SwalNexo.fire({
        title: "¿Resolver otro ejercicio?",
        text: "Se limpiarán los datos del sistema actual.",
        showCancelButton: true,
        focusCancel: true,
        confirmButtonText: "Resolver otro",
        cancelButtonText: "Cancelar",
      });
      if (!confirmacion.isConfirmed) return;
      borrador = {A: [], b: [], x0: []};
      dibujarEntrada(3);
      orden.value = "3";
      const ecuaciones = buscar("sistema-texto");
      ecuaciones.value = "";
      ecuaciones.dispatchEvent(new Event("input"));
      formulario.hidden = false;
      const campo = buscar("sistema-ecuaciones").hidden ? buscar("iter-matriz").querySelector("input") : ecuaciones;
      campo.focus();
    });
    renderMath(buscar("iter-tabpanel-resumen"));
    instalarAyudasResultado(salida);
  }

  async function exportarPDF() {
    const boton = buscar("iter-pdf");
    boton.disabled = true;
    abrirProgreso("Preparando el PDF");
    actualizarProgreso(10, "Exportando las tablas y cada procedimiento");
    try {
      const blob = await obtenerPDFIterativos(entradaCalculada, actualizarProgreso);
      actualizarProgreso(100, "PDF preparado");
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      await guardarArchivoNexo(blob, nombresMetodo[entradaCalculada.metodo_salida].replaceAll(" ", "_") + ".pdf");
      Swal.close();
    } catch (error) {
      await mostrarError(error);
    } finally {
      boton.disabled = false;
    }
  }

  function grafica(r) {
    const series = Object.entries(r.resultados).map(([nombre, datos]) => ({
      nombre, puntos: datos.tabla.flatMap(f => {
        const error = r.porcentual
          ? (f.porcentajes.every(p => p !== null) ? Math.max(...f.porcentajes) : null)
          : f.error;
        return error === null ? [] : [{k: f.k, error}];
      }),
    }));
    if (series.some(s => !s.puntos.length)) {
      return "<p>La gráfica requiere al menos una iteración válida de cada método.</p>";
    }
    const positivos = series.flatMap(s => s.puntos.map(f => f.error).filter(e => e > 0));
    positivos.push(r.tolerancia);
    const minExp = Math.floor(Math.log10(Math.min(...positivos)));
    const maxExp = Math.max(minExp + 1, Math.ceil(Math.log10(Math.max(...positivos))));
    const maxK = Math.max(1, ...series.map(s => s.puntos.at(-1).k));
    const x = k => 92 + 642 * k / maxK;
    const y = e => e === 0 ? 238 : 216 - 182 * (Math.log10(e) - minExp) / (maxExp - minExp);
    const toleranciaY = y(r.tolerancia);
    const marcas = [...new Set(Array.from({length: 5}, (_, i) => Math.round(minExp + (maxExp - minExp) * i / 4)))];
    const ejeY = marcas.map(e => {
      const altura = 216 - 182 * (e - minExp) / (maxExp - minExp);
      return `<line x1="92" y1="${altura}" x2="734" y2="${altura}" class="iter-guia"/><text x="82" y="${altura + 4}" text-anchor="end">10^${e}</text>`;
    }).join("");
    const ejeX = [...new Set(Array.from({length: 6}, (_, i) => Math.round(maxK * i / 5)))].map(k =>
      `<text x="${x(k)}" y="257" text-anchor="middle">${k}</text>`
    ).join("");
    const caminos = series.map((s, i) => {
      const puntos = s.puntos.map(f => `${x(f.k)},${y(f.error)}`).join(" ");
      const ultimo = s.puntos.at(-1);
      return `<polyline class="iter-serie iter-serie-${i}" points="${puntos}" fill="none"/>
        <circle class="iter-punto-${i}" cx="${x(ultimo.k)}" cy="${y(ultimo.error)}" r="4">
        <title>${s.nombre}: iteración ${ultimo.k}, error ${numero(ultimo.error)}</title></circle>`;
    }).join("");
    return `<div class="iter-leyenda"><span class="iter-jacobi">● Jacobi</span><span class="iter-seidel">◆ Gauss-Seidel</span>
      <span>┄ Tolerancia: ${numero(r.tolerancia)}${r.porcentual ? " %" : ""}</span></div>
      <svg class="iter-grafica" viewBox="0 0 770 284" role="img" aria-label="Error por iteración de Jacobi y Gauss-Seidel en escala logarítmica">
        <text x="92" y="19">${r.porcentual ? "Mayor error porcentual (%)" : "Error ‖Δx‖∞"}</text>${ejeY}
        <line x1="92" y1="238" x2="734" y2="238" class="iter-guia"/>
        <line x1="92" y1="34" x2="92" y2="238" class="iter-guia"/>
        <text x="82" y="242" text-anchor="end">0</text>${ejeX}
        <text x="408" y="278" text-anchor="middle">Iteración k</text>
        <line x1="92" y1="${toleranciaY}" x2="734" y2="${toleranciaY}" class="iter-meta"/>${caminos}
      </svg>`;
  }

  function ordenValido(n) {
    return Number.isInteger(n) && n >= Number(orden.min) && n <= Number(orden.max);
  }

  dibujarEntrada(ordenDibujado);
  criterio.addEventListener("change", () => {
    buscar("iter-residuo-campo").hidden = criterio.value === "porcentual";
    buscar("iter-tolerancia").value = criterio.value === "porcentual" ? "0.01" : "0.0001";
    limpiarResultado();
  });
  formulario.addEventListener("input", evento => {
    if (evento.target.closest("#iter-matriz, #iter-campos, #iter-vector-entrada, #iter-opciones")) {
      limpiarResultado();
    }
  });

  async function ejemplo(enEcuaciones) {
    try {
      const ejemplos = await ejecutarTema({accion: "ejemplos_iterativos"});
      const {A, b, tolerancia, maximo} = ejemplos.clase;
      buscar("iter-tolerancia").value = criterio.value === "porcentual" ? "0.01" : tolerancia;
      buscar("iter-maximo").value = maximo;
      borrador = {A: [], b: [], x0: []};
      dibujarEntrada(A.length, ejemplos.clase);
      orden.value = A.length;
      return enEcuaciones ? {A, b} : null;
    } catch (error) {
      await mostrarError(error);
      return null;
    }
  }

  async function resolver(ecuaciones, metodo, omega, metodoInicial = metodo) {
    if (ecuaciones === null && !ordenValido(orden.valueAsNumber)) {
      await mostrarError(new Error(`Ingresá un orden entre ${orden.min} y ${orden.max}.`));
      orden.focus();
      return;
    }
    limpiarResultado();
    const actual = version;
    campos.disabled = true;
    abrirProgreso("Resolviendo el sistema");
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    try {
      const entrada = leerEntrada();
      if (metodo === "sor") entrada.omega = omega ?? 1;
      if (ecuaciones !== null) {
        const {A, b} = await ejecutarTema({accion: "leer_ecuaciones", ecuaciones});
        if (A.length !== A[0].length) {
          throw new Error("Jacobi y Gauss-Seidel requieren la misma cantidad de ecuaciones y variables.");
        }
        Object.assign(entrada, {A, b, x0: A.map((_, i) => entrada.x0[i] ?? "0")});
      }
      const r = await ejecutarConProgreso(entrada, actualizarProgreso);
      if (actual !== version) return;
      entradaCalculada = {...entrada, metodo_salida: metodo};
      renderizar(r, metodo);
      const pestanaActiva = {sor: "sor", jacobi: "jacobi", "gauss-seidel": "seidel", iterativos: "resumen"}[metodoInicial];
      cambiarPestana(pestanaActiva, true);
      desplazarEjercicio(salida);
      registrarEjercicio("sistemas", {metodo: metodoInicial, entrada: {...entrada, ecuaciones}}, nombresMetodo[metodoInicial] +
        " · " + entrada.A.length + "×" + entrada.A.length);
      actualizarProgreso(100, "Cálculo completado");
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      Swal.close();
    } catch (error) {
      campos.disabled = false;
      await mostrarError(error);
    } finally {
      campos.disabled = false;
    }
  }

  function conservarEntrada() {
    const {A, b, x0} = leerEntrada();
    A.forEach((fila, i) => {
      borrador.A[i] ??= [];
      fila.forEach((valor, j) => { borrador.A[i][j] = valor; });
      borrador.b[i] = b[i];
      borrador.x0[i] = x0[i];
    });
  }

  function adaptarOrden(n) {
    if (!ordenValido(n) || n === ordenDibujado) return;
    conservarEntrada();
    dibujarEntrada(n, borrador);
  }

  function cargarMatriz(A, b) {
    if (A.length !== A[0].length) {
      throw new Error("Jacobi y Gauss-Seidel requieren la misma cantidad de ecuaciones y variables.");
    }
    conservarEntrada();
    for (let i = 0; i < A.length; i++) {
      borrador.A[i] ??= [];
      A[i].forEach((valor, j) => { borrador.A[i][j] = valor; });
      borrador.b[i] = b[i];
    }
    dibujarEntrada(A.length, borrador);
  }

  function vaciarMatriz() {
    conservarEntrada();
    borrador.A = [];
    borrador.b = [];
    dibujarEntrada(ordenDibujado, borrador);
  }

  function restaurarEntrada(entrada) {
    borrador = {A: [], b: [], x0: []};
    dibujarEntrada(entrada.A.length, entrada);
    criterio.value = entrada.criterio ?? "absoluto";
    criterio.dispatchEvent(new Event("change"));
    orden.value = entrada.A.length;
    buscar("iter-tolerancia").value = entrada.tolerancia;
    buscar("iter-maximo").value = entrada.maximo;
    buscar("iter-residuo").value = entrada.tolerancia_residuo ?? entrada.tolerancia;
    ordenar.checked = Boolean(entrada.reordenar);
  }

  return {resolver, ejemplo, adaptarOrden, limpiarResultado, leerEntrada, cargarMatriz, vaciarMatriz, restaurarEntrada,
    ordenActual: () => ordenDibujado};
})();
