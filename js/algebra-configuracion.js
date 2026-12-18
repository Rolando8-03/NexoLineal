const opcion = (valor, etiqueta, campos = [], controles = []) => ({valor, etiqueta, campos, controles});
const repetible = (valor, etiqueta, campos) => ({...opcion(valor, etiqueta, campos), repetible: true});
const selector = (nombre, etiqueta, opciones) => ({nombre, etiqueta, opciones});
const expresion = (nombre, etiqueta, ejemplo, ayuda, opcional = false) => ({
  nombre, etiqueta, ejemplo, ayuda, opcional, tipo: "texto",
});
const numero = (nombre, etiqueta, ejemplo) => ({nombre, etiqueta, ejemplo, tipo: "numero"});
const multirenglon = (nombre, etiqueta, ejemplo, ayuda, opcional = false) => ({
  ...expresion(nombre, etiqueta, ejemplo, ayuda, opcional), tipo: "filas",
});
const matriz = (nombre, etiqueta, ejemplo, opcional) => multirenglon(
  nombre, etiqueta, ejemplo, "Una fila por línea. Separa las entradas con espacios.", opcional,
);
const vector = (nombre, etiqueta, ejemplo, opcional) => expresion(
  nombre, etiqueta, ejemplo, "Separa las componentes con espacios.", opcional,
);
const grupo = (valor, etiqueta, opciones) => ({valor, etiqueta, opciones});

const u = vector("u", "Vector u", "1 2 1");
const v = vector("v", "Vector v", "2 0 1");
const c = numero("c", "Escalar c", "2");
const objetivo = vector("b", "Vector objetivo b", "7 4 -3");
const conjunto = multirenglon("vectores", "Conjunto de vectores", "1 -2 -5\n2 5 6", "Un vector por línea. Separa sus componentes con espacios.");
const p = vector("p", "Punto P", "1 0 1");
const q = vector("q", "Punto Q", "3 1 1");
const A = matriz("A", "Matriz A", "2 1 0\n1 3 1\n0 1 2");
const B = matriz("B", "Matriz B", "1 0 1\n2 1 0\n0 1 2");
const C = matriz("C", "Matriz C", "0 1 2\n2 0 1\n1 1 0");
const d = numero("d", "Escalar d", "3");
const i = numero("i", "Fila i", "1");
const j = numero("j", "Fila j", "2");
const exponentes = numero("exponente", "Exponente (0 a 10)", "2");
const dimensiones = Array.from({length: 6}, (_, i) => [String(i + 1), String(i + 1)]);
const dimensionesConDos = [["2", "2"], ...dimensiones.filter(([n]) => n !== "2")];

export const propiedades = [
  ["A + B = B + A", "A + B = B + A", [B]],
  ["(A + B) + C = A + (B + C)", "Asociatividad de la suma", [B, C]],
  ["A + 0 = A", "A + 0 = A", []],
  ["c(A + B) = cA + cB", "c(A + B) = cA + cB", [B, c]],
  ["(c + d)A = cA + dA", "(c + d)A = cA + dA", [c, d]],
  ["c(dA) = (cd)A", "c(dA) = (cd)A", [c, d]],
  ["A(BC) = (AB)C", "A(BC) = (AB)C", [B, C]],
  ["A(B + C) = AB + AC", "A(B + C) = AB + AC", [B, C]],
  ["(B + C)A = BA + CA", "(B + C)A = BA + CA", [B, C]],
  ["c(AB) = (cA)B", "c(AB) = (cA)B", [B, c]],
  ["c(AB) = A(cB)", "c(AB) = A(cB)", [B, c]],
  ["I_m A = A", "Iₘ A = A", []],
  ["A I_n = A", "A Iₙ = A", []],
  ["(A^T)^T = A", "(Aᵀ)ᵀ = A", []],
  ["(A + B)^T = A^T + B^T", "(A + B)ᵀ = Aᵀ + Bᵀ", [B]],
  ["(cA)^T = cA^T", "(cA)ᵀ = cAᵀ", [c]],
  ["(AB)^T = B^T A^T", "(AB)ᵀ = BᵀAᵀ", [B]],
  ["c(A^T + B^T) = (c(A + B))^T", "c(Aᵀ + Bᵀ) = (c(A + B))ᵀ", [B, c]],
  ["(A^-1)^-1 = A", "(A⁻¹)⁻¹ = A", []],
  ["(AB)^-1 = B^-1 A^-1", "(AB)⁻¹ = B⁻¹A⁻¹", [B]],
  ["(A^T)^-1 = (A^-1)^T", "(Aᵀ)⁻¹ = (A⁻¹)ᵀ", []],
  ["A A^-1 = I", "AA⁻¹ = I", []],
  ["A^-1 A = I", "A⁻¹A = I", []],
  ["det(A^T) = det(A)", "det(Aᵀ) = det(A)", []],
  ["det(AB) = det(A)det(B)", "det(AB) = det(A)det(B)", [B]],
  ["det(A^-1) = 1/det(A)", "det(A⁻¹) = 1/det(A)", []],
  ["det(cA) = c^n det(A)", "det(cA) = cⁿ det(A)", [c]],
  ["det(A triangular) = producto diagonal", "Determinante de una triangular", []],
  ["Intercambiar filas cambia el signo del determinante", "Determinante al intercambiar filas", [i, j]],
  ["Reemplazar una fila conserva el determinante", "Determinante al sumar un múltiplo de otra fila", [i, j, c]],
  ["Multiplicar una fila por c escala el determinante", "Determinante al escalar una fila", [i, c]],
];

