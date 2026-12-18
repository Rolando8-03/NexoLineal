"""Lee notación vectorial y evalúa operaciones a partir de su estructura."""

import ast
import math
import re
from fractions import Fraction

from espacios_lineales import cruz, ficha, num, numero, punto, raiz, restar


FUNCIONES = {
    "norma": 1, "unitario": 1, "punto": 2, "cruz": 2, "distancia": 2,
    "angulo": 2, "proy": 2,
}
_TOKEN = re.compile(r"\d+(?:\.\d*)?(?:e[+-]?\d+)?|\.\d+(?:e[+-]?\d+)?|[cstvxa]\d+|[a-z]+|\*\*|[()+*/@%,-]")


def normalizar_latex(texto):
    if not isinstance(texto, str) or len(texto) > 3200:
        raise ValueError("Revisa el tamaño de la expresión.")
    texto = texto.replace(r"\lVert", "||").replace(r"\rVert", "||").replace(r"\Vert", "||")
    texto = texto.lower().translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉−", "0123456789-"))
    texto = re.sub(r"\\(?:left|right|displaystyle)|\\[,;!: ]", "", texto)
    texto = re.sub(r"([avctx])_\s*(?:\{\s*(\d+)\s*\}|(\d+))", lambda m: m[1] + (m[2] or m[3]), texto)
    texto = re.sub(r"\\(?:operatorname|mathrm|mathbf|vec)\s*\{([a-z0-9]+)\}", r"\1", texto)
    for separador in (r"\|", "||"):
        partes = texto.split(separador)
        if len(partes) % 2 == 0:
            raise ValueError("Cierra las barras de la norma.")
        texto = "".join(p + (("norma(" if i % 2 == 0 else ")") if i < len(partes) - 1 else "")
                        for i, p in enumerate(partes))
    for antes, despues in ((r"\langle", "punto("), (r"\rangle", ")"),
                           (r"\cdot", "@"), ("·", "@"),
                           (r"\times", "%"), ("×", "%"), (r"\div", "/"), ("÷", "/"), ("^", "**")):
        texto = texto.replace(antes, despues)
    patron = re.compile(r"\\(?:d|t)?frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}")
    while (nuevo := patron.sub(r"((\1)/(\2))", texto)) != texto:
        texto = nuevo
    return texto


def leer_componentes(texto):
    """Separa tuplas y vectores LaTeX conservando los delimitadores internos."""
    texto = normalizar_latex(texto).strip()
    matriz = re.fullmatch(r"\\begin\{([bp]matrix)\}\s*(.*?)\s*\\end\{\1\}", texto, re.S)
    if matriz:
        return [v.strip() for v in re.split(r"\\\\|&", matriz[2])]
    if (texto.startswith("(") and texto.endswith(")")) or (texto.startswith("[") and texto.endswith("]")):
        texto = texto[1:-1]
    partes = separar_lista(texto)
    if len(partes) == 1 and re.fullmatch(r"[+\-\d./\s]+", texto) and len(texto.split()) > 1 and "/" not in texto:
        return texto.split()
    return partes


def separar_lista(texto):
    partes, inicio, nivel = [], 0, 0
    for i, caracter in enumerate(texto):
        if caracter in "([{":
            nivel += 1
        elif caracter in ")]}":
            nivel -= 1
        elif caracter == "," and nivel == 0:
            partes.append(texto[inicio:i].strip())
            inicio = i + 1
    return partes + [texto[inicio:].strip()]


def valor_latex(x):
    if isinstance(x, list):
        return r"\begin{bmatrix}" + r" \\ ".join(valor_latex(v) for v in x) + r"\end{bmatrix}"
    if type(x) is float:
        valor, _, exponente = format(x, ".9g").partition("e")
        return valor + (rf"\times 10^{{{int(exponente)}}}" if exponente else "")
    return num(x)


