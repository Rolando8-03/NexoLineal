// Programa 7. Los algoritmos y las gráficas se ejecutan en Python.
const numericos = {
  tab: 'biseccion', errorTab: 'medicion',
  biseccion: {metodo:'biseccion', derivacion:'analitica', h:'0.00001', criterio:'porcentual', funcion:'x**3 - 2*x - 5', a:'2', b:'3', tolerancia:'0.01', max_iter:'100'},
  graficador: {funcion:'1/x', a:'-5', b:'5'},
  posicional: {numero:'84506', base:'10', numero2:'', base2:'10', doble:false},
  medicion: {verdadero:'sqrt(2)', aproximado:'1.4142', decimales:'6'},
  comparacion: {verdadero:'10000', aproximado:'9999', verdadero2:'10', aproximado2:'9', decimales:'6'},
  maclaurin: {x:'0.5', verdadero:'1.648721', tolerancia:'0.05'},
  propagacion: {funcion:'sin(x) + x**2', x:'1', dx:'0.01'},
  resultados:{}, referenciaBiseccion:null
};
const ejemplosNumericos = [
  ['x^3 - 2x - 5','2','3','Polinomio cúbico · Programa 7'],
  ['cos(x) - x','0','1','Coseno · Programa 7'],
  ['x**2 - 2','1','2','Raíz de dos · Programa 7'],
  ['x**3 + x - 1','0','1','Cúbica creciente · Programa 7'],
  ['x**4 - 5*x**3 + 0.5*x**2 - 11*x + 10','0.55','1.1','Polinomio de la sesión 19'],
  ['x**10 - 1','0','1.3','Potencia décima · sesión 19'],
  ['x**2 + 1','-1','1','Prueba: sin cambio de signo'],
  ['x**2 - 1','1','2','Prueba: raíz en un extremo'],
  ['1/x','-1','1','Prueba: discontinuidad']
];