const matrizT = matriz("A", "Matriz estándar de T", "1 2\n0 0");
const vectorT = vector("v", "Vector v", "2 1");
const baseB = multirenglon("base_b", "Base de origen B", "1 1\n1 0", "Un vector de la base por línea, en el orden dado.");
const baseC = {...baseB, nombre: "base_c", etiqueta: "Base de destino C", ejemplo: "1 0\n0 1"};
const transformacion = selector("modo", "Modo de entrada", [
  ["matriz", "Matriz estándar"], ["formula", "Fórmula"], ["imagenes", "Imágenes de una base"],
]);
const bTransformacion = vector("b", "Vector del codominio", "3 0");
const preimagen = opcion("preimagen", "Preimagen de un vector", [bTransformacion], [transformacion]);

const bloqueControles = [
  ["af", "Filas de A"], ["ac", "Columnas de A"], ["bf", "Filas de B"], ["bc", "Columnas de B"],
].map(([clave, nombre]) => expresion(clave, nombre, "1 2", "Tamaños de los bloques en orden."));

const eje = selector("eje", "Desarrollo por cofactores", [
  ["auto", "Fila o columna con más ceros"], ["fila", "Seleccionar fila"], ["columna", "Seleccionar columna"],
]);
const inversa = selector("metodo", "Método de la inversa", [
  ["gauss", "Gauss-Jordan"], ["adjunta", "Matriz adjunta"], ["comparar", "Comparar métodos"],
]);