def _exactitud(x):
    return r"\approx " if type(x) is float or (isinstance(x, list) and any(type(v) is float for v in x)) else "="


def _vectores(u, v):
    if not isinstance(u, list) or not isinstance(v, list):
        raise ValueError("Esta operación requiere dos vectores.")
    if len(u) != len(v):
        raise ValueError(f"Esta operación combina vectores de ℝ^{len(u)} y ℝ^{len(v)}. Usa la misma dimensión.")


def _raiz(q):
    if isinstance(q, Fraction):
        a, b = math.isqrt(q.numerator), math.isqrt(q.denominator)
        if a*a == q.numerator and b*b == q.denominator:
            return Fraction(a, b)
    return math.sqrt(q)


def _funcion(nombre, valores):
    u = valores[0]
    if not isinstance(u, list):
        raise ValueError(f"{nombre} requiere un vector.")
    a2 = punto(u, u)
    if nombre == "norma":
        return _raiz(a2), r"\|u\|=" + (raiz(a2) if isinstance(a2, Fraction) else valor_latex(_raiz(a2)))
    if nombre == "unitario":
        if not a2:
            raise ValueError("El vector cero no tiene dirección unitaria.")
        normas = _raiz(a2)
        return [x/normas for x in u], r"\widehat u=\frac{u}{\|u\|}"
    v = valores[1]
    _vectores(u, v)
    if nombre == "cruz":
        if len(u) != 3:
            raise ValueError("El producto cruz requiere vectores de tres componentes.")
        return cruz(u, v), r"u\times v"
    if nombre == "punto":
        return punto(u, v), r"u\cdot v=" + "+".join(f"({valor_latex(a)})({valor_latex(b)})" for a, b in zip(u, v))
    if nombre == "distancia":
        w = restar(u, v)
        q = punto(w, w)
        return _raiz(q), r"d(u,v)=\|u-v\|" + ("=" + raiz(q) if isinstance(q, Fraction) else "")
    uv, b2 = punto(u, v), punto(v, v)
    if not b2 or (nombre == "angulo" and not a2):
        raise ValueError(f"{nombre.capitalize()} requiere vectores de dirección distintos de cero.")
    if nombre == "proy":
        return [uv / b2 * x for x in v], r"\operatorname{proy}_{v}(u)=\frac{u\cdot v}{v\cdot v}v"
    coseno = math.copysign(math.sqrt(float(uv**2/(a2*b2))), uv)
    return math.degrees(math.acos(max(-1, min(1, coseno)))), r"\theta=\arccos\!\left(\frac{u\cdot v}{\|u\|\|v\|}\right)"


def _binaria(op, a, b):
    va, vb = isinstance(a, list), isinstance(b, list)
    if isinstance(op, (ast.Add, ast.Sub)):
        signo = -1 if isinstance(op, ast.Sub) else 1
        if va or vb:
            _vectores(a, b)
            return [x + signo*y for x, y in zip(a, b)]
        return a + signo*b
    if isinstance(op, ast.Mult):
        if va and vb:
            raise ValueError(r"Usa \cdot para el producto punto o \times para el producto cruz.")
        if va or vb:
            vector, escalar = (a, b) if va else (b, a)
            return [escalar*x for x in vector]
        return a*b
    if isinstance(op, ast.Div) and not vb:
        if not b:
            raise ValueError("El divisor debe ser distinto de cero.")
        return [x/b for x in a] if va else a/b
    if isinstance(op, ast.Pow) and not va and not vb and b == int(b) and abs(b) <= 16:
        if not a and b < 0:
            raise ValueError("Cero no admite exponente negativo.")
        return a ** int(b)
    raise ValueError("Usa operadores compatibles. Las potencias escalares admiten exponentes enteros de −16 a 16.")


