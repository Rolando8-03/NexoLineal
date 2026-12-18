// Ilustraciones de portada. Los gráficos de ejercicios se generan en el motor Python.
function prepararVisorPortada(modulos, abrirModulo, reducirMovimiento) {
  const grafica = document.querySelector("#visor-grafica");
  const abrir = document.querySelector("#visor-abrir");
  const potencia = document.querySelector("#visor-encendido");
  const modo = document.querySelector("#visor-modo");
  const auto = document.querySelector("#visor-auto");
  const teclas = [];
  let indice = 0;
  let visible = true;
  let intervalo;
  let encendido = true;
  let automatico = false;

  const trazo = (d, clase = "") => '<path class="visor-trazo ' + clase + '" pathLength="1" d="' + d + '"/>';
  const texto = (x, y, valor, clase = "") => '<text class="' + clase + '" x="' + x + '" y="' + y + '">' + valor + '</text>';
  const punto = (x, y) => '<circle class="visor-punto" cx="' + x + '" cy="' + y + '" r="5.3"/>';
  const ejes = trazo("M29 308H389m-10-5 10 5-10 5M103 397V94m-5 10 5-10 5 10", "visor-ejes") +
    texto(397, 313, "x") + texto(116, 99, "y");
  const leyenda = (y, valor, naranja = false) => '<path class="visor-leyenda ' + (naranja ? "visor-naranja" : "") +
    '" d="M30 ' + y + 'h30"/>' + texto(70, y + 5, valor);
  const ilustraciones = [
    {
      descripcion: "Vista previa: las rectas y = x − 1 e y = 3 − x se intersectan en (2, 1).",
      contenido: leyenda(25, "y = x − 1") + leyenda(45, "y = 3 − x", true) + ejes +
        trazo("M57 410 350 117", "visor-serie") + trazo("M71 108 357 394", "visor-serie visor-naranja") +
        punto(215, 252) + trazo("M226 246l18-13h16", "visor-guia") + texto(267, 239, "(2, 1)", "visor-nota"),
    },
    {
      descripcion: "Vista previa: suma de dos vectores en el plano mediante el paralelogramo.",
      contenido: leyenda(25, "u = (2, 1)") + leyenda(45, "v = (1, 2)", true) + ejes +
        trazo("M103 308 215 252m-14 1 14-1-9 11", "visor-serie") +
        trazo("M103 308 159 196m-11 9 11-9-2 14", "visor-serie visor-naranja") +
        trazo("M215 252 271 140 159 196", "visor-guia visor-discontinua") +
        trazo("M103 308 271 140m-14 5 14-5-5 14", "visor-serie visor-cian") + texto(282, 139, "u + v") +
        texto(219, 271, "u") + texto(144, 183, "v"),
    },
    {
      descripcion: "Vista previa: producto de una matriz de dos por dos por un vector de dos componentes.",
      contenido: leyenda(25, "Producto matriz–vector") +
        trazo("M68 164H51v94h17m75-94h17v94h-17m67-94h-13v94h13m35-94h13v94h-13m65-94h-13v94h13m41-94h13v94h-13", "visor-serie") +
        [[76,195,"2"],[121,195,"1"],[76,239,"1"],[121,239,"3"],[220,195,"2"],[220,239,"1"],[175,218,"·"],[273,218,"="],
          [323,195,"5"],[323,239,"5"]].map(([x,y,v]) => texto(x,y,v,"visor-matriz")).join("") +
        texto(84, 293, "A") + texto(219, 293, "v") + texto(318, 293, "Av", "visor-cian-texto"),
    },
    {
      descripcion: "Vista previa: la cizalla T(x, y) = (x + y, y) transforma un cuadrado en un paralelogramo.",
      contenido: leyenda(25, "T(x, y) = (x + y, y)", true) + ejes +
        trazo("M103 308H215V196H103Z", "visor-serie") + trazo("M103 308H215L327 196H215Z", "visor-serie visor-naranja") +
        punto(327, 196) + texto(269, 180, "T(2, 2)"),
    },
    {
      descripcion: "Vista previa: integral de x elevado al cuadrado entre 0 y 2, igual a ocho tercios.",
      contenido: leyenda(25, "f(x) = x²") + leyenda(45, "Área en [0, 2] = 8/3", true) + ejes +
        '<path class="visor-area" d="M103 308Q159 308 215 196V308Z"/>' +
        trazo("M47 280Q159 392 271 56", "visor-serie") +
        trazo("M215 308V196", "visor-serie visor-naranja") + texto(211, 331, "2"),
    },
    {
      descripcion: "Vista previa: desde x₀ = 2, la tangente de x² − 2 corta el eje en x₁ = 1.5.",
      contenido: leyenda(25, "f(x) = x² − 2") + leyenda(45, "Newton-Raphson", true) + ejes +
        trazo("M47 336Q159 448 271 112", "visor-serie") +
        trazo("M131 420L283 116", "visor-serie visor-naranja") +
        trazo("M215 252v56", "visor-guia visor-discontinua") + punto(215, 252) + punto(187, 308) +
        texto(174, 335, "x₁") + texto(217, 335, "x₀"),
    },
  ];

  function seleccionar(n, volverADibujar = false) {
    const nuevo = (n + modulos.length) % modulos.length;
    if (nuevo === indice && !volverADibujar && grafica.hasChildNodes()) return;
    indice = nuevo;
    const dibujo = ilustraciones[indice];
    grafica.innerHTML = dibujo.contenido;
    abrir.setAttribute("aria-label", "Abrir " + modulos[indice].nombre);
    abrir.title = dibujo.descripcion;
    teclas.forEach((tecla, i) => tecla.setAttribute("aria-pressed", String(i === indice)));
    modo.style.setProperty("--giro", (indice * 45 - 36) + "deg");
  }

  function programar() {
    clearInterval(intervalo);
    if (visible && automatico && encendido && !document.hidden && !reducirMovimiento.matches) {
      intervalo = setInterval(() => seleccionar(indice + 1), 4600);
    }
  }

  const rotulos = [
    ["Sistemas<br>lineales", "Sistemas"], ["Vectores<br>en el espacio", "Vectores"], ["Matrices", "Matrices"],
    ["Transfor&shy;maciones<br>lineales", "Transf."], ["Calculadora", "Cálculo"], ["Métodos<br>numéricos", "Métodos"],
  ];
  modulos.forEach((modulo, i) => {
    const boton = document.createElement("button");
    boton.type = "button";
    boton.className = "visor-tecla";
    boton.setAttribute("aria-label", modulo.nombre);
    boton.innerHTML = '<span aria-hidden="true">0' + (i + 1) + '</span>' +
      '<strong class="visor-rotulo-completo" aria-hidden="true">' + rotulos[i][0] + '</strong>' +
      '<strong class="visor-rotulo-breve" aria-hidden="true">' + rotulos[i][1] + '</strong>';
    boton.addEventListener("pointerenter", evento => {
      if (evento.pointerType === "mouse") seleccionar(i);
    });
    boton.addEventListener("focus", () => seleccionar(i));
    boton.addEventListener("click", () => abrirModulo(modulo.id));
    document.querySelector(i < 3 ? "#visor-teclas-izquierda" : "#visor-teclas-derecha").append(boton);
    teclas.push(boton);
  });
  abrir.addEventListener("click", () => abrirModulo(modulos[indice].id));
  modo.addEventListener("click", () => {
    seleccionar(indice + 1);
    programar();
  });
  potencia.addEventListener("click", () => {
    encendido = !encendido;
    potencia.setAttribute("aria-pressed", String(encendido));
    grafica.classList.toggle("visor-pausado", !encendido);
    if (encendido) seleccionar(indice, true);
    programar();
  });
  auto.addEventListener("click", () => {
    automatico = !automatico;
    auto.setAttribute("aria-pressed", String(automatico));
    programar();
  });
  document.addEventListener("visibilitychange", programar);
  reducirMovimiento.addEventListener("change", programar);
  seleccionar(0);
  return mostrar => {
    visible = mostrar;
    programar();
  };
}
