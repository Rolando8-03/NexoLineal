const modulosNexo = [
  {id: "sistemas", nombre: "Sistemas lineales", etiqueta: "SISTEMAS LINEALES", titulo: "Resuelve tu sistema", icono: "sistemas"},
  {id: "vectores", nombre: "Vectores en el espacio", etiqueta: "VECTORES EN EL ESPACIO", titulo: "Realiza operaciones vectoriales", icono: "vectores"},
  {id: "matrices", nombre: "Matrices", etiqueta: "MATRICES", titulo: "Realiza operaciones matriciales", icono: "matrices"},
  {id: "transformaciones", nombre: "Transformaciones lineales", etiqueta: "TRANSFORMACIONES LINEALES", titulo: "Evalúa de ℝⁿ a ℝⁿ", icono: "transformaciones"},
  {id: "basica", nombre: "Calculadora", etiqueta: "CALCULADORA", titulo: "Derivadas, integrales, graficadora y más", icono: "calculadora"},
  {id: "numericos", nombre: "Métodos numéricos", etiqueta: "MÉTODOS NUMÉRICOS", titulo: "Métodos iterativos y errores", icono: "numericos"},
];

const herramientasNexo = {
  calculo: {padre: "basica", nombre: "Derivadas e integrales"},
  graficador: {padre: "basica", nombre: "Graficadora de funciones"},
  posicional: {padre: "basica", nombre: "Notación posicional"},
  conjuntos: {padre: "basica", nombre: "Conjuntos", detalle: "Unión, intersección, cardinalidad y diagrama de Venn"},
  raices: {padre: "numericos", nombre: "Raíces", detalle: "Bisección, falsa posición, Newton-Raphson y secante"},
  errores: {padre: "numericos", nombre: "Errores", detalle: "Precisión, propagación y punto flotante"},
  iterativos: {padre: "numericos", nombre: "Sistemas iterativos", detalle: "Jacobi y Gauss-Seidel"},
};

const dibujosNexo = {
  interfaces: '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M9 4v16m0-8h12"/>',
  inicio: '<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"/>',
  buscar: '<circle cx="10.5" cy="10.5" r="5.8"/><path d="m15 15 4.7 4.7"/>',
  sol: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
  luna: '<path d="M20.8 13.2A8.9 8.9 0 0 1 10.8 3a9 9 0 1 0 10 10.2z"/>',
  historial: '<path d="M3 12a9 9 0 1 1 2.8 6.5M3 5v7h7m2-5v5l3 2"/>',
  atajos: '<path d="M9 18h6m-5 3h4m-7.6-10a5.6 5.6 0 1 1 11.2 0c0 2-1.1 3-2 4.1-.3.35-.5.65-.6.9H9c-.1-.25-.3-.55-.6-.9C7.5 14 6.4 13 6.4 11z"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/>',
  flecha: '<path d="m9 6 6 6-6 6"/>',
  cerrar: '<path d="m6 6 12 12M18 6 6 18"/>',
  numericos: '<path d="M3 19h18M5 16l4-7 4 4 6-8"/><circle cx="5" cy="16" r="1"/><circle cx="9" cy="9" r="1"/><circle cx="13" cy="13" r="1"/><circle cx="19" cy="5" r="1"/>',
  calculadora: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h.01m4 0h.01m4 0h.01M8 15h.01m4 0h.01m4 0v3m-8 0h.01m4 0h.01"/>',
};

function iconoNexo(nombre) {
  const dibujo = dibujosNexo[nombre];
  if (!dibujo) {
    const imagen = new URL("assets/iconos/" + nombre + ".svg", document.baseURI);
    return '<span class="nexo-simbolo" aria-hidden="true" style="--simbolo:url(' + imagen.href + ')"></span>';
  }
  return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">' + dibujo + '</svg>';
}

function guardarLocalNexo(clave, valor) {
  try { localStorage.setItem(clave, JSON.stringify(valor)); }
  catch { /* El navegador puede bloquear el almacenamiento. */ }
}

function leerLocalNexo(clave, defecto) {
  try { return JSON.parse(localStorage.getItem(clave)) ?? defecto; }
  catch { return defecto; }
}

function leerEjerciciosNexo() {
  const actuales = leerLocalNexo("nexolineal.ejercicios.v1", null);
  if (Array.isArray(actuales)) return actuales;
  const anteriores = leerLocalNexo("nexolineal_historial_sistemas_v3", []);
  if (!Array.isArray(anteriores)) return [];
  return anteriores.filter(e => e && e.A?.length && Array.isArray(e.b) && Number.isFinite(Date.parse(e.fecha))).map(e => {
    const valor = dato => String(dato ?? "").trim() || "0";
    const entrada = {textos_A: e.A.map(fila => fila.map(valor)), textos_b: e.b.map(valor)};
    const datos = {metodo: "gauss-jordan", entrada};
    return {vista: "sistemas", datos, titulo: "Gauss-Jordan · " + e.filas + "×" + e.columnas,
      clave: JSON.stringify(["sistemas", datos]), fecha: Date.parse(e.fecha)};
  });
}

function registrarEjercicio(vista, datos, titulo) {
  const historial = leerEjerciciosNexo();
  const clave = JSON.stringify([vista, datos]);
  guardarLocalNexo("nexolineal.ejercicios.v1", [
    {vista, datos, titulo, clave, fecha: Date.now()},
    ...historial.filter(x => x.clave !== clave).slice(0, 29),
  ]);
}

function numeroRutaExamen(ruta) {
  const n = /^ejercicio-(\d{1,3})$/.exec(ruta);
  return n && Number(n[1]) >= 1 && Number(n[1]) <= 131 ? Number(n[1]) : null;
}

const rutaPrincipal = ruta => herramientasNexo[ruta]?.padre ?? ruta;

