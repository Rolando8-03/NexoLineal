// El catálogo y las precargas se comparten con el motor Python.
let promesaBanco;

function leerBancoExamen() {
  promesaBanco ??= fetch(new URL("assets/banco/ejercicios.json", document.baseURI), {cache:"no-cache"})
    .then(r => {
      if (!r.ok) throw new Error("No se pudieron cargar los datos. Volvé a intentar.");
      return r.json();
    }).catch(error => {
      promesaBanco = undefined;
      throw error;
    });
  return promesaBanco;
}

const rutasGuia = {
  sistema: "sistemas", lu: "sistemas", iterativos: "iterativos",
  balance: "sistemas", flujos: "sistemas", economia: "sistemas",
  formas: "matrices", pivotes: "matrices", producto_vector: "matrices", distributiva: "matrices",
  expresiones: "matrices", determinante: "matrices", det_producto: "matrices",
  sumas: "vectores", parametro: "vectores", independencia: "vectores",
  polinomios: "vectores",
  posicional: "posicional", propagacion: "errores", comparacion: "errores", maclaurin: "errores",
  raices: "raices",
};

function camposGuia(e, entrada) {
  return Object.fromEntries(e.campos.map(({id, valor}) => [id, entrada?.[id] ?? valor]));
}

function filasGuia(texto) {
  return texto.trim().split(/\s*\n\s*/).map(fila => fila.split(/\s+/));
}

function entradaSistemaGuia(e, datos, sistema) {
  if (sistema) return {metodo: "gauss-jordan", entrada: {
    ...sistema, ...(e.operacion === "flujos" && {minimos_no_negativos: true}),
  }};
  if (e.operacion === "lu") {
    const {A, L, U, b} = datos;
    return {metodo: "lu", entrada: {factores: {A: filasGuia(A), L: filasGuia(L), U: filasGuia(U), b: filasGuia(b)[0]}}};
  }
  const matriz = filasGuia(datos.M);
  const A = matriz.map(fila => fila.slice(0, -1));
  const b = matriz.map(fila => fila.at(-1));
  if (e.operacion === "iterativos") {
    return {metodo: e.seleccion === "Jacobi" ? "jacobi" : "gauss-seidel",
      entrada: {A, b, x0: filasGuia(datos.x0)[0], tolerancia: datos.tolerancia,
        maximo: datos.maximo, criterio: e.criterio}};
  }
  return {metodo: e.seleccion === "cramer" ? "cramer" : "gauss-jordan", entrada: {textos_A: A, textos_b: b}};
}

function entradaAlgebraGuia(e, datos) {
  switch (e.operacion) {
    case "determinante":
      return e.opcion === "ambos"
        ? {grupo: "determinante_inversa", opcion: "completo", matrices: {A: filasGuia(datos.A)}, metodo_inversa: e.seleccion}
        : {grupo: "determinante", opcion: "determinante", A: datos.A, metodo: e.seleccion};
    case "formas":
      return {grupo: "reduccion", opcion: "clasificar",
        incisos: e.campos.map(({id}) => ({A: datos[id]}))};
    case "sumas":
      return {grupo: "operaciones", opcion: "combinaciones",
        incisos: ["a", "b"].map(k => ({u: datos["u" + k], v: datos["v" + k], coeficientes: "1 1\n1 -2"}))};
    case "parametro":
      return {grupo: "generadores", opcion: "parametro", vectores: datos.V, objetivo_h: datos.y};
    case "polinomios":
      return {grupo: "generadores", opcion: "polinomios", polinomios: datos.P};
    case "pivotes":
      return {grupo: "reduccion", opcion: "reduccion", A: datos.A};
    case "producto_vector":
      return {grupo: "matriz_vector", opcion: "completo", matrices: {A: filasGuia(datos.A)},
        vectores: {v: datos.v}, escalares: {c1: "1"}};
    case "distributiva":
      return {grupo: "matriz_vector", opcion: "completo", matrices: {A: filasGuia(datos.A)},
        vectores: {u: datos.u, v: datos.v}, escalares: {c1: "1"}, expresion: "A(u+v)=Au+Av"};
    case "independencia":
      if (datos.V) {
        const vectores = datos.V.trim().split(/\s*\n\s*/);
        return {grupo: "independencia", opcion: "completo", vectores, dimension: filasGuia(datos.V)[0].length};
      }
      return {grupo: "generadores", opcion: "independencia",
        incisos: e.pares.map(par => ({vectores: [...par].map(k => datos[k]).join("\n")}))};
    case "det_producto":
      return {grupo: "expresion", opcion: "evaluar", matrices: {A: filasGuia(datos.A), B: filasGuia(datos.B)},
        expresion: String.raw`\det(AB)=\det(A)\cdot\det(B)`, familia_matrices: true};
    case "expresiones": {
      const matrices = Object.fromEntries(Object.entries(datos).filter(([k]) => k !== "c").map(([k, v]) => [k, filasGuia(v)]));
      const expresion = e.expresiones.join("\n").replace(/\bc(?=[A-Z(])/g, "c_1 ");
      return {grupo: "expresion", opcion: "evaluar", matrices, escalares: {c1: datos.c}, expresion, familia_matrices: true};
    }
  }
  return null;
}
