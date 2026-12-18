export const nombresMatrices = "ABCDEFGHJKLM";
export const limiteMatriz = 16;
export const limiteEscalares = 12;
export const limiteExpresion = 480;

const token = /(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|I\d+|c\d*|[ruv]|det|inv|frac|[A-Z]|[=()+\-*/^]/y;
const nombres = /^[A-Z]$/;

function tokensDe(texto) {
  if (texto.length > limiteExpresion) throw new Error("La expresión admite hasta 480 caracteres.");
  const fuente = texto.trim().replace(/ᵀ/g, "^T")
    .replace(/[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+/g, grupo => "^{" +
      [...grupo].map(c => "-+0123456789"["⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹".indexOf(c)]).join("") + "}")
    .replace(/[₀₁₂₃₄₅₆₇₈₉]+/g, grupo => "_" + [...grupo].map(c => "₀₁₂₃₄₅₆₇₈₉".indexOf(c)).join(""))
    .normalize("NFKC").replace(/[−–]/g, "-")
    .replace(/\\(?:left|right|displaystyle)\b|\\[,;!: ]/g, "")
    .replace(/\\(?:operatorname|mathrm|mathsf|mathbf|boldsymbol|vec)\s*\{(det|inv|[A-Zruv]|c)\}/g, "$1")
    .replace(/\\(?:top|intercal)\b/g, "T")
    .replace(/\\(?:cdot|times)\b|[·×]/g, "*").replace(/\\div\b|÷/g, "/")
    .replace(/\\(?:det|inv)\b/g, s => s.slice(1)).replace(/\\[dt]?frac\b/g, "frac")
    .replace(/\\lvert\b/g, "det(").replace(/\\rvert\b/g, ")")
    .replace(/([Ic])_\s*(?:\{\s*(\d+)\s*\}|(\d+))/g, (_, letra, a, b) => letra + (a ?? b))
    .replace(/[{}]/g, c => c === "{" ? "(" : ")").replace(/(\d),(?=\d)/g, "$1.");
  const tokens = [];
  let posicion = 0;
  while (posicion < fuente.length) {
    if (/\s/.test(fuente[posicion])) {
      posicion++;
      continue;
    }
    token.lastIndex = posicion;
    const m = token.exec(fuente);
    if (!m) throw new Error("Revisa el símbolo «" + fuente[posicion] + "» en la expresión.");
    tokens.push(m[0]);
    posicion = token.lastIndex;
  }
  if (tokens.length > 100) throw new Error("Divide las expresiones largas en varias operaciones.");
  return tokens;
}

export function interpretarMatrices(texto) {
  const tokens = tokensDe(texto);
  let i = 0;
  const ver = () => tokens[i];
  const tomar = () => tokens[i++];
  const nodo = (op, ...args) => ({op, args});
  function esperar(t) {
    if (ver() !== t) throw new Error("Se esperaba «" + t + "» en la expresión.");
    tomar();
  }
  function grupo() {
    esperar("(");
    const a = expresion();
    esperar(")");
    return a;
  }
  function atomo() {
    const t = ver();
    if (t === "(") return grupo();
    tomar();
    if (t === "frac") return nodo("division", grupo(), grupo());
    if (t === "det" || t === "inv") return nodo(t, grupo());
    if (t && /^[0-9.]/.test(t)) return {op: "numero", valor: t};
    if (t && (/^c\d*$/.test(t) || t === "r")) {
      return {op: "escalar", nombre: "c" + Number(t.slice(1) || 1), ...(t === "c" || t === "r" ? {simbolo: t} : {})};
    }
    if (t === "u" || t === "v") return {op: "vector", nombre: t};
    if (t && /^I\d+$/.test(t)) {
      const orden = Number(t.slice(1));
      if (orden < 1 || orden > limiteMatriz) throw new Error("Indica una identidad de orden 1 a " + limiteMatriz + ".");
      return {op: "identidad", orden};
    }
    if (t && nombresMatrices.includes(t) && nombres.test(t)) return {op: "matriz", nombre: t};
    if (t === "I") throw new Error("Indica el orden de la identidad, por ejemplo I_2.");
    throw new Error("Se esperaba una matriz, un escalar, un número o un paréntesis.");
  }
  function postfijo() {
    let a = atomo();
    while (ver() === "^") {
      tomar();
      const grupo = ver() === "(";
      if (grupo) tomar();
      if (ver() === "T") {
        tomar();
        a = nodo("transpuesta", a);
      } else {
        const signo = ver() === "-" ? -1 : 1;
        if (ver() === "+" || ver() === "-") tomar();
        const n = tomar();
        const exponente = signo * Number(n);
        if (!n || !/^\d+$/.test(n) || Math.abs(exponente) > 10) {
          throw new Error("Usa un exponente entero entre −10 y 10 o T para transponer.");
        }
        a = {...nodo("potencia", a), exponente};
      }
      if (grupo) esperar(")");
    }
    return a;
  }
  function factor() {
    if (ver() === "+") { tomar(); return factor(); }
    if (ver() === "-") { tomar(); return nodo("negacion", factor()); }
    return postfijo();
  }
  function producto() {
    let a = factor();
    while (ver() && (/^(?:[A-Z]|I\d+|c\d*|[ruv]|det|inv|frac|\()$/.test(ver()) || ["*", "/"].includes(ver()))) {
      const op = ver() === "/" ? "division" : "producto";
      if (["*", "/"].includes(ver())) tomar();
      a = nodo(op, a, factor());
    }
    return a;
  }
  function expresion() {
    let a = producto();
    while (ver() === "+" || ver() === "-") a = nodo(tomar() === "+" ? "suma" : "resta", a, producto());
    return a;
  }
  let arbol = expresion();
  if (ver() === "=") {
    tomar();
    arbol = nodo("igualdad", arbol, expresion());
  }
  if (i !== tokens.length) throw new Error("Revisa los operadores y paréntesis de la expresión.");
  return arbol;
}

export function latexMatriz(a, contexto = 0) {
  const prioridad = {suma: 1, resta: 1, producto: 2, negacion: 3, potencia: 4, transpuesta: 4}[a.op] ?? 5;
  const [x, y] = a.args ?? [];
  let texto;
  switch (a.op) {
    case "igualdad": return latexMatriz(x) + "=" + latexMatriz(y);
    case "matriz":
    case "vector": texto = a.nombre; break;
    case "escalar": texto = a.simbolo ?? "c_{" + a.nombre.slice(1) + "}"; break;
    case "identidad": texto = "I_{" + a.orden + "}"; break;
    case "numero": {
      const [mantisa, exponente] = a.valor.toLowerCase().split("e");
      texto = exponente === undefined ? mantisa : mantisa + "\\times10^{" + exponente + "}";
      if (exponente !== undefined && contexto > 0) texto = "\\left(" + texto + "\\right)";
      break;
    }
    case "det": texto = "\\det\\left(" + latexMatriz(x) + "\\right)"; break;
    case "inv": texto = "\\left(" + latexMatriz(x) + "\\right)^{-1}"; break;
    case "negacion": texto = "-" + latexMatriz(x, prioridad); break;
    case "transpuesta": texto = latexMatriz(x, prioridad + 1) + "^{T}"; break;
    case "potencia": texto = latexMatriz(x, prioridad + 1) + "^{" + a.exponente + "}"; break;
    case "division": texto = "\\frac{" + latexMatriz(x) + "}{" + latexMatriz(y) + "}"; break;
    default: texto = latexMatriz(x, prioridad) + {suma: "+", resta: "-", producto: "\\cdot "}[a.op] +
      latexMatriz(y, prioridad + (["suma", "resta", "producto"].includes(a.op) ? 1 : 0));
  }
  return prioridad < contexto ? "\\left(" + texto + "\\right)" : texto;
}

export function revisarMatrices(arbol, matrices, escalares, vectores = {}) {
  const determinantes = [], inversas = [];
  const medida = a => a.join(" × ");
  function revisar(a) {
    if (a.op === "numero") return null;
    if (a.op === "identidad") return [a.orden, a.orden];
    if (a.op === "matriz") {
      if (!matrices[a.nombre]) throw new Error("Agrega la matriz " + a.nombre + " en Configuración.");
      return matrices[a.nombre];
    }
    if (a.op === "escalar") {
      const n = Number(a.nombre.slice(1));
      if (n < 1 || n > escalares) throw new Error("El escalar está fuera del intervalo c₁–c₁₂.");
      return null;
    }
    if (a.op === "vector") {
      const forma = vectores[a.nombre];
      if (!forma) throw new Error("Completa el vector " + a.nombre + ".");
      return forma;
    }
    const [x, y] = a.args.map(revisar);
    if (a.op === "producto" && x && y) {
      if (x[1] !== y[0]) throw new Error("El producto exige que las columnas del primer factor coincidan con las filas del segundo (" + medida(x) + " por " + medida(y) + ").");
      return [x[0], y[1]];
    }
    if (a.op === "producto") return x ?? y;
    if (a.op === "division" && y) throw new Error("Solo se puede dividir por un escalar. Para una matriz, usa la inversa.");
    if (a.op === "suma" || a.op === "resta") {
      if (Boolean(x) !== Boolean(y)) throw new Error("La suma y la resta deben combinar dos matrices o dos escalares.");
      if (x && (x[0] !== y[0] || x[1] !== y[1])) {
        throw new Error("La suma y la resta requieren dimensiones iguales (" + medida(x) + " y " + medida(y) + ").");
      }
    }
    if (a.op === "transpuesta") {
      if (!x) throw new Error("La transpuesta requiere una matriz.");
      return [x[1], x[0]];
    }
    if (a.op === "det" || a.op === "inv" || (a.op === "potencia" && x)) {
      const operacion = {det: "El determinante", inv: "La inversa", potencia: a.exponente < 0 ? "La potencia negativa" : "La potencia"}[a.op];
      if (!x || x[0] !== x[1]) throw new Error(operacion + " requiere una matriz cuadrada" + (x ? " (se obtuvo " + medida(x) + ")." : "."));
      if (a.op === "det") { determinantes.push(x[0]); return null; }
      if (a.op === "inv" || a.exponente < 0) inversas.push(x[0]);
    }
    return x;
  }
  const lados = arbol.op === "igualdad" ? arbol.args.map(revisar) : null;
  return lados ? {lados, determinantes, inversas} : {forma: revisar(arbol), determinantes, inversas};
}
