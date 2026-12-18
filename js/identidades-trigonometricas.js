const nombres = ["sin", "cos", "cot", "csc", "sec", "tan"];
const vertices = [[32, 19], [68, 19], [86, 50], [68, 81], [32, 81], [14, 50]];
const centro = [50, 50];
const opuestos = [[0, 3], [1, 4], [2, 5]];
const horizontales = [[0, 1], [5, 2], [4, 3]];
const triangulos = [[0, 1], [5, 4], [2, 3]];

const SEN = 1, COS = 2;
const dominio = [0, 0, SEN, SEN, COS, COS];
// En un cociente también se excluyen los ceros de la función del denominador.
const denominador = [SEN, COS, SEN | COS, SEN, COS, SEN | COS];
const siguiente = (i, sentido) => (i + sentido + 6) % 6;
const funcion = (i, argumento = "\\theta") => "\\" + nombres[i] + " " + argumento;
const cuadrado = i => "\\" + nombres[i] + "^2\\theta";
const fraccion = (a, b) => "\\frac{" + a + "}{" + b + "}";
const igualdad = (izquierda, derecha, dominio = 0, sentido = "") => ({
  latex: izquierda + "=" + derecha, dominio, sentido,
});

const instrucciones = {
  cocientes: "Tocá un vértice para ver sus dos cocientes.",
  reciprocas: "Tocá un vértice o una diagonal para ver el par recíproco.",
  cofunciones: "Tocá un vértice o una conexión horizontal para ver sus cofunciones.",
  pitagoricas: "Tocá un triángulo para ver su identidad y sus despejes.",
  productos: "Tocá un vértice para multiplicar sus vecinos, o una diagonal para ver el producto que da 1.",
};

function botonHexagono(clase, etiqueta, texto = "") {
  const boton = document.createElement("button");
  boton.type = "button";
  boton.className = clase;
  boton.textContent = texto;
  boton.setAttribute("aria-label", etiqueta);
  boton.setAttribute("aria-pressed", "false");
  return boton;
}

function situar(elemento, [x, y]) {
  elemento.style.left = x + "%";
  elemento.style.top = y + "%";
}

function trazar(elemento, desde, hasta) {
  const [dx, dy] = [hasta[0] - desde[0], hasta[1] - desde[1]];
  situar(elemento, [(desde[0] + hasta[0]) / 2, (desde[1] + hasta[1]) / 2]);
  elemento.style.setProperty("--longitud", Math.hypot(dx, dy) + "%");
  elemento.style.setProperty("--giro", Math.atan2(dy, dx) + "rad");
  return elemento;
}

function linea(desde, hasta) {
  const elemento = document.createElement("span");
  elemento.className = "calc-trazo";
  elemento.setAttribute("aria-hidden", "true");
  return trazar(elemento, desde, hasta);
}

function cocientes(i) {
  return [1, -1].map(paso => {
    const num = siguiente(i, paso);
    const den = siguiente(num, paso);
    return igualdad(funcion(i), fraccion(funcion(num), funcion(den)),
      dominio[i] | dominio[num] | denominador[den], paso === 1 ? "horario" : "antihorario");
  });
}

function pitagoricas(a, b, superior) {
  const [izquierda, derecha] = [cuadrado(a), cuadrado(b)];
  const restriccion = dominio[a] | dominio[b];
  if (superior) return [
    igualdad(izquierda + "+" + derecha, "1"),
    igualdad(izquierda, "1-" + derecha),
    igualdad(derecha, "1-" + izquierda),
  ];
  return [
    igualdad("1+" + izquierda, derecha, restriccion),
    igualdad(izquierda, derecha + "-1", restriccion),
    igualdad(derecha + "-" + izquierda, "1", restriccion),
  ];
}