def evaluar_expresion(texto, datos):
    entrada = normalizar_latex(texto).replace("{", "(").replace("}", ")")
    tokens = _TOKEN.findall(entrada)
    if "".join(tokens) != re.sub(r"\s+", "", entrada) or not tokens or len(tokens) > 160:
        raise ValueError("Revisa la expresión. Usa nombres como v1, c1 y operadores compatibles.")
    partes = []
    for anterior, actual in zip([""] + tokens, tokens):
        es_factor = anterior == ")" or anterior[:1].isdigit() or anterior.startswith(".") or anterior in datos
        es_alfanum = actual == "(" or actual[:1].isalnum() or actual.startswith(".")
        if es_factor and es_alfanum:
            partes.append("*")
        partes.append(actual)
    fuente = "".join(partes)
    pasos = []

    def evaluar(nodo):
        if isinstance(nodo, ast.Name) and nodo.id in datos:
            return datos[nodo.id]
        if isinstance(nodo, ast.Name):
            raise ValueError(f"Define {nodo.id} en la entrada.")
        if isinstance(nodo, ast.Constant) and type(nodo.value) in (int, float):
            return numero(ast.get_source_segment(fuente, nodo))
        if isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, (ast.UAdd, ast.USub)):
            x = evaluar(nodo.operand)
            return x if isinstance(nodo.op, ast.UAdd) else _binaria(ast.Mult(), Fraction(-1), x)
        if isinstance(nodo, ast.BinOp):
            a, b = evaluar(nodo.left), evaluar(nodo.right)
            op = nodo.op
            if isinstance(op, (ast.MatMult, ast.Mod)) and all(isinstance(x, list) for x in (a, b)):
                nombre = "punto" if isinstance(nodo.op, ast.MatMult) else "cruz"
                valor, regla = _funcion(nombre, [a, b])
            else:
                if isinstance(op, (ast.MatMult, ast.Mod)):
                    op = ast.Mult()
                valor = _binaria(op, a, b)
                signo = {ast.Add: "+", ast.Sub: "-", ast.Mult: r"\cdot ", ast.Div: "/", ast.Pow: "^"}[type(op)]
                regla = (rf"\left({valor_latex(a)}\right)^{{{valor_latex(b)}}}" if isinstance(op, ast.Pow)
                         else rf"\left({valor_latex(a)}\right){signo}\left({valor_latex(b)}\right)")
                nombre = {ast.Add: "Suma", ast.Sub: "Resta", ast.Mult: "Producto", ast.Div: "División", ast.Pow: "Potencia"}[type(op)]
        elif isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id in FUNCIONES and not nodo.keywords:
            nombre = nodo.func.id
            if len(nodo.args) != FUNCIONES[nombre]:
                raise ValueError(f"{nombre} requiere {FUNCIONES[nombre]} argumento(s).")
            valor, regla = _funcion(nombre, [evaluar(x) for x in nodo.args])
        else:
            raise ValueError("La expresión contiene una operación que no está disponible.")
        valores = valor if isinstance(valor, list) else [valor]
        for x in valores:
            if (type(x) is float and not math.isfinite(x)) or (isinstance(x, Fraction) and
                    max(x.numerator.bit_length(), x.denominator.bit_length()) > 4096):
                raise ValueError("La expresión excede el rango numérico admitido.")
        unidad = r"^\circ" if nombre == "angulo" else ""
        pasos.append(ficha(nombre.capitalize(), regla + _exactitud(valor) + valor_latex(valor) + unidad))
        return valor

    try:
        arbol = ast.parse(fuente, mode="eval")
        valor = evaluar(arbol.body)
        angulo = isinstance(arbol.body, ast.Call) and isinstance(arbol.body.func, ast.Name) and arbol.body.func.id == "angulo"
        return valor, pasos, _exactitud(valor) + valor_latex(valor) + (r"^\circ" if angulo else "")
    except (SyntaxError, OverflowError):
        raise ValueError("Revisa los operadores, paréntesis y magnitud de la expresión.") from None
