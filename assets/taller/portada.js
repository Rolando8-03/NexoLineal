(() => {
  const buscar = id => document.getElementById(id);
  const tramo = buscar("inicio");
  const escena = buscar("portada-taller");
  const dibujo = buscar("workbench");
  const intro = escena.querySelector(".intro");
  const catalogo = buscar("catalogo-modulos");
  const lista = buscar("lista-modulos");
  const reducir = matchMedia("(prefers-reduced-motion: reduce)");
  const destinos = {calculadora: "basica", numericos: "raices"};
  let reposo, destino, catalogoActivo;

  function enviar(tipo, datos = {}) {
    if (parent !== window) parent.postMessage({tipo, ...datos}, location.origin);
  }

  function simbolo(id) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    const use = document.createElementNS(svg.namespaceURI, "use");
    use.setAttribute("href", "#" + id);
    svg.append(use);
    return svg;
  }

  for (const [id, modulo] of Object.entries(MODULOS)) {
    const item = document.createElement("li");
    const enlace = document.createElement("a");
    enlace.className = "fila-modulo";
    enlace.href = "../../index.html#" + (destinos[id] ?? id);
    enlace.target = "_parent";
    const etiqueta = document.createElement("span");
    const nombre = document.createElement("strong");
    const resumen = document.createElement("small");
    nombre.textContent = modulo.nombre;
    resumen.textContent = modulo.resumen;
    etiqueta.append(nombre, resumen);
    enlace.append(crearIconoNexo(ICONOS_MODULOS[modulo.icono]), etiqueta, simbolo("i-arrow"));
    enlace.onclick = evento => {
      if (parent === window || evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.altKey) return;
      evento.preventDefault();
      enviar("portada-ruta", {ruta: destinos[id] ?? id});
    };
    item.append(enlace);
    lista.append(item);
  }

  function medir() {
    dibujo.style.transform = "";
    escena.classList.remove("en-catalogo");
    reposo = dibujo.getBoundingClientRect();
    escena.classList.add("en-catalogo");
    destino = dibujo.getBoundingClientRect();
    if (!reducir.matches) escena.classList.remove("en-catalogo");
    actualizar();
  }

  function actualizar() {
    const p = Number(tramo.style.getPropertyValue("--sc-p")) || 0;
    const abierto = reducir.matches || p >= .76;
    const avance = Math.min(1, p / .82);
    const suave = avance * avance * (3 - 2 * avance);
    const centroX = rect => rect.left + rect.width / 2;
    const centroY = rect => rect.top + rect.height / 2;
    if (!reducir.matches && reposo?.width && destino?.width) {
      // El SVG mantiene su proporción tanto en el origen como en el destino.
      const vista = dibujo.viewBox.baseVal;
      const escala = rect => Math.min(rect.width / vista.width, rect.height / vista.height);
      const factor = 1 + (escala(destino) / escala(reposo) - 1) * suave;
      dibujo.style.transform = "translate(" + ((centroX(destino) - centroX(reposo)) * suave) +
        "px," + ((centroY(destino) - centroY(reposo)) * suave) + "px) scale(" + factor + ")";
    }
    escena.style.setProperty("--intro-visible", reducir.matches ? 1 : Math.max(0, 1 - p / .38));
    escena.style.setProperty("--catalogo-visible", reducir.matches ? 1 : Math.min(1, Math.max(0, (p - .5) / .36)));
    intro.inert = !reducir.matches && p > .35;
    catalogo.inert = !abierto;
    if (catalogoActivo !== abierto) {
      catalogoActivo = abierto;
      document.dispatchEvent(new CustomEvent("nexo:catalogo", {detail: {abierto, animar: false}}));
    }
  }

  function irACatalogo() {
    if (!reducir.matches) window.scrollTo({top: tramo.offsetHeight - innerHeight, behavior: "instant"});
    actualizar();
    requestAnimationFrame(() => buscar("titulo-modulos").focus({preventScroll: true}));
  }

  catalogo.hidden = false;
  ScrollCraft.mount(document.body);
  new MutationObserver(actualizar).observe(tramo, {attributes: true, attributeFilter: ["style"]});
  addEventListener("resize", medir);
  reducir.addEventListener("change", medir);
  medir();

  function tema(claro) {
    document.documentElement.classList.toggle("light", claro);
    buscar("theme").setAttribute("aria-pressed", String(claro));
    buscar("theme").querySelector("use").setAttribute("href", claro ? "#i-moon" : "#i-sun");
  }
  try { tema(JSON.parse(localStorage.getItem("nexolineal.preferencias"))?.claro === true); }
  catch { tema(false); }
  buscar("theme").onclick = () => {
    const claro = !document.documentElement.classList.contains("light");
    tema(claro);
    enviar("portada-tema", {claro});
  };

  for (const [id, accion] of Object.entries({find: "buscar", history: "historial", help: "ayuda", interface: "interfaces"})) {
    buscar(id).onclick = () => enviar("portada-accion", {accion});
  }
  buscar("open-example").onclick = evento => {
    const id = evento.currentTarget.dataset.open;
    enviar("portada-ruta", {ruta: destinos[id] ?? id, ejemplo: true});
  };
  document.querySelector(".skip").onclick = evento => {
    evento.preventDefault();
    irACatalogo();
  };
  addEventListener("keydown", evento => {
    if ((evento.ctrlKey || evento.metaKey) && evento.key.toLowerCase() === "k") {
      evento.preventDefault();
      enviar("portada-accion", {accion: "buscar"});
    }
    if (evento.key === "ArrowDown" && !evento.target.closest("button,a,input") && !catalogoActivo) {
      evento.preventDefault();
      window.scrollBy({top: innerHeight * .26, behavior: "smooth"});
    }
  });
  addEventListener("message", evento => {
    if (evento.origin !== location.origin || evento.source !== parent) return;
    if (evento.data?.tipo === "tema") tema(evento.data.tema === "claro");
    if (evento.data?.tipo === "modulos") irACatalogo();
    if (evento.data?.tipo === "inicio") window.scrollTo({top: 0, behavior: "instant"});
  });
})();