(() => {
  const raiz = document.documentElement;
  const opciones = leerLocalNexo("nexolineal.preferencias", {});
  let claro = opciones.claro === true;
  const dialogo = $("#nexo-dialogo");
  const contenido = $("#nexo-dialogo-contenido");
  let catalogoTeoremas;
  let buscandoTeoremas;

  function botonIcono(accion, nombre, icono = accion) {
    return '<button type="button" class="nexo-icono" data-accion-nexo="' + accion +
      '" title="' + nombre + '" aria-label="' + nombre + '">' + iconoNexo(icono) + '</button>';
  }

  const menuMovil = document.createElement("button");
  menuMovil.id = "nexo-menu-movil";
  menuMovil.type = "button";
  menuMovil.className = "nexo-icono";
  menuMovil.setAttribute("aria-label", "Abrir navegación");
  menuMovil.setAttribute("aria-controls", "nexo-sidebar");
  menuMovil.setAttribute("aria-expanded", "false");
  menuMovil.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h16"/></svg>';
  document.body.append(menuMovil);
  const fondoMenu = document.createElement("button");
  fondoMenu.id = "nexo-menu-fondo";
  fondoMenu.setAttribute("aria-label", "Cerrar navegación");
  fondoMenu.hidden = true;
  document.body.append(fondoMenu);
  function cerrarMenuMovil() {
    raiz.removeAttribute("data-menu-abierto");
    menuMovil.setAttribute("aria-expanded", "false");
    fondoMenu.hidden = true;
    $("#nexo-sidebar").inert = matchMedia("(max-width:760px)").matches;
  }
  menuMovil.onclick = () => {
    if (raiz.hasAttribute("data-menu-abierto")) cerrarMenuMovil();
    else {
      raiz.setAttribute("data-menu-abierto", "");
      menuMovil.setAttribute("aria-expanded", "true");
      fondoMenu.hidden = false;
      $("#nexo-sidebar").inert = false;
    }
  };
  fondoMenu.onclick = cerrarMenuMovil;
  matchMedia("(max-width:760px)").addEventListener("change", () => {cerrarMenuMovil(); colocarInterfaz();});
  document.addEventListener("keydown", e => {if (e.key === "Escape") cerrarMenuMovil();});

  const cambiarInterfaz = botonIcono("interfaces", "Cambiar de interfaz", "interfaces");
  const acciones = botonIcono("tema", "Cambiar tema", "sol") +
    botonIcono("historial", "Historial") + botonIcono("atajos", "Atajos del teclado");
  $("#nexo-sidebar-acciones").innerHTML = acciones + cambiarInterfaz;
  $("#inicio-acciones").innerHTML = botonIcono("buscar", "Buscar") + botonIcono("historial", "Historial") +
    botonIcono("atajos", "Atajos del teclado") + cambiarInterfaz;
  $("#nexo-modulos-nav").innerHTML = modulosNexo.map(m =>
    '<button type="button" class="nexo-icono" data-ruta="' + m.id + '" title="' + m.nombre +
      '" aria-label="' + m.nombre + '">' + iconoNexo(m.icono) + '</button>').join("");
  for (const [id, icono] of [["nexo-home", "inicio"], ["nexo-buscar", "buscar"], ["nexo-dialogo-cerrar", "cerrar"]]) {
    $("#" + id).innerHTML = iconoNexo(icono);
  }
  const portada = $("#nexo-portada");
  const mesa = $("#mesa");
  const barra = $("#inicio-barra");
  const portadaConsola = $("#inicio-consola");
  const trabajo = $("#nexo-trabajo");
  const lateral = $("#nexo-sidebar");
  const interfaces = {
    planos: "Planos",
    taller: "Taller 4K",
    consola: "Consola industrial",
  };
  const archivosPortada = {planos: "assets/portada/planos.html", taller: "assets/taller/index.html"};
  const actualizarVisor = prepararVisorPortada(modulosNexo, irA, matchMedia("(prefers-reduced-motion: reduce)"));
  let interfaz = leerLocalNexo("nexolineal.interfaz", "planos");
  if (!Object.hasOwn(interfaces, interfaz)) interfaz = "planos";

  function colocarInterfaz() {
    raiz.dataset.interfaz = interfaz;
    $("#estilo-consola").media = interfaz === "consola" ? "all" : "not all";
    $("#estilo-taller").media = interfaz === "taller" ? "all" : "not all";
    if (interfaz === "taller") {
      if (matchMedia("(max-width:760px)").matches) $("#nexo-dialogo").before(lateral);
      else mesa.prepend(lateral);
      $("#contenido-mesa").append(trabajo);
    } else {
      $("#nexo-dialogo").before(lateral);
      $("#nexo-anclaje-trabajo").after(trabajo);
    }
    if (archivosPortada[interfaz] && portada.getAttribute("src") !== archivosPortada[interfaz]) {
      portada.src = archivosPortada[interfaz];
    }
    for (const boton of $$("#nexo-modulos-nav button")) {
      const modulo = modulosNexo.find(m => m.id === boton.dataset.ruta);
      const clave = {basica: "calculadora"}[modulo.id] ?? modulo.id;
      boton.innerHTML = interfaz === "taller"
        ? '<img alt="" src="assets/taller/iconos/' + clave + '.svg">'
        : iconoNexo(modulo.icono);
    }
    actualizarMarco();
  }

  function actualizarMarco() {
    const inicio = raiz.dataset.pagina === "inicio";
    const consola = interfaz === "consola";
    portada.hidden = consola;
    barra.hidden = !consola;
    portadaConsola.hidden = !consola || !inicio;
    mesa.hidden = interfaz !== "taller" || inicio;
    actualizarVisor(consola && inicio);
  }

  function elegirInterfaz(id) {
    if (id === interfaz || !Object.hasOwn(interfaces, id)) return;
    interfaz = id;
    guardarLocalNexo("nexolineal.interfaz", interfaz);
    colocarInterfaz();
    if (raiz.dataset.pagina !== "inicio") {
      trabajo.querySelector("#nexo-modulo-titulo").focus({preventScroll: true});
      if (["raices", "errores", "graficador", "posicional"].includes(vistaActual)) {
        renderNumericos();
      }
    }
  }

  const selectorInterfaces = document.createElement("div");
  selectorInterfaces.id = "nexo-interfaces";
  selectorInterfaces.className = "nexo-selector-interfaces";
  selectorInterfaces.setAttribute("popover", "auto");
  selectorInterfaces.setAttribute("aria-label", "Cambiar de interfaz");
  document.body.append(selectorInterfaces);
  let anclaInterfaces;

  function abrirInterfaces(evento) {
    if (selectorInterfaces.matches(":popover-open")) {
      selectorInterfaces.hidePopover();
      return;
    }
    anclaInterfaces = evento?.currentTarget;
    if (!anclaInterfaces?.getBoundingClientRect) {
      anclaInterfaces = portada.contentDocument?.querySelector("#cambiar-interfaz, #interface") ??
        document.querySelector('[data-accion-nexo="interfaces"]');
    }
    const rect = anclaInterfaces.getBoundingClientRect();
    const marco = anclaInterfaces.ownerDocument === document ? {left:0,top:0} : portada.getBoundingClientRect();
    selectorInterfaces.innerHTML = Object.entries(interfaces).map(([id, nombre]) =>
      '<button type="button" data-interfaz-destino="' + id + '" aria-pressed="' + (id === interfaz) + '">' +
      '<span class="nexo-miniatura" aria-hidden="true"><iframe tabindex="-1" loading="lazy" title="Vista previa de ' + nombre +
      '" src="assets/interfaces/' + id + '.html"></iframe></span><span>' + nombre + '</span></button>').join("");
    const ancho = Math.min(320, innerWidth - 24);
    selectorInterfaces.style.width = ancho + "px";
    selectorInterfaces.style.left = Math.max(12, Math.min(rect.left + marco.left, innerWidth - ancho - 12)) + "px";
    selectorInterfaces.style.top = Math.max(12, Math.min(rect.bottom + marco.top + 8, innerHeight - 346)) + "px";
    selectorInterfaces.showPopover();
    anclaInterfaces.setAttribute("aria-expanded", "true");
    for (const boton of selectorInterfaces.querySelectorAll("[data-interfaz-destino]")) boton.onclick = () => {
      selectorInterfaces.hidePopover();
      elegirInterfaz(boton.dataset.interfazDestino);
    };
  }
  selectorInterfaces.addEventListener("toggle", () => {
    if (!selectorInterfaces.matches(":popover-open")) anclaInterfaces?.setAttribute("aria-expanded", "false");
  });

  function abrirAyuda() {
    abrirDialogo("ayuda", "Ayuda", "<p>Elegí un módulo para escribir los datos del ejercicio. " +
      "Usá Ctrl + K para buscar un método y Exportar a PDF para guardar el procedimiento.</p>" +
      (interfaz === "taller" ? "<p>Deslizá la portada para mostrar los módulos del taller.</p>" : ""));
  }

  portada.addEventListener("load", () =>
    portada.contentWindow.postMessage({tipo: "tema", tema: claro ? "claro" : "oscuro"}, location.origin));
  $("#nexo-toggle").onclick = cambiarTema;
  $("#inicio-marca").onclick = () => irA("inicio");
  colocarInterfaz();

  function rutaValida(ruta) {
    return Object.hasOwn(herramientasNexo, ruta) || modulosNexo.some(m => m.id === ruta);
  }

  addEventListener("message", evento => {
    if (evento.origin !== location.origin || evento.source !== portada.contentWindow) return;
    const datos = evento.data;
    if (datos?.tipo === "portada-ruta" && rutaValida(datos.ruta)) {
      irA(datos.ruta);
      if (interfaz === "taller" && datos.ejemplo === true) {
        document.dispatchEvent(new CustomEvent("nexo:ejemplo-taller", {detail: datos.ruta}));
      }
    }
    if (datos?.tipo === "portada-accion") {
      const accionesPortada = {interfaces: abrirInterfaces, buscar: abrirBusqueda, historial: abrirHistorial, atajos: abrirAtajos, ayuda: abrirAyuda};
      if (Object.hasOwn(accionesPortada, datos.accion)) accionesPortada[datos.accion]();
    }
    if (datos?.tipo === "portada-tema" && typeof datos.claro === "boolean" && claro !== datos.claro) {
      claro = datos.claro;
      guardarLocalNexo("nexolineal.preferencias", {...opciones, claro});
      aplicarTema();
    }
  });

  function aplicarTema() {
    raiz.dataset.tema = claro ? "claro" : "oscuro";
    $$('[data-accion-nexo="tema"]').forEach(boton => {
      boton.title = claro ? "Cambiar a modo oscuro" : "Cambiar a modo claro";
      boton.setAttribute("aria-label", boton.title);
      boton.innerHTML = iconoNexo(claro ? "luna" : "sol");
    });
    $("#nexo-toggle").setAttribute("aria-checked", String(!claro));
    $("#nexo-toggle").setAttribute("aria-label", claro ? "Tema claro" : "Tema oscuro");
    document.dispatchEvent(new Event("nexo:tema"));
  }

  function cambiarTema() {
    claro = !claro;
    aplicarTema();
    guardarLocalNexo("nexolineal.preferencias", {...opciones, claro});
    portada.contentWindow.postMessage({tipo: "tema", tema: claro ? "claro" : "oscuro"}, location.origin);
  }

  function abrirDialogo(tipo, titulo, html) {
    if (dialogo.open && tipo === "buscar" && dialogo.matches(":modal")) dialogo.close();
    dialogo.dataset.tipo = tipo;
    $("#nexo-dialogo-titulo").textContent = titulo;
    contenido.innerHTML = html;
    if (!dialogo.open) {
      if (tipo === "buscar") dialogo.show();
      else dialogo.showModal();
    }
  }

  function irA(ruta, tarjetasInicio = false) {
    const hash = ruta === "inicio" ? (tarjetasInicio ? "#modulos" : "") : "#" + ruta;
    if (location.hash !== hash) history.pushState(null, "", location.pathname + location.search + hash);
    mostrarRuta(ruta, tarjetasInicio);
  }

  let versionRuta = 0;

  function mostrarRuta(ruta, tarjetasInicio) {
    versionRuta++;
    const inicio = ruta === "inicio";
    const principal = rutaPrincipal(ruta);
    const modulo = modulosNexo.find(m => m.id === principal);
    const mostrar = ({numericos: "raices", iterativos: "sistemas", calculo: "basica"}[ruta] ?? ruta);
    raiz.dataset.pagina = ruta;
    actualizarMarco();
    $("#nexo-sidebar").hidden = inicio;
    $("#nexo-menu-movil").hidden = inicio;
    cerrarMenuMovil();
    $("#nexo-trabajo").hidden = inicio;
    $("#nexo-modulo-cabecera").hidden = inicio;
    $("#nexo-calculadora-tabs").hidden = principal !== "basica";
    $("#nexo-numericos-volver").hidden = ruta !== "iterativos";

    for (const boton of $$("#nexo-sidebar [data-ruta], .nexo-subnav [data-ruta]")) {
      const activa = boton.closest("#nexo-sidebar") ? principal : ruta === "numericos" ? "raices" : ruta === "calculo" ? "basica" : ruta;
      if (boton.dataset.ruta === activa) boton.setAttribute("aria-current", "page");
      else boton.removeAttribute("aria-current");
    }
    abrirVista(mostrar, !inicio && interfaz !== "taller");
    if (inicio) {
      if (tarjetasInicio) portada.contentWindow.postMessage({tipo: "modulos"}, location.origin);
      return;
    }
    $("#nexo-modulo-etiqueta").textContent = modulo.etiqueta;
    $("#nexo-modulo-titulo").textContent = modulo.titulo;
    $("#titulo-mesa").textContent = modulo.nombre;
    $("#contenido-mesa").scrollTop = 0;
    $("#nexo-modulo-titulo").focus({preventScroll: true});
  }

  async function cargarNumero(numero, editados, reemplazar = false) {
    const version = ++versionRuta;
    try {
      const e = (await leerBancoExamen())[numero - 1];
      if (version !== versionRuta) return;
      if (!e || e.numero !== numero) throw new Error("Sin coincidencias.");
      const ruta = rutasGuia[e.operacion];
      let sistema = e.sistema;
      if (sistema && editados) {
        await inicializarPython();
        if (version !== versionRuta) return;
        sistema = await ejecutarTema({accion: "formar_sistema", numero, campos: editados});
        if (version !== versionRuta) return;
      }
      if (dialogo.open) dialogo.close();
      if (reemplazar) {
        history.replaceState(null, "", "#" + ruta);
        mostrarRuta(ruta);
      } else irA(ruta);
      document.dispatchEvent(new CustomEvent("nexo:precargar", {detail: {e, datos: camposGuia(e, editados), sistema}}));
    } catch (error) {
      if (version === versionRuta) abrirDialogo("buscar-error", "Buscar en NexoLineal", "<p>" + escapeHtml(error.message) + "</p>");
    }
  }

  function rutaURL() {
    const id = location.hash.slice(1);
    const numero = numeroRutaExamen(id);
    if (numero) {
      void cargarNumero(numero, undefined, true);
      return;
    }
    mostrarRuta(rutaValida(id) ? id : "inicio", id === "modulos");
  }

  function nombreVista(ruta) {
    if (ruta === "examen") return "Ejercicios de práctica";
    return herramientasNexo[ruta]?.nombre ?? modulosNexo.find(m => m.id === ruta)?.nombre ?? "NexoLineal";
  }

  function iconoVista(ruta) {
    const herramientas = {
      basica: "basica", calculo: "calculo", graficador: "grafica-sistema", posicional: "base-numerica",
      conjuntos: "conjuntos", numericos: "raices", raices: "raices", errores: "medir", iterativos: "iterar",
    };
    return herramientas[ruta] ?? modulosNexo.find(m => m.id === ruta)?.icono ?? "historial";
  }

  async function abrirEjercicio(entrada) {
    dialogo.close();
    const numero = entrada.datos.numeroGuia ?? (entrada.vista === "examen" ? entrada.datos.numero : null);
    if (numero) {
      await cargarNumero(numero, entrada.datos.campos);
      return;
    }
    irA(entrada.vista);
    if (entrada.vista !== "conjuntos") {
      await inicializarPython();
      if (!pythonEstaListo()) return;
    }
    document.dispatchEvent(new CustomEvent("nexo:recuperar", {detail: entrada}));
  }

  function abrirHistorial() {
    const lista = leerEjerciciosNexo();
    abrirDialogo("historial", "Historial",
      '<p>Ejercicios guardados en este navegador.</p>' +
      (lista.length ? '<div class="nexo-resultados-locales">' + lista.map((e, i) =>
        '<button type="button" data-historial="' + i + '" data-icon="' + iconoVista(e.vista) + '"><strong>' + escapeHtml(e.titulo || nombreVista(e.vista)) +
          '</strong><small>' + escapeHtml(nombreVista(e.vista)) + ' · ' +
          escapeHtml(new Date(e.fecha).toLocaleString("es-NI", {dateStyle: "short", timeStyle: "short"})) +
          "</small></button>").join("") + "</div>" : "<p>Todavía no hay ejercicios resueltos.</p>"));
    $$("[data-historial]", contenido).forEach(boton => {
      boton.addEventListener("click", () => abrirEjercicio(lista[Number(boton.dataset.historial)]));
    });
  }

  const normalizar = texto => texto.toLowerCase().normalize("NFD").replace(/\p{Diacritic}/gu, "");
  const accesos = [
    ...modulosNexo.map(m => ({vista: m.id, texto: m.nombre, detalle: m.titulo, enlace: true})),
    ...Object.entries(herramientasNexo).map(([vista, h]) =>
      ({vista, texto: h.nombre, detalle: h.detalle ?? nombreVista(h.padre), enlace: true})),
  ];
  const teoremasLocales = [
    {vista: "transformaciones", texto: "Teorema del rango y la nulidad. dim(ker T) + dim(im T) = dim(dominio)."},
    {vista: "transformaciones", texto: "Una transformación lineal es inyectiva si y solo si su núcleo contiene únicamente el vector cero."},
    {vista: "conjuntos", texto: "Leyes de De Morgan. El complemento de la unión es la intersección de los complementos, y viceversa."},
    {vista: "raices", texto: "Teorema de Bolzano. Si f es continua en [a,b] y f(a) y f(b) tienen signos opuestos, existe una raíz en (a,b)."},
  ];

  async function leerTeoremas() {
    if (catalogoTeoremas) return catalogoTeoremas;
    buscandoTeoremas ??= (async () => {
      await inicializarPython();
      if (!pythonEstaListo()) throw new Error("No se pudo abrir el catálogo de teoremas.");
      const fuentes = [["sistemas", "sistemas"], ["vectores", "vectores"], ["matrices", "matrices"],
        ["determinantes", "matrices"], ["lu", "sistemas"]];
      const grupos = await Promise.all(fuentes.map(async ([modulo, vista]) =>
        (await ejecutarTema({accion: "teoremas", modulo})).map(texto => ({vista, texto}))));
      catalogoTeoremas = grupos.flat();
      return catalogoTeoremas;
    })().finally(() => { buscandoTeoremas = null; });
    return buscandoTeoremas;
  }

  function abrirBusqueda() {
    abrirDialogo("buscar", "Buscar en NexoLineal", '<input class="nexo-buscador" type="search" maxlength="100"' +
      ' aria-label="Buscar módulos y teoremas" placeholder="Módulo o teorema">' +
      '<div class="nexo-resultados-locales" aria-live="polite"></div>');
    const entrada = $(".nexo-buscador", contenido);
    const resultados = $(".nexo-resultados-locales", contenido);
    let version = 0;
    let coincidencias = [];
    const numeroPedido = () => {
      const clave = /^(?:(?:numero|ejercicio)\s+)?#?\s*(\d+)$/.exec(normalizar(entrada.value.trim()));
      return clave ? Number(clave[1]) : null;
    };
    entrada.addEventListener("keydown", evento => {
      const numero = numeroPedido();
      if (evento.key !== "Enter" || numero === null) return;
      evento.preventDefault();
      evento.stopPropagation();
      if (numero >= 1 && numero <= 131) void cargarNumero(numero);
      else resultados.textContent = "Sin coincidencias.";
    });
    entrada.focus();
    resultados.addEventListener("click", evento => {
      const boton = evento.target.closest("[data-resultado-busqueda]");
      if (!boton) return;
      const ficha = coincidencias[Number(boton.dataset.resultadoBusqueda)];
      if (ficha.enlace) { dialogo.close(); irA(ficha.vista); return; }
      abrirDialogo("teorema", nombreVista(ficha.vista), "<p>" + escapeHtml(ficha.texto) + "</p>" +
        '<button class="nexo-enlace" type="button" id="nexo-ir-teorema" data-icon="siguiente">Abrir módulo</button>');
      const abrir = $("#nexo-ir-teorema");
      abrir.onclick = () => { dialogo.close(); irA(ficha.vista); };
      abrir.focus();
    });
    entrada.addEventListener("input", async () => {
      const actual = ++version;
      const texto = normalizar(entrada.value.trim());
      const consulta = texto.split(/\s+/).filter(Boolean);
      const sigue = () => actual === version && resultados.isConnected && dialogo.open;
      if (!consulta.length || numeroPedido() !== null) {
        coincidencias = [];
        resultados.replaceChildren();
        return;
      }
      const coincide = ({vista, texto, detalle = ""}) => {
        const ficha = normalizar(nombreVista(vista) + " " + texto + " " + detalle);
        return consulta.every(palabra => ficha.includes(palabra));
      };
      function mostrar(catalogo, estado) {
        coincidencias = catalogo.filter(coincide).slice(0, 12);
        resultados.innerHTML = coincidencias.map(({vista, texto, detalle}, i) =>
          '<button type="button" data-resultado-busqueda="' + i + '" data-icon="' + iconoVista(vista) + '"><strong>' + escapeHtml(texto) +
          "</strong><small>" + escapeHtml(detalle ?? nombreVista(vista)) + "</small></button>").join("") +
          (estado ? "<p>" + escapeHtml(estado) + "</p>" : "");
      }
      const locales = [...accesos, ...teoremasLocales];
      mostrar(locales, locales.some(coincide) ? "" : "Buscando…");
      try {
        const teoremas = await leerTeoremas();
        if (actual !== version || !resultados.isConnected || !dialogo.open) return;
        // Conserva el resultado enfocado si se amplía la lista mientras se navega con el teclado.
        const foco = document.activeElement.dataset.resultadoBusqueda;
        const catalogo = locales.concat(teoremas);
        mostrar(catalogo, catalogo.some(coincide) ? "" : "Sin coincidencias.");
        if (foco !== undefined) resultados.querySelector('[data-resultado-busqueda="' + foco + '"]')?.focus();
      } catch (error) {
        if (actual === version && resultados.isConnected && dialogo.open && !coincidencias.length) {
          resultados.textContent = error.message;
        }
      }
    });
  }

  document.addEventListener("pointerdown", evento => {
    if (dialogo.open && dialogo.dataset.tipo === "buscar" && !dialogo.contains(evento.target) &&
        !evento.target.closest('#nexo-buscar, [data-accion-nexo="buscar"]')) dialogo.close();
  }, true);
  dialogo.addEventListener("keydown", evento => {
    if (dialogo.dataset.tipo !== "buscar") return;
    const opciones = [...dialogo.querySelectorAll("[data-resultado-busqueda]")];
    if (!opciones.length) return;
    const indice = opciones.indexOf(document.activeElement);
    if (["ArrowDown", "ArrowUp"].includes(evento.key)) {
      evento.preventDefault();
      const paso = evento.key === "ArrowDown" ? 1 : -1;
      opciones[(indice < 0 ? (paso > 0 ? 0 : opciones.length - 1) : (indice + paso + opciones.length) % opciones.length)].focus();
    } else if (evento.key === "Enter" && indice < 0) {
      evento.preventDefault();
      opciones[0].click();
    }
  });

  function inicializarConjuntos() {
    const form = $("#conjuntos-form");
    const campos = form.elements;
    const salida = $("#conjuntos-resultado");
    const cantidades = $("#conjuntos-cantidades");
    const error = $("#conjuntos-error");
    const claves = ["U","A","B","C","AB","AC","BC","ABC"];
    let revision = 0;
    cantidades.innerHTML = claves.map(k => `<label class="alg-campo" data-conteo="${k}">${k === "U" ? "Total" : "|" + k.split("").join(" ∩ ") + "|"}<input class="input-nexo" name="${k}" type="number" min="0" step="1" placeholder="Desconocido"></label>`).join("");
    function actualizar() {
      revision++;
      const conteo = campos.modo.value === "cantidades";
      $("#conjuntos-elementos").hidden = conteo;
      cantidades.hidden = !conteo;
      $("#conjuntos-tres").hidden = !conteo;
      for (const label of cantidades.children) {
        label.hidden = label.dataset.conteo.includes("C") && !campos.tres.checked;
        label.querySelector("input").disabled = !conteo || label.hidden;
      }
      salida.hidden = true;
      error.textContent = "";
    }
    $("#conjuntos-limpiar").onclick = () => {
      for (const campo of [campos.definiciones, campos.expresion, ...claves.map(k => campos[k])]) campo.value = "";
      salida.replaceChildren();
      actualizar();
      instalarAyudasResultado(salida);
      (campos.modo.value === "cantidades" ? campos.U : campos.definiciones).focus();
    };
    form.addEventListener("input", actualizar);
    $("#conjuntos-ejemplo").onclick = () => {
      Object.assign(campos.definiciones,{value:"A = {1,2,3}\nB = {2,3,4}"});
      campos.expresion.value = "A ∪ B";
      for (const [k,v] of Object.entries({U:40,A:24,B:19,AB:8})) campos[k].value = v;
      actualizar();
    };
    form.addEventListener("submit", async evento => {
      evento.preventDefault();
      const datos = {...Object.fromEntries(new FormData(form)),tres:campos.tres.checked,accion:"conjuntos"};
      const actual = revision;
      error.textContent = "";
      form.querySelector("button[type=submit]").disabled = true;
      try {
        const r = await ejecutarTema(datos);
        if (actual !== revision) return;
        const inclusion = "Suma las cardinalidades individuales, resta las intersecciones por pares y, con tres conjuntos, vuelve a sumar la intersección triple. Si faltan datos, se resuelven los límites compatibles con cantidades enteras no negativas.";
        const explicar = k => datos.modo !== "cantidades"
          ? k === "Cardinalidad" ? "Cuenta los elementos distintos del conjunto obtenido. Un intervalo no degenerado tiene infinitos elementos." :
            "Evalúa paréntesis e intersecciones primero. La unión reúne elementos sin repetir; la diferencia elimina los del segundo conjunto, la simétrica conserva los de uno solo y el complemento se toma respecto de U."
          : k === "Ninguno" ? "Resta la cardinalidad de la unión al total del universo. " + inclusion
          : k === "Unión" ? inclusion
          : k === "Exactamente uno" ? "Suma las regiones que pertenecen a un solo conjunto, excluyendo todas las intersecciones. " + inclusion
          : "Parte de la intersección indicada y resta las regiones que pertenecen también a otros conjuntos. Las regiones resultantes son disjuntas. " + inclusion;
        salida.innerHTML = "<h2>Solución</h2>" + r.filas.map(([k,v]) => '<p data-sis-help="'+escapeHtml(explicar(k))+'" tabindex="0"><strong>'+escapeHtml(k)+'</strong> '+(r.latex ? "$"+escapeHtml(v)+"$" : escapeHtml(v))+'</p>').join("") + "<p>"+escapeHtml(r.nota)+"</p>";
        if (r.procedimiento?.length) {
          salida.innerHTML += "<h3>Procedimiento</h3>" +
            r.procedimiento.map(f => '<p data-sis-help="' + escapeHtml(inclusion) + '" tabindex="0">$$' + escapeHtml(f) + "$$</p>").join("");
        }
        if (r.regiones.length) {
          const tres = r.nombres.length === 3;
          const centros = tres ? [[100,83],[180,83],[140,148]] : [[100,90],[180,90]];
          const puntos = tres ? [[18,200],[61,65],[221,65],[140,185],[140,47],[96,132],[184,132],[140,105]] :
            [[22,164],[70,91],[211,91],[140,91]];
          const grupos = tres ? [[],[0],[1],[2],[0,1],[0,2],[1,2],[0,1,2]] : [[],[0],[1],[0,1]];
          const contorno = ([x,y], color) => `<circle cx="${x}" cy="${y}" r="68" fill="${color}"/>`;
          const zonas = (r.resaltadas || []).map(i => {
            const grupo = grupos[i];
            const clips = grupo.map(j => `<clipPath id="venn-${i}-${j}">${contorno(centros[j],"white")}</clipPath>`).join("");
            const abiertos = grupo.map(j => `<g clip-path="url(#venn-${i}-${j})">`).join("");
            const fuera = centros.filter((_, j) => !grupo.includes(j)).map(c => contorno(c,"black")).join("");
            return `<defs>${clips}<mask id="venn-fuera-${i}"><rect width="280" height="230" fill="white"/>${fuera}</mask></defs>` +
              abiertos + `<rect width="280" height="230" fill="#2563eb" fill-opacity=".3" mask="url(#venn-fuera-${i})"/>` + "</g>".repeat(grupo.length);
          }).join("");
          salida.innerHTML += '<svg viewBox="0 0 280 230" width="320" style="max-width:100%" role="img" aria-label="Diagrama de Venn">'+zonas+
            centros.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="68" fill="none" stroke="currentColor"/><text x="${x-3}" y="${i===2?229:y-72}" fill="currentColor">${escapeHtml(r.nombres[i])}</text>`).join("")+
            puntos.map(([x,y],i)=>`<text x="${x}" y="${y}" fill="currentColor" text-anchor="middle">${escapeHtml(r.regiones[i])}</text>`).join("")+"</svg>";
        }
        if (r.intervalos?.length) {
          const min = Math.min(...r.intervalos.map(i=>i[0])), max = Math.max(...r.intervalos.map(i=>i[1]));
          const pos = v=>24+252*(v-min)/(max-min);
          salida.innerHTML += '<svg viewBox="0 0 300 55" role="img" aria-label="Intervalos en la recta numérica"><path d="M5 25H295" stroke="currentColor"/>'+
            r.intervalos.map(([a,b,ai,bi])=>`<path d="M${pos(a)} 25H${pos(b)}" stroke="#528df0" stroke-width="4"/>`+
              [[a,ai],[b,bi]].map(([v,abierto])=>`<circle cx="${pos(v)}" cy="25" r="4" fill="${abierto?"white":"#2563eb"}" stroke="#2563eb"/><text x="${pos(v)}" y="48" text-anchor="middle" fill="currentColor">${v}</text>`).join("")).join("")+"</svg>";
        }
        renderMath(salida);
        salida.querySelectorAll("svg").forEach(svg => {
          svg.dataset.sisHelp = "Cada región representa elementos que cumplen la misma pertenencia a los conjuntos. El diagrama se construye con las regiones calculadas; en intervalos, un extremo abierto se excluye y uno cerrado se incluye.";
        });
        instalarAyudasResultado(salida);
        salida.hidden = false;
        agregarPDF(salida,"Conjuntos",datos.modo === "cantidades" ? claves.filter(k=>datos[k]).map(k=>k+"="+datos[k]).join(", ") : datos.definiciones+" · "+datos.expresion,"NexoLineal_Conjuntos.pdf");
        registrarEjercicio("conjuntos",datos,datos.modo === "elementos" ? datos.expresion : "Cardinalidades");
      } catch (e) {if (actual === revision) {error.textContent=e.message; const k=e.message.split(" ")[0]; campos[k]?.focus?.();}}
      finally {form.querySelector("button[type=submit]").disabled=false;}
    });
    document.addEventListener("nexo:recuperar", ({detail}) => {
      if (detail.vista !== "conjuntos") return;
      let d = detail.datos;
      if (d.op) d = {modo:"elementos", definiciones:"A = {"+d.a+"}\nB = {"+d.b+"}",expresion:"A "+({union:"∪",diferencia:"−",simetrica:"△",interseccion:"∩"}[d.op])+" B"};
      form.reset();
      for (const [k,v] of Object.entries(d)) {
        if (k==="tres") campos.tres.checked=Boolean(v);
        else if (campos.namedItem(k)) campos.namedItem(k).value=v;
      }
      actualizar();
      form.requestSubmit();
    });
    actualizar();
  }

  for (const boton of $$("[data-ruta]")) boton.onclick = () => irA(boton.dataset.ruta);
  const accionesNexo = {tema: cambiarTema, buscar: abrirBusqueda, historial: abrirHistorial,
    atajos: abrirAtajos, interfaces: abrirInterfaces, ayuda: abrirAyuda};
  for (const boton of $$("[data-accion-nexo]")) boton.onclick = accionesNexo[boton.dataset.accionNexo];
  $("#nexo-home").onclick = () => {
    irA("inicio", interfaz !== "taller");
    if (interfaz === "taller") portada.contentWindow.postMessage({tipo: "inicio"}, location.origin);
  };
  $("#nexo-logo").onclick = () => irA("inicio", true);
  $("#nexo-buscar").onclick = abrirBusqueda;
  $("#nexo-dialogo-cerrar").onclick = () => dialogo.close();
  dialogo.addEventListener("close", () => {
    if (!dialogo.open) contenido.replaceChildren();
  });
  addEventListener("popstate", rutaURL);
  function estaDisponible(control) {
    return control.getClientRects().length > 0 && !control.matches(":disabled, [aria-disabled=true]") &&
      !control.closest("[inert], [aria-hidden=true]");
  }

  const vistaTrabajo = $("#nexo-trabajo");
  function buscarControl(selector) {
    return [...vistaTrabajo.querySelectorAll(selector)].find(estaDisponible);
  }
  function activarControl(selector) {
    const control = buscarControl(selector);
    if (!control) return false;
    control.click();
    return true;
  }

  function enfocarEntrada() {
    const entrada = buscarControl("[data-vista] :is(textarea, input:not([type]), input[type=text], input[type=number])" +
      ":not([readonly], [tabindex='-1'])");
    if (!entrada) return false;
    entrada.focus();
    return true;
  }

  function cargarEjemplo() {
    const selector = buscarControl("#num-ejemplo");
    if (selector) {
      const ejemplo = [...selector.options].find(opcion => opcion.value && !opcion.disabled);
      if (!ejemplo) return false;
      selector.value = ejemplo.value;
      selector.dispatchEvent(new Event("change", {bubbles: true}));
      return true;
    }
    const ayuda = buscarControl("#basica-form details:has([data-calculo-ejemplo])");
    if (ayuda) ayuda.open = true;
    return activarControl("#btn-ejemplo-sistema, #conjuntos-ejemplo, [data-ejemplo], " +
      "[data-num-grafica], #num-decimal-ejemplo, [data-calculo-ejemplo]");
  }

  function cambiarPestana(direccion) {
    const grupos = [...vistaTrabajo.querySelectorAll('[role=tablist]')].filter(estaDisponible);
    const grupo = document.activeElement.closest('[role=tablist]') ?? grupos[0];
    if (!grupo || !grupos.includes(grupo)) return false;
    const pestanas = [...grupo.querySelectorAll('[role=tab]')].filter(estaDisponible);
    if (pestanas.length < 2) return false;
    const actual = pestanas.findIndex(tab => tab.getAttribute("aria-selected") === "true");
    const destino = pestanas[(Math.max(actual, 0) + direccion + pestanas.length) % pestanas.length];
    destino.click();
    if (destino.isConnected) destino.focus();
    return true;
  }

  const conAlt = (tecla, code, accion, ejecutar) => ({
    teclas: "Alt + Mayús + " + tecla,
    coincide: e => e.altKey && e.shiftKey && !e.metaKey && !e.ctrlKey && e.code === code,
    accion, ejecutar,
  });
  const conControl = (tecla, accion, ejecutar) => ({
    teclas: "Ctrl / ⌘ + " + tecla,
    coincide: e => (e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === tecla.toLowerCase(),
    accion, ejecutar,
  });
  const esTecla = (e, tecla) => !e.altKey && !e.shiftKey && !e.metaKey && !e.ctrlKey && e.key === tecla;
  const resolver = '#btn-resolver-sistema, #basica-calcular, #num-calcular, [data-algebra] button[type=submit], #conjuntos-form button[type=submit]';
  const gruposAtajos = [
    ["Navegación", [
      conControl("K", "Buscar ejercicios, módulos y teoremas", abrirBusqueda),
      conAlt("N", "KeyN", "Ir a la portada", () => irA("inicio")),
      conAlt("O", "KeyO", "Mostrar la lista de módulos", () => irA("inicio", true)),
      ...modulosNexo.map((modulo, i) => ({
        teclas: String(i + 1), coincide: e => esTecla(e, String(i + 1)), accion: modulo.nombre,
        ejecutar: () => irA(modulo.id), soloFueraDeCampos: true,
      })),
      conAlt("R", "KeyR", "Raíces", () => irA("raices")),
      conAlt("E", "KeyE", "Errores", () => irA("errores")),
      conAlt("G", "KeyG", "Graficadora", () => irA("graficador")),
      conAlt("C", "KeyC", "Conjuntos", () => irA("conjuntos")),
      conAlt("S", "KeyS", "Sistemas iterativos", () => irA("iterativos")),
    ]],
    ["Ejercicios y resultados", [
      conAlt("I", "KeyI", "Enfocar la entrada del ejercicio", enfocarEntrada),
      conControl("Enter", "Resolver el ejercicio", () => activarControl(resolver)),
      conAlt("J", "KeyJ", "Cargar un ejemplo", cargarEjemplo),
      conAlt("L", "KeyL", "Resolver otro ejercicio", () => activarControl("#btn-otro-sistema, #iter-otro, [data-otro]")),
      conAlt("P", "KeyP", "Exportar el resultado a PDF", () => activarControl("#sistema-exportar, #iter-pdf, [data-pdf], [data-descargar-panel]")),
      conAlt("←", "ArrowLeft", "Pestaña anterior de resultados", () => cambiarPestana(-1)),
      conAlt("→", "ArrowRight", "Pestaña siguiente de resultados", () => cambiarPestana(1)),
    ]],
    ["Portada y ayuda", [
      conAlt("H", "KeyH", "Abrir el historial", abrirHistorial),
      conAlt("U", "KeyU", "Ver estos atajos", () => dialogo.open && dialogo.dataset.tipo === "atajos" ? dialogo.close() : abrirAtajos()),
      {teclas: "Alt + T", coincide: e => e.altKey && !e.shiftKey && !e.metaKey && !e.ctrlKey && e.code === "KeyT",
        accion: "Cambiar el tema", ejecutar: cambiarTema},
      {teclas: "Esc", accion: "Cerrar el panel activo"},
    ]],
  ];

  function abrirAtajos() {
    abrirDialogo("atajos", "Atajos del teclado", gruposAtajos.map(([nombre, atajos]) =>
      '<section class="nexo-grupo-atajos"><h3>' + nombre + '</h3><dl class="nexo-atajos">' +
      atajos.map(({teclas, accion}) => "<dt>" + accion + "</dt><dd><kbd>" + teclas + "</kbd></dd>").join("") +
      '</dl></section>').join(""));
  }

  const atajosTeclado = gruposAtajos.flatMap(([, atajos]) => atajos).filter(atajo => atajo.coincide);
  addEventListener("keydown", evento => {
    if (evento.defaultPrevented || evento.repeat || evento.isComposing || document.querySelector(".swal2-container:not(.swal2-top-end):has(.swal2-modal)")) return;
    if (esTecla(evento, "Escape")) {
      if (dialogo.open) dialogo.close();
      else return;
      evento.preventDefault();
      return;
    }
    const atajo = atajosTeclado.find(a => a.coincide(evento));
    if (!atajo) return;
    if (dialogo.open && atajo.ejecutar !== abrirBusqueda && atajo.teclas !== "Alt + Mayús + U") return;
    const editable = evento.target.closest?.("input, textarea, select, [contenteditable], [role=combobox]");
    if (atajo.soloFueraDeCampos && editable) return;
    if (atajo.ejecutar() !== false) evento.preventDefault();
  });
  inicializarConjuntos();
  aplicarTema();
  addEventListener("DOMContentLoaded", rutaURL);
})();