export const paginas = {
  vectores: {
    titulo: "Vectores en el espacio", icono: "vectores",
    subtitulo: "Operaciones y espacios vectoriales",
    grupos: [
      grupo("propiedades_algebraicas", "Propiedades algebraicas", [opcion("completo", "Propiedades algebraicas")]),
      grupo("independencia", "Independencia lineal", [opcion("completo", "Independencia lineal")]),
      grupo("analisis_vectores", "Análisis de vectores", [opcion("completo", "Análisis de vectores")]),
      grupo("espacio", "Espacios vectoriales", [
        opcion("auto", "Reconocer definición"),
        opcion("generadores", "Por generadores"),
        opcion("ecuaciones", "Por ecuaciones"),
        opcion("parametros", "Por parámetros"),
      ]),
      grupo("expresion", "Expresión libre", [opcion("calcular", "Evaluar expresión")]),
      grupo("operaciones", "Operaciones y geometría vectorial", [
        opcion("suma", "Suma", [u, v]),
        repetible("combinaciones", "Combinaciones de dos vectores", [u, v, multirenglon(
          "coeficientes", "Coeficientes de cu + dv", "1 1\n1 -2", "Escribe c y d por línea.")]),
        opcion("resta", "Resta", [u, v]),
        opcion("escalar", "Producto por escalar", [u], [c]),
        opcion("norma", "Norma y vector unitario", [u]),
        opcion("distancia", "Distancia", [u, v]),
        opcion("punto", "Producto punto", [u, v]),
        opcion("angulo", "Ángulo", [u, v]),
        opcion("proyeccion", "Proyección de u sobre v", [u, v]),
        opcion("cruz", "Producto cruz y área", [u, v]),
        opcion("todo", "Comparar dos vectores", [u, v]),
      ]),
      grupo("geometria", "Rectas y planos", [
        opcion("recta", "Recta por dos puntos", [p, q]),
        opcion("plano", "Plano por tres puntos", [p, q, vector("punto_r", "Punto R", "0 3 2")]),
      ]),
      grupo("generadores", "Combinación lineal, independencia y bases", [
        opcion("todo", "Todo lo aplicable", [conjunto, {...objetivo, opcional: true}]),
        opcion("combinacion", "Combinación lineal", [conjunto, objetivo]),
        repetible("independencia", "Independencia lineal", [conjunto]),
        opcion("parametro", "Pertenencia con parámetro h", [conjunto, vector("objetivo_h", "Vector objetivo con h", "1 2 h")]),
        opcion("polinomios", "Independencia de polinomios", [multirenglon(
          "polinomios", "Polinomios", "x-2x^2\nx^2-4x", "Escribe un polinomio en x por línea.")]),
        opcion("base", "Base y dimensión del espacio generado", [conjunto]),
      ]),
      grupo("subespacios", "Subespacios y ortogonalidad", [
        opcion("ecuaciones", "Conjunto definido por ecuaciones", [
          multirenglon("ecuaciones", "Ecuaciones del conjunto", "x1 + 2x2 - x3 = 0", "Una ecuación lineal por línea. Escribe x1, x2, etc."),
        ], [selector("dimension", "Dimensión ambiente", [["3", "3"], ...dimensiones.filter(([n]) => n !== "3")])]),
        opcion("generadores", "Subespacio definido por generadores", [conjunto]),
        opcion("ortogonal", "Base ortogonal · Gram–Schmidt", [conjunto]),
        opcion("ortonormal", "Base ortonormal · Gram–Schmidt", [conjunto]),
      ]),
      grupo("propiedades", "Propiedades de Ax", [opcion("ax", "Aditividad y homogeneidad", [A, u, v], [c])]),
    ],
  },
  matrices: {
    titulo: "Matrices", icono: "matrices", subtitulo: "Expresiones, reducción y propiedades",
    grupos: [
      grupo("expresion", "Operaciones matriciales", [opcion("evaluar", "Operaciones matriciales")]),
      grupo("determinante_inversa", "Determinante e inversa", [opcion("completo", "Determinante e inversa")]),
      grupo("matriz_vector", "Producto matriz-vector", [opcion("completo", "Producto matriz-vector")]),
      grupo("operaciones", "Operaciones individuales", [
        opcion("suma", "Suma", [A, B]), opcion("resta", "Resta", [A, B]),
        opcion("escalar", "Producto por escalar", [A], [c]),
        opcion("producto", "Producto matricial", [A, B]),
        opcion("transpuesta", "Transpuesta", [A]),
        opcion("potencia", "Potencia entera no negativa", [A], [exponentes]),
        opcion("todo", "Todo lo aplicable", [A, {...B, opcional: true}], [c, exponentes]),
        opcion("propiedad", "Verificar una propiedad", [A],
          [selector("propiedad", "Propiedad", propiedades.map(([valor, texto]) => [valor, texto]))]),
      ]),
      grupo("reduccion", "Reducción y espacios de la matriz", [
        opcion("todo", "Análisis completo", [A]), opcion("reduccion", "Formas escalonadas, pivotes y rango", [A]),
        repetible("clasificar", "Clasificar formas escalonadas", [A]),
        opcion("fila", "Espacio fila", [A]), opcion("columna", "Espacio columna", [A]),
        opcion("nulo", "Espacio nulo", [A]),
      ]),
      grupo("determinante", "Métodos adicionales de determinante e inversa", [
        opcion("determinante", "Determinante", [A], [selector("metodo", "Método del determinante", [
          ["reduccion", "Reducción triangular"], ["cofactores", "Cofactores"], ["sarrus", "Sarrus (3 × 3)"], ["comparar", "Comparar métodos"],
        ])]),
        opcion("inversa", "Inversa", [A], [inversa]),
        opcion("ambos", "Determinante e inversa", [A], [inversa, eje]),
        opcion("sistema", "Resolver Ax = b", [A, vector("b", "Vector b", "1 2 3")], [
          selector("metodo", "Método", [["cramer", "Regla de Cramer"], ["inversa", "Matriz inversa"]]),
        ]),
        opcion("propiedades", "Propiedades del determinante", [A, B], [
          selector("eje_prop", "Operar por", [["fila", "Filas"], ["columna", "Columnas"]]),
          {...i, etiqueta: "Posición i"}, {...j, etiqueta: "Posición j"}, c,
        ]),
      ]),
      grupo("bloques", "Matrices por bloques", [
        opcion("producto", "Producto por bloques", [A, B], bloqueControles),
        opcion("suma", "Suma por bloques", [A, B], bloqueControles),
        opcion("resta", "Resta por bloques", [A, B], bloqueControles),
      ]),
    ],
  },
  transformaciones: {
    titulo: "Transformaciones lineales", icono: "transformaciones", subtitulo: "Regla, representación y cambio de base",
    grupos: [
      grupo("estudio", "Estudio completo", [opcion("completo", "Estudiar transformación")]),
      grupo("definir", "Definir y evaluar", [opcion("evaluar", "Evaluar T", [{...vectorT, opcional: true}], [transformacion])]),
      grupo("analisis", "Núcleo, imagen y clasificación", [
        opcion("todo", "Análisis completo", [], [transformacion]),
        opcion("nucleo", "Núcleo y nulidad", [], [transformacion]),
        opcion("imagen", "Imagen y rango", [], [transformacion]),
        opcion("clasificacion", "Inyectividad, sobreyectividad y biyectividad", [], [transformacion]),
        preimagen,
      ]),
      grupo("coordenadas", "Bases y coordenadas", [
        opcion("coordenadas", "Coordenadas respecto de una base", [baseB, vectorT]),
        opcion("cambio", "Cambio de base de B a C", [baseB, baseC, {...vectorT, nombre: "coordenadas_b", etiqueta: "Coordenadas [v] en B", opcional: true}]),
        opcion("matriz", "Matriz de T en bases B y C", [baseB, baseC], [transformacion]),
      ]),
      grupo("composicion", "Composición y geometría", [
        opcion("componer", "Componer S después de T", [matriz("B", "Matriz estándar de S", "1 1\n1 -1"), {...vectorT, opcional: true}], [transformacion]),
        opcion("rotacion", "Rotación", [vectorT], [selector("angulo", "Giro en el plano xy", [["90", "90°"], ["180", "180°"], ["270", "270°"]])]),
        opcion("reflexion", "Reflexión", [vectorT], [selector("eje", "Respecto del conjunto", [["1", "x₁ = 0"], ["2", "x₂ = 0"], ["3", "x₃ = 0"]])]),
        opcion("proyeccion", "Proyección", [vectorT], [selector("eje", "Sobre el conjunto", [["1", "x₁ = 0"], ["2", "x₂ = 0"], ["3", "x₃ = 0"]])]),
        opcion("escala", "Escalamiento", [vectorT], [c]),
      ]),
    ],
  },
};