export function iniciarIdentidades() {
  const seccion = document.querySelector("#calc-identidades");
  const hexagono = seccion.querySelector(".calc-hexagono");
  const panel = seccion.querySelector("#calc-identidad");
  const familias = [...seccion.querySelectorAll("[data-familia]")];
  let familia = "cocientes";
  const lados = vertices.map((p, i) => linea(p, vertices[siguiente(i, 1)]));
  const radios = vertices.map(p => linea(centro, p));
  const paresHorizontales = horizontales.map(([a, b]) => linea(vertices[a], vertices[b]));
  const trazos = [...lados, ...radios, ...paresHorizontales];

  function conexion([a, b], i, tipo) {
    const boton = botonHexagono("calc-conexion", (tipo === "opuesto" ? "Diagonal " : "Conexión horizontal ") +
      nombres[a] + " y " + nombres[b]);
    boton.dataset.par = tipo;
    boton.onclick = () => elegirPar([a, b], i, boton);
    return trazar(boton, vertices[a], vertices[b]);
  }

  const diagonales = opuestos.map((par, i) => conexion(par, i, "opuesto"));
  const conexiones = horizontales.map((par, i) => conexion(par, i, "horizontal"));
  const zonas = triangulos.map(([a, b], i) => {
    const boton = botonHexagono("calc-triangulo", "Triángulo de " + nombres[a] + " y " + nombres[b]);
    boton.dataset.triangulo = String(i);
    const puntos = [vertices[a], vertices[b], centro].map(([x, y]) => x + "% " + y + "%");
    boton.style.clipPath = "polygon(" + puntos.join(", ") + ")";
    boton.onclick = () => elegirTriangulo(i);
    return boton;
  });
  const botones = vertices.map((p, i) => {
    const etiqueta = nombres[i] + " θ";
    const boton = botonHexagono("btn-secundario calc-vertice", etiqueta, etiqueta);
    boton.dataset.vertice = nombres[i];
    situar(boton, p);
    boton.onclick = () => elegirVertice(i);
    return boton;
  });
  const unidad = document.createElement("span");
  unidad.className = "calc-centro";
  unidad.textContent = "1";
  hexagono.append(...zonas, ...trazos, ...diagonales, ...conexiones, ...botones, unidad);

  function limpiar() {
    for (const boton of [...botones, ...zonas, ...diagonales, ...conexiones]) {
      boton.setAttribute("aria-pressed", "false");
      delete boton.dataset.relacionado;
    }
    for (const trazo of trazos) {
      delete trazo.dataset.recorrido;
      delete trazo.dataset.flecha;
    }
  }

  function marcar(trazo, flecha, recorrido = "principal") {
    trazo.dataset.recorrido = recorrido;
    trazo.dataset.flecha = flecha;
  }

  function mostrar(identidades, elegidos, relacionados = [], control = null) {
    limpiar();
    for (const i of elegidos) botones[i].setAttribute("aria-pressed", "true");
    for (const i of relacionados) botones[i].dataset.relacionado = "";
    control?.setAttribute("aria-pressed", "true");
    panel.replaceChildren(...identidades.map(({latex, dominio, sentido}) => {
      const tarjeta = document.createElement("div");
      tarjeta.className = "calc-identidad-ficha";
      tarjeta.dataset.sisHelp = {
        cocientes: "Divide las funciones vecinas que indica el recorrido del hexágono. Al expresar tan, cot, sec y csc en términos de seno y coseno, el cociente se simplifica a la función seleccionada.",
        reciprocas: "Las funciones opuestas son recíprocas: cada una es 1 dividida entre la otra. Se excluyen los ángulos donde el denominador es cero.",
        cofunciones: "En ángulos complementarios, el cateto opuesto de uno es el adyacente del otro. Por eso seno y coseno, tangente y cotangente, secante y cosecante se intercambian.",
        pitagoricas: "Parte de sin²θ+cos²θ=1. Dividir entre cos²θ o sin²θ da las otras identidades pitagóricas; después despeja el término indicado respetando el dominio.",
        productos: "Sustituye cada función por su expresión con seno y coseno y cancela factores comunes. Dos funciones recíprocas multiplicadas dan 1 en su dominio común.",
      }[familia];
      if (sentido) {
        tarjeta.dataset.recorrido = sentido;
        const encabezado = document.createElement("h3");
        encabezado.textContent = sentido === "horario" ? "Sentido horario" : "Sentido antihorario";
        tarjeta.append(encabezado);
      }
      const ecuacion = document.createElement("div");
      ecuacion.className = "sis-formula";
      ecuacion.textContent = "$$" + latex + "$$";
      const condicion = document.createElement("p");
      const restricciones = [];
      if (dominio & SEN) restricciones.push("\\sin\\theta\\ne 0");
      if (dominio & COS) restricciones.push("\\cos\\theta\\ne 0");
      condicion.textContent = restricciones.length
        ? "Dominio común $" + restricciones.join(",\\;") + "$."
        : "Válida para todo ángulo real.";
      tarjeta.append(ecuacion, condicion);
      return tarjeta;
    }));
    renderMath(panel);
    instalarAyudasResultado(panel);
  }

  function elegirPar([a, b], i, control) {
    const fa = funcion(a), fb = funcion(b);
    const restriccion = dominio[a] | dominio[b];
    if (familia === "cofunciones") {
      const complemento = "(90^\\circ-\\theta)";
      mostrar([igualdad(fa, funcion(b, complemento), dominio[a]),
        igualdad(fb, funcion(a, complemento), dominio[b])], [a, b], [], control);
      marcar(paresHorizontales[i], "ambas");
    } else if (familia === "reciprocas") {
      mostrar([igualdad(fa, fraccion("1", fb), restriccion),
        igualdad(fb, fraccion("1", fa), restriccion)], [a, b], [], control);
      for (const j of [a, b]) marcar(radios[j], "fin");
    } else {
      mostrar([igualdad(fa + "\\," + fb, "1", restriccion)], [a, b], [], control);
      for (const j of [a, b]) marcar(radios[j], "inicio");
    }
  }

  function elegirTriangulo(i) {
    const [a, b] = triangulos[i];
    mostrar(pitagoricas(a, b, i === 0), [a, b], [], zonas[i]);
  }

  function elegirVertice(i) {
    if (familia === "pitagoricas") {
      elegirTriangulo(triangulos.findIndex(par => par.includes(i)));
    } else if (familia === "reciprocas" || familia === "cofunciones") {
      const horizontal = familia === "cofunciones";
      const pares = horizontal ? horizontales : opuestos;
      const par = pares.findIndex(vertices => vertices.includes(i));
      elegirPar(pares[par], par, (horizontal ? conexiones : diagonales)[par]);
    } else {
      const anterior = siguiente(i, -1), posterior = siguiente(i, 1);
      if (familia === "cocientes") {
        mostrar(cocientes(i), [i], [anterior, posterior, siguiente(i, -2), siguiente(i, 2)]);
        for (const j of [i, posterior]) marcar(lados[j], "fin", "horario");
        for (const j of [anterior, siguiente(i, -2)]) marcar(lados[j], "inicio", "antihorario");
      } else {
        mostrar([igualdad(funcion(i), funcion(anterior) + "\\," + funcion(posterior),
          dominio[i] | dominio[anterior] | dominio[posterior])], [i], [anterior, posterior]);
        marcar(lados[anterior], "fin");
        marcar(lados[i], "inicio");
      }
    }
  }

  function elegirFamilia(nueva) {
    familia = nueva;
    limpiar();
    familias.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.familia === familia)));
    zonas.forEach(b => { b.hidden = familia !== "pitagoricas"; });
    diagonales.forEach(b => { b.hidden = familia !== "reciprocas" && familia !== "productos"; });
    conexiones.forEach(b => { b.hidden = familia !== "cofunciones"; });
    panel.textContent = instrucciones[familia];
  }

  for (const boton of familias) {
    boton.onclick = () => elegirFamilia(boton.dataset.familia);
  }
  elegirFamilia(familia);
}