function numValor(v, digitos=11) {
  if (v === null || v === undefined) return 'No definido';
  const n=Number(v);
  if(!Number.isFinite(n)) return escapeHtml(v);
  if(n===0) return '0';
  if(Math.abs(n)<1e-5 || Math.abs(n)>=1e8) return n.toExponential(5);
  return Number(n.toPrecision(digitos)).toString();
}
function numTarjeta(titulo,contenido,extra='',ayuda='') {
  return `<article class="num-tarjeta ${extra}"${ayuda ? ` data-sis-help="${escapeHtml(ayuda)}"` : ''}><h3>${escapeHtml(titulo)}</h3><div class="num-cuerpo">${contenido}</div></article>`;
}
function numCampo(id,titulo,valor,ayuda='',extra='') {
  return `<label class="num-campo" for="num-${id}"><span>${escapeHtml(titulo)}</span><input id="num-${id}" class="input-nexo" value="${escapeHtml(valor)}" autocomplete="off" ${extra}>${ayuda?`<small>${escapeHtml(ayuda)}</small>`:''}</label>`;
}
function numMetricas(items) {
  return `<div class="num-metricas">${items.map(([t,v])=>`<div><span>${escapeHtml(t)}</span><strong>${v}</strong></div>`).join('')}</div>`;
}
function numTabla(cabeceras,filas,clase='') {
  return `<div class="num-tabla-scroll ${clase}"><table class="num-tabla"><thead><tr>${cabeceras.map(t=>`<th>${t}</th>`).join('')}</tr></thead><tbody>${filas.map(f=>`<tr>${f.map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
function numBotones(icono, etiqueta) {
  return `<div class="num-acciones">
    <button type="submit" data-icon="${icono}" id="num-calcular" class="btn-primario">${etiqueta}</button>
    <button type="button" data-icon="limpiar" id="num-limpiar" class="btn-secundario">Limpiar</button>
  </div>`;
}
function numSelector(id, titulo, opciones, valor) {
  return `<label class="num-campo"><span>${titulo}</span><select class="select-nexo" id="num-${id}">${contenidoSelector}${opciones.map(([k,t]) =>
    `<option value="${k}" ${valor === k ? "selected" : ""}>${t}</option>`).join("")}</select></label>`;
}

function numModos() {
  return `<nav id="nexo-numericos-tabs" class="nexo-subnav num-modos" aria-label="Modo de trabajo">
    ${[["raices","Aproximación de raíces","raices"],["errores","Análisis de error","medir"],["iterativos","Sistemas iterativos","iterar"]].map(([id, titulo, icono]) =>
      `<button type="button" data-ruta="${id}" data-icon="${icono}" ${vistaActual === id ? 'aria-current="page"' : ""}>${titulo}</button>`).join("")}
  </nav>`;
}

function numFormularioCompacto(campo, controles, icono, extras = "") {
  if (document.documentElement.dataset.interfaz === "consola") {
    return `<form id="num-form" class="sis-layout">
      <div class="num-form-cabecera">${numModos()}</div>
      <article class="num-entrada-oled"><div class="num-entrada-pantalla">${campo}${extras}</div></article>
      <aside class="sis-card sis-controls num-form-controles" aria-label="Configuración">
        <header class="sis-card-header"><h2>Configuración</h2></header>
        ${controles ? '<div class="num-fila-controles">'+controles+'</div>' : ""}
        <div class="sis-actions"><button type="submit" class="btn-primario" id="num-calcular" data-icon="${icono}">Resolver ejercicio</button>
          <button type="button" class="btn-secundario" id="num-limpiar" data-icon="limpiar">Limpiar</button></div>
      </aside>
    </form>`;
  }
  return `<form id="num-form" class="num-tarjeta num-compacto">
    <div class="num-fila-primaria">${campo}
      <button type="submit" class="btn-primario" id="num-calcular" data-icon="${icono}">Resolver ejercicio</button>
      <button type="button" class="btn-secundario" id="num-limpiar" data-icon="limpiar">Limpiar</button>
    </div>
    ${numModos()}
    ${controles ? '<div class="num-fila-controles">'+controles+'</div>' : ""}
    ${extras}
  </form>`;
}
function numAyudaFunciones() {
  return `<details class="num-ayuda"><summary>Cómo escribir la función</summary><p>Variable: x. Multiplicar: 2x o 2*x. Potencia: x^2. Constantes: pi y e.</p><p>Funciones: sin, cos, tan, sqrt, exp, log (natural), log10, abs, asin, acos y atan. Los ángulos se expresan en radianes.</p><p>Se admite LaTeX. Por ejemplo, escribe \\frac{1}{2}x o \\sqrt{x}.</p></details>`;
}
function numFormulario() {
  const tab=numericos.tab;
  if(tab==='biseccion') {
    const d=numericos.biseccion;
    const cerrado = ["biseccion", "falsa"].includes(d.metodo);
    const campos = numSelector("metodo","Método",[["biseccion","Bisección"],["falsa","Regula falsi"],
      ["newton","Newton-Raphson"],["secante","Secante"]],d.metodo) +
      numCampo("a",cerrado ? "Extremo a" : "Aproximación x₀",d.a) +
      (d.metodo === "newton" ?
        numSelector("derivacion","Derivada",[["analitica","Analítica"],["numerica","Numérica central"]],d.derivacion)
        : numCampo("b",cerrado ? "Extremo b" : "Aproximación x₁",d.b)) +
      (d.metodo === "newton" && d.derivacion === "numerica" ? numCampo("h","Paso h",d.h) : "") +
      numSelector("criterio","Criterio de parada",[
        ["porcentual", "Porcentual estricto"],
        ["absoluto", d.metodo === "biseccion" ? "Cota absoluta" : "Cambio y residuo absolutos"],
        ["fijo", "Cantidad fija"],
      ], d.criterio) +
      numCampo("tolerancia", d.criterio === "absoluto" ? "Tolerancia absoluta" :
        d.criterio === "fijo" ? "Tolerancia (%) opcional" : "Tolerancia (%)", d.tolerancia) +
      numCampo("max_iter",d.criterio === "fijo" ? "Cantidad de iteraciones" : "Iteraciones máximas",d.max_iter,"",'inputmode="numeric"');
    const icono = d.metodo === "newton" ? "tangente" : "raices";
    return numFormularioCompacto(numCampo("funcion","Función f(x)",d.funcion), campos, icono,
      `<div class="num-fila-extras">
        <div id="num-previa" class="sis-formula" aria-label="Vista previa de la función" hidden></div>
        ${numSelector("ejemplo","Ejemplos", [["","Elegir un ejemplo"],...ejemplosNumericos.map((e,i)=>[i,e[3]])], "")}
      </div>${numAyudaFunciones()}`);
  }
  if(tab==='graficador') {
    const d=numericos.graficador;
    const ejemplos = [
      ["1/x", "-5", "5", "Racional"], ["sqrt(x)", "-3", "6", "Radical"],
      ["log(x)", "-3", "6", "Logarítmica"], ["sin(x)", "-6", "6", "Trigonométrica"],
      ["exp(x)", "-3", "3", "Exponencial"], ["abs(x)", "-5", "5", "Valor absoluto"],
    ];
    return `<form id="num-form" class="num-tarjeta">
      <div class="num-form-title"><div><h2>Explorar una función</h2>
        <p>La calculadora identifica valores fuera del dominio y separa las discontinuidades.</p></div></div>
      <div class="num-entrada-principal">${numCampo("funcion", "Función f(x)", d.funcion)}
        ${numCampo("a", "Desde x", d.a)}${numCampo("b", "Hasta x", d.b)}</div>
      <div class="num-ejemplos-rapidos">${ejemplos.map(([f, a, b, etiqueta]) =>
        `<button type="button" class="btn-secundario" data-icon="grafica-sistema" data-num-grafica='${JSON.stringify([f, a, b])}'>${etiqueta}</button>`).join("")}</div>
      ${numAyudaFunciones()}${numBotones("grafica-sistema", "Graficar")}
    </form>`;
  }
  if(tab==='posicional') {
    const d=numericos.posicional;
    const bases = [["10", "Base 10 · decimal"], ["2", "Base 2 · binaria"]];
    const entrada = (sufijo, etiqueta) => `<div class="num-dos-campos">${numSelector("base" + sufijo, "Base de origen", bases, d["base" + sufijo])}
      ${numCampo("numero" + sufijo, etiqueta, d["numero" + sufijo], "También admite negativos.")}</div>`;
    return `<form id="num-form" class="num-tarjeta"><h2>Notación posicional</h2>
      ${entrada("", d.doble ? "Primer número" : "Número entero")}
      ${d.doble ? entrada("2", "Segundo número") : ""}
      <label class="sis-opcion-entrada"><input type="checkbox" id="num-segundo" ${d.doble ? "checked" : ""}>Convertir dos números</label>
      <div class="num-ejemplos-rapidos"><button type="button" class="btn-secundario" id="num-decimal-ejemplo" data-icon="base-numerica">Ejemplo: 84506 en base 10</button><button type="button" class="btn-secundario" id="num-binario-ejemplo" data-icon="base-numerica">Ejemplo: 11110011 en base 2</button></div>${numBotones("base-numerica", "Convertir")}</form>`;
  }
  const sub = numericos.errorTab;
  const d = numericos[sub];
  const modos = [
    ["medicion", "Medición", "medir"], ["comparacion", "Comparar mediciones", "comparar"],
    ["propagacion", "Propagación", "calculo"], ["maclaurin", "Serie de Maclaurin", "serie"],
    ["flotante", "Punto flotante", "base-numerica"], ["tipos", "Tipos de error", "analizar"],
  ];
  const nav = `<div class="num-subtabs" role="group" aria-label="Tipo de análisis">${modos.map(([id, etiqueta, icono]) =>
    `<button type="button" aria-pressed="${sub === id}" data-error-tab="${id}" data-icon="${icono}"
      class="${sub === id ? "activo" : ""}">${etiqueta}</button>`).join("")}</div>`;
  let controles = "";
  if (sub === "medicion" || sub === "comparacion") {
    const doble = sub === "comparacion";
    controles = numCampo("verdadero",doble ? "Valor verdadero 1" : "Valor verdadero",d.verdadero) +
      numCampo("aproximado",doble ? "Valor aproximado 1" : "Valor aproximado",d.aproximado) +
      (doble ? numCampo("verdadero2","Valor verdadero 2",d.verdadero2)+numCampo("aproximado2","Valor aproximado 2",d.aproximado2) : "") +
      numCampo("decimales","Lugares decimales",d.decimales,"Para redondear y truncar.",'inputmode="numeric"');
  } else if (sub === "propagacion") {
    controles = numCampo("x","Valor de x",d.x) + numCampo("dx","Perturbación Δx",d.dx);
  } else if (sub === "maclaurin") {
    controles = numCampo("x","Exponente x",d.x) + numCampo("verdadero","Valor verdadero de referencia",d.verdadero) +
      numCampo("tolerancia","Tolerancia (%)",d.tolerancia);
  }
  const entrada = sub === "propagacion" ? numCampo("funcion","Función f(x)",d.funcion) :
    sub === "maclaurin" ? '<p>Serie de Maclaurin de <strong>$e^x$</strong></p>' : '<p>Análisis de error</p>';
  const icono = modos.find(([id]) => id === sub)[2];
  return numFormularioCompacto(entrada, nav + controles, icono, sub === "propagacion" ? numAyudaFunciones() : "");

}
function renderNumericos() {
  const cont=document.getElementById('numericos-contenido');
  cont.innerHTML = `<div id="num-formulario">${numFormulario()}</div>
    <div id="num-error" class="num-error hidden" role="alert"></div>
    <section id="num-resultados" class="num-resultados" aria-live="polite"></section>`;
  cont.querySelectorAll("#nexo-numericos-tabs [data-ruta]").forEach(b => b.onclick = () => {
    if (b.dataset.ruta !== vistaActual) location.hash = b.dataset.ruta;
  });
  cont.querySelectorAll('[data-error-tab]').forEach(b=>b.onclick=()=>{numericos.errorTab=b.dataset.errorTab;renderNumericos();});
  cont.querySelector('#num-form')?.addEventListener('submit',e=>{e.preventDefault();calcularNumericos();});
  const grupo=numericos.tab==='errores'?numericos.errorTab:numericos.tab;
  const campos=numericos[grupo];
  if(campos) Object.keys(campos).forEach(k=>{
    const el=cont.querySelector('#num-'+k);
    if(el) el.addEventListener('input',()=>{
      campos[k]=el.value;delete numericos.resultados[grupo];cont.querySelector('#num-resultados').innerHTML='';cont.querySelector('#num-error').classList.add('hidden');
      if(grupo==='graficador') numericos.referenciaBiseccion=null;
    });
  });
  const vistaPrevia = cont.querySelector("#num-previa");
  if (vistaPrevia) {
    const funcion = cont.querySelector("#num-funcion");
    const actualizar = () => {
      const texto = funcion.value.trim().replace(/\*\*/g, "^").replace(/\*/g, "\\cdot ")
        .replace(/²/g, "^{2}").replace(/³/g, "^{3}");
      vistaPrevia.hidden = !texto || typeof katex === "undefined";
      if (!vistaPrevia.hidden) katex.render(texto, vistaPrevia, {throwOnError:false, trust:false});
    };
    funcion.addEventListener("input", actualizar);
    actualizar();
  }
  for (const id of ["metodo","derivacion","criterio"]) cont.querySelector("#num-"+id)?.addEventListener("change", () => {
    renderNumericos();
    cont.querySelector("#num-"+id)?.focus();
  });
  cont.querySelector('#num-ejemplo')?.addEventListener('change',e=>{
    if(e.target.value==='')return;
    const [f,a,b]=ejemplosNumericos[Number(e.target.value)];Object.assign(numericos.biseccion,{funcion:f,a,b});delete numericos.resultados.biseccion;renderNumericos();
  });
  cont.querySelectorAll('[data-num-grafica]').forEach(btn=>btn.onclick=()=>{
    const [f,a,b]=JSON.parse(btn.dataset.numGrafica);Object.assign(numericos.graficador,{funcion:f,a,b});numericos.referenciaBiseccion=null;delete numericos.resultados.graficador;renderNumericos();calcularNumericos();
  });
  cont.querySelector("#num-segundo")?.addEventListener("change", ({target}) => {
    numericos.posicional.doble = target.checked;
    delete numericos.resultados.posicional;
    renderNumericos();
    cont.querySelector("#num-segundo").focus();
  });
  cont.querySelector('#num-decimal-ejemplo')?.addEventListener('click',()=>{Object.assign(numericos.posicional,{numero:'84506',base:'10',doble:false});renderNumericos();calcularNumericos();});
  cont.querySelector('#num-binario-ejemplo')?.addEventListener('click',()=>{Object.assign(numericos.posicional,{numero:'11110011',base:'2',doble:false});renderNumericos();calcularNumericos();});
  cont.querySelector('#num-limpiar')?.addEventListener('click',()=>{
    if(campos) for(const k of Object.keys(campos)) if(!['base','base2','doble','tolerancia','max_iter','metodo','derivacion','h','criterio','decimales'].includes(k))campos[k]='';
    if(grupo==='graficador') numericos.referenciaBiseccion=null;
    delete numericos.resultados[grupo];renderNumericos();cont.querySelector('input')?.focus();
  });
  if(numericos.resultados[grupo]) mostrarResultadoNumerico(numericos.resultados[grupo]);
  renderMath(cont);
}
async function calcularNumericos() {
  const clave=numericos.tab==='errores'?numericos.errorTab:numericos.tab;
  const boton=document.getElementById('num-calcular');
  const error=document.getElementById('num-error');error.classList.add('hidden');
  const panel=document.getElementById('num-resultados');
  setBusy(boton,true,'Calculando…');
  try {
    if(!pythonEstaListo()) throw new Error('El motor de cálculo se está preparando. Esperá un momento y volvé a calcular.');
    let datos={accion:'numericos',opcion:clave==='medicion'?'errores':clave==='tipos'?'flotante':clave,...numericos[clave], ...(clave === 'graficador' ? {interactiva:true} : {})};
    if(clave==='graficador' && numericos.referenciaBiseccion) Object.assign(datos,numericos.referenciaBiseccion);
    if(clave==='flotante'||clave==='tipos') panel.innerHTML='<p class="num-esperando">Ejecutando los ejemplos…</p>';
    const vista = vistaActual;
    const resultado = await ejecutarTema(datos);
    if (clave === "posicional" && datos.doble) {
      resultado.segundo = await ejecutarTema({accion: "numericos", opcion: clave, numero: datos.numero2, base: datos.base2});
    }
    if (!panel.isConnected || (numericos[clave] && Object.keys(numericos[clave]).some(k => datos[k] !== numericos[clave][k]))) return;
    if (camposResolubles.has(clave)) registrarEjercicio(vista, {clave, datos},
      ({biseccion:nombreMetodo[datos.metodo] || "Raíces", graficador:"Gráfica de función", posicional:"Notación posicional",
        medicion:"Análisis de precisión", propagacion:"Propagación del error", comparacion:"Comparación de mediciones", maclaurin:"Serie de Maclaurin"})[clave]);
    numericos.resultados[clave]=resultado;
    if((numericos.tab==='errores'?numericos.errorTab:numericos.tab)===clave) mostrarResultadoNumerico(resultado);
  } catch(e) {
    if (panel.isConnected) {
      panel.innerHTML = "";
      error.textContent = e.message || String(e);
      error.classList.remove("hidden");
    }
  } finally {setBusy(boton,false);}
}
function resultadoPosicional(r) {
  const pref=r.negativo?'-':'';
  const formula=r.filas.map(t=>`${t.digito}\\cdot ${r.base}^{${t.potencia}}`).join('+');
  const suma=r.filas.map(t=>t.aporte).join(' + ');
  let html=numTarjeta('Equivalencia entre bases',numMetricas([['Base 10',`(${escapeHtml(r.decimal)})<sub>10</sub>`],['Base 2',`(${escapeHtml(r.binario)})<sub>2</sub>`]])+`<div class="num-descomposicion">$(${escapeHtml(r.origen)})_{${r.base}}=${pref}(${formula})$</div><div class="num-descomposicion">$${pref}(${suma})=(${escapeHtml(r.decimal)})_{10}$</div><p>${escapeHtml(r.procedimiento)}</p>`);
  html+=numTarjeta('Cada posición aporta un valor',numTabla(['Dígito','Posición','Potencia','Aporte decimal'],r.filas.map(t=>[t.digito,t.potencia,`${r.base}<sup>${t.potencia}</sup>`,t.aporte]))+`<details class="num-ayuda"><summary>Ver divisiones sucesivas para obtener el binario</summary>${r.divisiones.length?numTabla(['Dividendo','Cociente ÷ 2','Residuo'],r.divisiones.map(t=>[t.dividendo,t.cociente,t.resto])):'El cero se representa como 0 en ambas bases.'}</details>`);
  return html;
}

function mostrarResultadoNumerico(r) {
  const panel=document.getElementById('num-resultados');if(!panel)return;
  panel.graficaLista = null;
  let procedimiento, grafica;
  let html='';
  if (r.tipo === "raiz" || r.tipo === "biseccion") {
    [html, procedimiento] = resultadoRaices(r);
  } else if(r.tipo==='grafica') {
    html=numTarjeta('Gráfica de la función',`<button class="btn-secundario calc-ampliar" type="button" data-icon="ampliar">Ampliar gráfica</button><div class="calc-plot" aria-label="Gráfica cartesiana"></div><div class="num-grafica-datos"><span>${r.puntos} puntos evaluados</span><span>${r.validos} válidos</span><span>${r.excluidos} excluidos</span><span>${r.tramos} tramos separados</span></div><p>${escapeHtml(r.procedimiento)}</p><details class="num-ayuda"><summary>Dominio identificado en el intervalo</summary><p>${escapeHtml(r.dominio)}</p></details>`);
  } else if(r.tipo==='posicional') {
    html = resultadoPosicional(r);
    if (r.segundo) html += resultadoPosicional(r.segundo);
  } else if (r.tipo === "errores") {
    html = numTarjeta("Medición", numMetricas([
      ["Valor verdadero",numValor(r.verdadero)],["Valor aproximado",numValor(r.aproximado)],
      ["Error con signo",numValor(r.signo)],["Error absoluto",numValor(r.absoluto)],
      ["Error relativo",numValor(r.relativo)],["Error porcentual",numPorcentaje(r.porcentual)],
    ]) + `<p>${escapeHtml(r.mensaje)}</p>`);
    procedimiento = numTarjeta("Cálculo de los errores",
      `<p>${escapeHtml(r.procedimiento)}</p><p>$E_t=${numValor(r.verdadero)}-(${numValor(r.aproximado)})=${numValor(r.signo)}$</p>`) +
      numTarjeta("Redondeo y truncamiento", `<p>A ${r.decimales} lugares decimales. El redondeo elige el valor más próximo y el truncamiento descarta las cifras sobrantes.</p>`+
        numTabla(["Operación","Valor","Error con signo"],[
          ["Redondeo",numValor(r.redondeo),numValor(r.error_redondeo)],
          ["Truncamiento",numValor(r.truncamiento),numValor(r.error_truncamiento)],
        ]));
  } else if (r.tipo === "comparacion") {
    html = numTarjeta("Datos y errores",numTabla(["Medición","Verdadero","Aproximado","Error con signo","Absoluto","Relativo","Porcentual"],
      r.mediciones.map((m,i) => [i+1,...["verdadero","aproximado","signo","absoluto","relativo"].map(k => numValor(m[k])),numPorcentaje(m.porcentual)])));
    procedimiento = numTarjeta("Sustituciones",
      r.mediciones.map(m => `<p>$E_t=${numValor(m.verdadero)}-(${numValor(m.aproximado)})=${numValor(m.signo)}$${m.porcentual === null ? "" :
        String.raw` · $\varepsilon_t=100\frac{|${numValor(m.signo)}|}{|${numValor(m.verdadero)}|}=${numValor(m.porcentual)}\%$`}</p>`).join(""));
  } else if (r.tipo === "propagacion") {
    html = numTarjeta("Propagación del error",numMetricas([
      ["Δy aproximado",numValor(r.aproximado)],["Δy real",numValor(r.real)],["Diferencia absoluta",numValor(r.diferencia)],
      ["Diferencia porcentual",numPorcentaje(r.porcentual)],
    ]) + `<p>x = ${numValor(r.x)} · Δx = ${numValor(r.dx)}</p>`);
    procedimiento = numTarjeta("Aproximación diferencial y cambio exacto", String.raw`
      <p>$f(x)=${escapeHtml(r.latex)}$, $f'(x)=${escapeHtml(r.derivada)}$</p>
      <p>$\Delta y_{\mathrm{aprox}}=f'(x)\Delta x=${numValor(r.pendiente)}(${numValor(r.dx)})=${numValor(r.aproximado)}$</p>
      <p>$\Delta y_{\mathrm{real}}=f(${numValor(r.x)}+(${numValor(r.dx)}))-f(${numValor(r.x)})=${numValor(r.real)}$</p>
      <p>${escapeHtml(r.procedimiento)}</p>`);
  } else if (r.tipo === "maclaurin") {
    const ultima = r.filas.at(-1);
    html = numTarjeta("Serie de Maclaurin",numMetricas([
      ["Valor verdadero",numValor(r.referencia)],["Suma acumulada",numValor(ultima.suma)],
      ["Error verdadero",numPorcentaje(ultima.verdadero)],["Error aproximado",numPorcentaje(ultima.aproximado)],
    ]) + (r.primera === null ? "<p>Se agotó el máximo de términos.</p>" :
      `<p>La primera fila con error aproximado estrictamente menor que ${numPorcentaje(r.tolerancia)} es k = ${r.primera} (${r.primera+1} términos).</p>`));
    procedimiento = numTarjeta("Sumar término a término", String.raw`
      <p>$x=${numValor(r.x)},\quad t_k=\frac{x^k}{k!},\quad S_k=S_{k-1}+t_k$</p>
      <p>$\varepsilon_t=100\left|\frac{v-S_k}{v}\right|,\quad \varepsilon_a=100\left|\frac{S_k-S_{k-1}}{S_k}\right|$</p>`+
      numTabla(["k","Término","Suma acumulada","Error verdadero (%)","Error aproximado (%)"],
        r.filas.map(f => [f.k,numValor(f.termino),numValor(f.suma),numValor(f.verdadero),f.k ? numValor(f.aproximado) : "—"])));
  } else if(r.tipo==='flotante' && numericos.errorTab==='tipos') {
    html=r.tipos.map(t=>numTarjeta(t.nombre,`<p>${escapeHtml(t.definicion)}</p><p class="num-referencia">${escapeHtml(t.ejemplo)}</p>`)).join('');
  } else if(r.tipo==='flotante') {
    html=numTarjeta('0.1 + 0.2 == 0.3',`<div class="num-metricas"><div><span>Suma observada</span><strong>${escapeHtml(r.suma)}</strong></div><div><span>Comparación exacta</span><strong>${r.iguales?'True':'False'}</strong></div><div><span>Diferencia absoluta</span><strong>${escapeHtml(r.diferencia)}</strong></div></div><p>${escapeHtml(r.procedimiento)}</p>`);
    html+=numTarjeta('Límites de float y épsilon de máquina',numTabla(['Propiedad','Valor observado'],[['Épsilon de máquina',r.epsilon],['Siguiente float mayor que 1',r.siguiente_uno],['Máximo finito',r.maximo],['Mínimo normal positivo',r.minimo_normal],['Mínimo subnormal positivo',r.minimo_subnormal]]));
    html+=r.demos.map(d=>numTarjeta(d.nombre,`<p>Resultado observado: <strong>${escapeHtml(d.resultado)}</strong> · ${d.finito?'Finito':'No finito'}</p><p>${d.nombre==='Overflow'?'Operación: máximo float64 × 2.':'Operación: mínimo subnormal positivo float64 ÷ 2.'}</p><p>${d.advertencias.length?'Advertencias capturadas: '+d.advertencias.map(escapeHtml).join('; '):'No se emitió una advertencia en este entorno.'}</p>`)).join('');
    html+=numTarjeta('El orden de las operaciones importa',`<p>(10<sup>16</sup> + 1) − 10<sup>16</sup> = ${escapeHtml(r.inestabilidad.directo)}</p><p>(10<sup>16</sup> − 10<sup>16</sup>) + 1 = ${escapeHtml(r.inestabilidad.reordenado)}</p><p>La primera suma pierde la unidad al redondearse. La reformulación conserva ese dato.</p>`);
  }
  if (r.curva) {
    grafica = numTarjeta(r.tabla.length ? "Gráfica por iteración" : "Gráfica de la función",
      (r.tabla.length ? `<label>Iteración <output id="num-k">1</output>
      <input aria-label="Iteración" id="num-iteracion" type="range" min="1" max="${r.tabla.length}" value="1"></label>` : "") +
      '<div id="num-traza" aria-label="Gráfica de la función y sus aproximaciones"></div>', "calc-grafica");
  }
  if (procedimiento) {
    const analisis = vistaActual === "errores";
    const pestanas = [["resumen",analisis?"Datos y errores":"Resumen",html],
      ["procedimiento",analisis?"Desarrollo":"Procedimiento",procedimiento]];
    if (grafica) pestanas.push(["grafica","Gráfica",grafica]);
    if (r.tipo === "comparacion") pestanas.push(["comparacion","Comparación",
      numTarjeta("Comparación relativa",`<p>${escapeHtml(r.mensaje)}</p>`)]);
    montarPestanasNumericas(panel, pestanas);
  } else panel.innerHTML = html;
  renderMath(panel);
  instalarAyudasResultado(panel);
  panel.querySelectorAll(".raiz-sustituciones details").forEach(detalle => {
    if (detalle.open) renderizarIteracionRaiz(detalle);
    else detalle.addEventListener("toggle", () => {
      if (detalle.open) { renderizarIteracionRaiz(detalle); instalarAyudasResultado(detalle); }
    });
  });
  if (grafica) panel.graficaLista = dibujarRaices(panel, r);
  if (r.tipo === "grafica" && r.grafica) {
    const zona = panel.querySelector(".num-tarjeta");
    zona.classList.add("calc-grafica");
    panel.graficaLista = import("./calculadora.js").then(({dibujar}) => dibujar(zona, r.grafica)).catch(error => {
      zona.querySelector(".calc-plot").textContent = error.message;
    });
  }
  const tituloPDF = document.querySelector("#numericos-titulo").textContent;
  const entradaPDF = (r.tipo === "raiz" || r.tipo === "biseccion") ? nombreMetodo[r.metodo || "biseccion"] + " · f(x) = " + r.funcion : r.funcion || (r.tipo === "errores" ? "Referencia " + r.verdadero + ", aproximación " + r.aproximado : tituloPDF);
  agregarPDF(panel,tituloPDF,entradaPDF,"NexoLineal_"+(vistaActual === "raices" ? "Raices" : vistaActual === "errores" ? "Errores" : vistaActual === "graficador" ? "Grafica" : "Posicional")+".pdf");
  if (procedimiento) {
    const botonPdf = panel.querySelector("[data-descargar-panel]");
    panel.querySelector(".num-resultado-barra").append(botonPdf);
  }
  panel.querySelector("#num-analizar-error")?.addEventListener("click", () => {
    Object.assign(numericos.medicion, {verdadero:String(r.referencia.raiz), aproximado:String(r.raiz)});
    delete numericos.resultados.medicion;
    numericos.errorTab = "medicion";
    location.hash = "errores";
  });
  document.getElementById('num-exportar')?.addEventListener('click',()=>{
    const claves = ['k','a','b','fa','fb','pendiente','xr','fr','ea','porcentaje','cota','signo','x_menos','f_menos','x_mas','f_mas']
      .filter(k => r.tabla.some(f => k in f));
    const csv=[claves.join(','),...r.tabla.map(t=>claves.map(k=>t[k]??'').join(','))].join('\n');
    guardarArchivoNexo(new Blob([csv], {type:"text/csv;charset=utf-8"}),
      (r.metodo || "Biseccion") + ".csv").catch(mostrarError);
  });
}
const camposResolubles = new Set(["biseccion", "graficador", "posicional", "medicion", "propagacion", "comparacion", "maclaurin"]);
document.addEventListener("nexo:vista", ({detail: vista}) => {
  if (!["errores", "raices", "posicional", "graficador"].includes(vista)) return;
  numericos.tab = vista === "errores" ? "errores" : vista === "posicional" || vista === "graficador" ? vista
    : "biseccion";
  document.getElementById("numericos-titulo").textContent = {
    raices: "Raíces", errores: "Errores y aproximaciones", posicional: "Notación posicional", graficador: "Graficadora de funciones",
  }[vista];
  renderNumericos();
});
function restaurarNumericos(vista, clave, datos) {
  if (!camposResolubles.has(clave)) return;
  Object.keys(numericos[clave]).forEach(k => { if (k in datos) numericos[clave][k] = datos[k]; });
  if (clave === "biseccion" && !("criterio" in datos)) numericos.biseccion.criterio = "absoluto";
  if (clave === "graficador") {
    numericos.referenciaBiseccion = datos.raiz === undefined ? null :
      {raiz: datos.raiz, intervalo_raiz: datos.intervalo_raiz};
  }
  if (clave === "posicional" && !("doble" in datos)) numericos.posicional.doble = false;
  if (vista === "errores") numericos.errorTab = clave;
  else numericos.tab = clave;
  delete numericos.resultados[clave];
  renderNumericos();
  return true;
}

document.addEventListener("nexo:recuperar", ({detail}) => {
  if (!["errores", "raices", "posicional", "graficador"].includes(detail.vista)) return;
  if (restaurarNumericos(detail.vista, detail.datos.clave, detail.datos.datos)) void calcularNumericos();
});

document.addEventListener("nexo:ejemplo-taller", ({detail}) => {
  if (detail === "raices") restaurarNumericos("raices", "biseccion", {
    metodo: "secante", funcion: "0.35*x^2+0.6", a: "0", b: "1", criterio: "absoluto",
  });
});

document.addEventListener("nexo:precargar", ({detail: {e, datos}}) => {
  const vista = rutasGuia[e.operacion];
  if (vistaActual !== vista || !["posicional", "raices", "errores"].includes(vista)) return;
  if (vista === "raices") {
    restaurarNumericos(vista, "biseccion", {...datos, metodo: e.seleccion, criterio: e.criterio, derivacion: "analitica"});
  } else if (vista === "posicional") {
    const [primero, segundo] = e.campos.map(({id}) => datos[id]);
    restaurarNumericos(vista, vista, {numero: primero, base: String(e.bases[0]),
      numero2: segundo ?? "", base2: String(e.bases[1] ?? 10), doble: segundo !== undefined});
  } else {
    restaurarNumericos(vista, e.operacion, {decimales: "6", ...datos});
  }
});

const nombreMetodo = {biseccion:"Bisección", falsa:"Regula falsi", newton:"Newton-Raphson", secante:"Secante"};
const formulasRaices = {
  biseccion: String.raw`x_r=\frac{a+b}{2}`,
  falsa: String.raw`x_r=b-\frac{f(b)(b-a)}{f(b)-f(a)}`,
  newton: String.raw`x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)}`,
  secante: String.raw`x_{k+1}=x_k-\frac{f(x_k)(x_k-x_{k-1})}{f(x_k)-f(x_{k-1})}`,
};

function numSeis(v) {
  return v === null || v === undefined ? "—" : Number(v).toFixed(6);
}

function numPorcentaje(v) {
  return v === null || v === undefined ? "No definido" : numValor(v)+" %";
}

function valorRaizLatex(v) {
  if (v === null || v === undefined) return String.raw`\text{—}`;
  return numValor(v).replace(/e([+-]?\d+)$/i, (_, exp) => String.raw`\times10^{${Number(exp)}}`);
}

function sustitucionRaiz(metodo, t, previo, h) {
  const [a,b,fa,fb,d,xr] = ["a","b","fa","fb","pendiente","xr"].map(k => valorRaizLatex(t[k]));
  const expresion = {
    biseccion: String.raw`\frac{(${a})+(${b})}{2}`,
    falsa: String.raw`${b}-\frac{(${fb})((${b})-(${a}))}{(${fb})-(${fa})}`,
    newton: String.raw`${b}-\frac{${fb}}{${d}}`,
    secante: String.raw`${b}-\frac{(${fb})((${b})-(${a}))}{(${fb})-(${fa})}`,
  }[metodo];
  const cerrado = ["biseccion","falsa"].includes(metodo);
  const lineas = metodo === "newton" ? [String.raw`f(${b})\approx ${fb}`] :
    [String.raw`f(${a})\approx ${fa},\quad f(${b})\approx ${fb}`];
  if (metodo === "newton") {
    if (h) {
      const [xm,fm,xp,fp] = ["x_menos","f_menos","x_mas","f_mas"].map(k => valorRaizLatex(t[k]));
      lineas.push(String.raw`f(${xm})\approx ${fm},\quad f(${xp})\approx ${fp}`);
      lineas.push(String.raw`f'(x_k)\approx\frac{(${fp})-(${fm})}{2(${valorRaizLatex(h)})}\approx ${d}`);
    } else lineas.push(String.raw`f'(${b})\approx ${d}`);
  }
  lineas.push(String.raw`${cerrado ? "x_r" : "x_{k+1}"}\approx ${expresion}\approx ${xr}`);
  if (cerrado) lineas.push(String.raw`\operatorname{sgn}(f(a)f(x_r))=${t.signo},\quad [a_{\mathrm{sig}},b_{\mathrm{sig}}]=[${t.siguiente.map(valorRaizLatex).join(",")}]`);
  if (metodo === "biseccion") lineas.push(String.raw`E_b=\frac{(${b})-(${a})}{2}\approx ${valorRaizLatex(t.cota)}`);
  lineas.push(String.raw`\left|f(${xr})\right|\approx ${valorRaizLatex(Math.abs(t.fr))}`);
  if (t.ea !== null) {
    const anterior = cerrado ? previo?.xr : t.b;
    lineas.push(String.raw`\Delta=\left|${xr}-(${valorRaizLatex(anterior)})\right|\approx ${valorRaizLatex(t.ea)}`);
    if (t.porcentaje !== null) lineas.push(String.raw`\varepsilon_a=100\frac{\Delta}{\lvert ${xr}\rvert}\approx ${valorRaizLatex(t.porcentaje)}\,\%`);
  }
  return `<details data-sis-help="${escapeHtml(explicacionResultado({titulo:nombreMetodo[metodo]}))}" ${previo ? "" : "open"}><summary>Iteración ${t.k}</summary><template>${lineas.map(l =>
    `<div class="raiz-tabla-latex">$$${escapeHtml(l)}$$</div>`).join("")}</template></details>`;
}

function renderizarIteracionRaiz(detalle) {
  const plantilla = detalle.querySelector("template");
  if (!plantilla) return;
  plantilla.replaceWith(plantilla.content.cloneNode(true));
  renderMath(detalle);
}

function resultadoRaices(r) {
  const metodo = r.metodo || "biseccion";
  const cerrado = metodo === "biseccion" || metodo === "falsa";
  const punto = r.inicial.map(v => numValor(v, 12));
  const datos = cerrado ? `Intervalo inicial [${punto.join(", ")}]` :
    `x₀ = ${punto[0]}${metodo === "secante" ? " · x₁ = "+punto[1] : ""}`;
  const tolerancia = r.tolerancia === null ? "Sin umbral porcentual" :
    numValor(r.tolerancia)+(r.criterio === "absoluto" ? " (absoluta)" : " %");
  const criterio = r.criterio === "porcentual" ? "Error porcentual estrictamente menor" :
    r.criterio === "fijo" ? "Cantidad fija" : metodo === "biseccion" ? "Cota absoluta" : "Cambio y residuo absolutos";
  const resumen = numTarjeta(nombreMetodo[metodo], `<p>$f(x)=${escapeHtml(r.latex)}$ · ${datos}</p>
    <p>$${formulasRaices[metodo]}$</p><p>${criterio} · ${tolerancia} · Iteraciones solicitadas como máximo: ${r.max_iter}</p>` +
    numMetricas([
      ["Aproximación",numSeis(r.raiz)],["Iteraciones",r.iteraciones],
      ["Error aproximado",r.porcentaje === null ? "No definido" : numSeis(r.porcentaje)+" %"],
      ["Cambio absoluto",numSeis(r.cambio)],
      ...(r.cota === undefined ? [] : [["Cota absoluta",numValor(r.cota)]]),
      ["Residuo absoluto",numValor(Math.abs(r.residuo))],
    ]) + `<p class="${r.convergio || r.estado === "fijo" ? "num-exito" : "num-advertencia"}">${escapeHtml(r.mensaje)}</p>` +
    (r.referencia?.disponible ? `<p class="num-referencia">Contraste con SciPy: ${numValor(r.referencia.raiz,14)} · Diferencia absoluta ${numValor(r.referencia.diferencia)}</p>
      <button type="button" class="btn-secundario" id="num-analizar-error" data-icon="medir">Analizar la precisión</button>` : ""));
  const configuracion = {
    biseccion: [["a","a"],["b","b"],["xᵣ","xr"],["f(a)","fa"],["f(b)","fb"],["f(xᵣ)","fr"]],
    falsa: [["a","a"],["b","b"],["xᵣ","xr"],["f(a)","fa"],["f(b)","fb"],["f(xᵣ)","fr"]],
    newton: [["xₖ","b"],["f(xₖ)","fb"],["f′(xₖ)","pendiente"],["xₖ₊₁","xr"]],
    secante: [["xₖ₋₁","a"],["xₖ","b"],["xₖ₊₁","xr"],["f(xₖ₋₁)","fa"],["f(xₖ)","fb"]],
  }[metodo];
  const extras = [
    ...(cerrado ? ["Signo f(a)·f(xᵣ)","Intervalo conservado"] : []),
    ...(metodo === "biseccion" ? ["Cota"] : []),
    ...(r.paso ? ["xₖ−h","f(xₖ−h)","xₖ+h","f(xₖ+h)"] : []),
  ];
  const simbolos = {
    "xᵣ":"x_r", "f(xᵣ)":"f(x_r)", "xₖ":"x_k", "f(xₖ)":"f(x_k)", "f′(xₖ)":"f'(x_k)",
    "xₖ₊₁":"x_{k+1}", "xₖ₋₁":"x_{k-1}", "f(xₖ₋₁)":"f(x_{k-1})",
    "Signo f(a)·f(xᵣ)":String.raw`\operatorname{sgn}(f(a)f(x_r))`,
    "Intervalo conservado":String.raw`[a_{\mathrm{sig}},b_{\mathrm{sig}}]`, "Cota":"E_b",
    "xₖ−h":"x_k-h", "f(xₖ−h)":"f(x_k-h)", "xₖ+h":"x_k+h", "f(xₖ+h)":"f(x_k+h)",
  };
  const celda = v => `$${escapeHtml(v)}$`;
  const dato = v => celda(valorRaizLatex(v));
  const tabla = numTabla(
    ["k", ...configuracion.map(c => c[0]), ...extras].map(c => celda(simbolos[c] ?? c))
      .concat([String.raw`\Delta`, String.raw`\varepsilon_a\,(\%)`, String.raw`\left|f(x_{\mathrm{nuevo}})\right|`].map(celda)),
    r.tabla.map(t => [
      ...[t.k, ...configuracion.map(([, k]) => t[k])].map(dato),
      ...(cerrado ? [dato(t.signo), celda("[" + t.siguiente.map(valorRaizLatex).join(", ") + "]")] : []),
      ...(metodo === "biseccion" ? [dato(t.cota)] : []),
      ...(r.paso ? ["x_menos","f_menos","x_mas","f_mas"].map(k => dato(t[k])) : []),
      dato(t.ea), t.porcentaje === null ? escapeHtml(t.er_estado) : dato(t.porcentaje), dato(Math.abs(t.fr)),
    ]), "num-biseccion-tabla");
  const derivacion = r.paso ? String.raw`<p>$f'(x_k)\approx\frac{f(x_k+h)-f(x_k-h)}{2h}$ con $h=${numValor(r.paso)}$.</p>` :
    r.derivada ? String.raw`<p>$f'(x)=\frac{d}{dx}\left(${escapeHtml(r.latex)}\right)=${escapeHtml(r.derivada)}$.</p>` : "";
  let validacion = cerrado && r.tabla.length ?
    `<p>Se verifica continuidad en el intervalo original y cambio de signo en los extremos.
       f(a₀) ≈ ${numSeis(r.tabla[0].fa)} · f(b₀) ≈ ${numSeis(r.tabla[0].fb)}.</p>` : "";
  if (metodo === "newton") {
    const primera = r.tabla[0];
    if (primera) {
      validacion = `<p><strong>Verificación de la derivada inicial.</strong> f′(x₀) ≈ ${numValor(primera.pendiente, 12)}.
        Su magnitud supera el umbral numérico para calcular el paso. Los argumentos trigonométricos se miden en radianes.</p>`;
    } else if (r.estado === "pendiente") {
      validacion = `<p><strong>Verificación de la derivada inicial.</strong> ${escapeHtml(r.mensaje)}</p>`;
    }
  }
  const sustituciones = '<div class="raiz-sustituciones">' +
    r.tabla.map((t, i) => sustitucionRaiz(metodo, t, r.tabla[i-1], r.paso)).join("") + "</div>";
  const procedimiento = numTarjeta("Fórmulas, sustituciones y tabla",
    `<p>$${formulasRaices[metodo]}$</p>` + derivacion + validacion + sustituciones +
    String.raw`<p>$\varepsilon_a=100\left|\frac{x_{\mathrm{nuevo}}-x_{\mathrm{anterior}}}{x_{\mathrm{nuevo}}}\right|$.
      Si la aproximación nueva es cero el porcentaje queda indefinido. La parada se decide con la precisión interna.</p>`+
    (r.tabla.length ? tabla + '<button class="btn-secundario" id="num-exportar" data-icon="descargar">Descargar tabla CSV</button>' :
      "<p>No se registraron iteraciones.</p>"), "", explicacionResultado({titulo:nombreMetodo[metodo]}));
  return [resumen, procedimiento];
}

function montarPestanasNumericas(panel, pestanas) {
  const iconos = {resumen: "analizar", procedimiento: "escalonar", grafica: "grafica-sistema", comparacion: "comparar"};
  panel.innerHTML = '<div class="num-resultado-barra"><div class="num-tabs" role="tablist" aria-label="Resultados">' +
    pestanas.map(([id,titulo],i) => `<button type="button" id="num-tab-${id}" data-icon="${iconos[id]}" role="tab"${i ? ' tabindex="-1"' : ' class="activo"'}
      aria-controls="num-panel-${id}" aria-selected="${!i}">${titulo}</button>`).join("") + "</div></div>" +
    pestanas.map(([id,,cuerpo],i) => `<section data-num-pdf id="num-panel-${id}" role="tabpanel" aria-labelledby="num-tab-${id}" ${i ? "hidden" : ""}>${cuerpo}</section>`).join("");
  const botones = [...panel.querySelectorAll('[role="tab"]')];
  for (const [i, boton] of botones.entries()) {
    boton.onclick = () => {
      for (const otro of botones) {
        const activo = otro === boton;
        otro.classList.toggle("activo", activo);
        otro.setAttribute("aria-selected", String(activo));
        otro.tabIndex = activo ? 0 : -1;
        document.getElementById(otro.getAttribute("aria-controls")).hidden = !activo;
      }
      if (boton.id === "num-tab-grafica") {
        void panel.graficaLista?.then(() => {
          const traza = panel.querySelector("#num-traza");
          if (traza?.data && traza.offsetWidth) return Plotly.Plots.resize(traza);
        }).catch(() => {});
      }
    };
    boton.onkeydown = evento => {
      const direccion = {ArrowRight:1,ArrowLeft:-1}[evento.key];
      if (!direccion) return;
      evento.preventDefault();
      const siguiente = botones[(i+direccion+botones.length)%botones.length];
      siguiente.click();
      siguiente.focus();
    };
  }
}

async function dibujarRaices(panel, r) {
  const zona = panel.querySelector("#num-traza");
  const selector = panel.querySelector("#num-iteracion");
  if (!r.curva.length) {
    zona.textContent = "No hay muestras reales finitas para la gráfica en este tramo.";
    return;
  }
  try {
    const {cargarScriptLocal} = await import("./sistemas-grafica.js");
    await cargarScriptLocal("plotly-gl3d.min.js");
    if (!zona.isConnected) return;
    const metodo = r.metodo || "biseccion";
    async function dibujar() {
      const t = selector ? r.tabla[Number(selector.value)-1] : null;
      if (selector) panel.querySelector("#num-k").value = t.k;
      const series = r.curva.map((p,i) => ({x:p.map(v=>v[0]), y:p.map(v=>v[1]), mode:p.length===1?"markers":"lines",
        name:"f(x)",legendgroup:"funcion",showlegend:i===0,line:{color:"#3188d3"}}));
      if (t?.siguiente) series.push(
        {x:[t.a,t.b],y:[0,0],mode:"lines+markers",name:"Intervalo de la fila",line:{dash:"dash"}},
        {x:t.siguiente,y:[0,0],mode:"lines+markers",name:"Intervalo conservado"},
      );
      if (t && metodo !== "biseccion") {
        const xx = metodo === "newton" ? [t.b,t.xr] : [t.a,t.b,t.xr];
        const yy = metodo === "newton" ? [t.fb,0] : [t.fa,t.fb,0];
        series.push({x:xx,y:yy,mode:"lines+markers",name:metodo === "newton" ? "Tangente" : "Secante"});
      }
      if (t || r.convergio) series.push({
        x:[t?.xr ?? r.raiz],y:[t?.fr ?? r.residuo],mode:"markers",name:"Aproximación",marker:{size:9},
      });
      await Plotly.react(zona, series, {
        paper_bgcolor:"transparent", plot_bgcolor:"transparent",
        font:{color:getComputedStyle(panel).color}, margin:{l:50,r:15,t:10,b:55},
        xaxis:{title:{text:"x"},gridcolor:"rgba(128,145,170,.28)"},
        yaxis:{title:{text:"f(x)"},gridcolor:"rgba(128,145,170,.28)"},
        legend:{orientation:"h"}, uirevision:"iteracion",
      }, {responsive:true,displaylogo:false,scrollZoom:true,modeBarButtonsToRemove:["select2d","lasso2d"]});
    }
    if (selector) selector.oninput = () => {panel.graficaLista = dibujar();};
    await dibujar();
  } catch {
    zona.textContent = "No se pudo cargar la gráfica.";
  }
}