export function camposAdicionales(pagina, grupo, opcion, ajustes) {
  const campos = [], controles = [];
  if (pagina === "transformaciones" && usaEntradaTransformacion(grupo, opcion)) {
    if (ajustes.modo === "formula") {
      controles.push(selector("dimension", "Dimensión del dominio", dimensionesConDos));
      campos.push(multirenglon("formula", "Componentes de T(x)", "x1 + 2x2\n0",
        "Una expresión por línea. Usa x1, x2, etc. El número de líneas fija la dimensión del codominio."));
    } else if (ajustes.modo === "imagenes") {
      controles.push(selector("dimension", "Dimensión del dominio", dimensionesConDos));
      campos.push(multirenglon("imagenes", "Imágenes T(b₁), T(b₂), …", "1 0\n2 0", "Una imagen por línea, en el orden de la base."));
      campos.push({...baseB, nombre: "base_imagenes", etiqueta: "Base usada para definir T", opcional: true,
        ayuda: "Si dejas este campo vacío, se usa la base estándar."});
    } else {
      campos.push(matrizT);
    }
  }
  if (pagina === "matrices" && opcion === "propiedad") {
    const propiedad = propiedades.find(([clave]) => clave === ajustes.propiedad);
    for (const campo of propiedad[2]) (campo.tipo === "filas" ? campos : controles).push(campo);
  }
  if (pagina === "matrices" && grupo === "determinante" && opcion === "determinante" &&
      ["cofactores", "comparar"].includes(ajustes.metodo)) controles.push(eje);
  if (controles.includes(eje) || (pagina === "matrices" && grupo === "determinante" && opcion === "ambos")) {
    if (["fila", "columna"].includes(ajustes.eje)) controles.push(numero("indice", "Número de fila o columna", "1"));
  }
  return {campos, controles};
}

export function usaEntradaTransformacion(grupo, opcion) {
  return ["definir", "analisis"].includes(grupo) ||
    (grupo === "coordenadas" && opcion === "matriz") ||
    (grupo === "composicion" && opcion === "componer");
}
