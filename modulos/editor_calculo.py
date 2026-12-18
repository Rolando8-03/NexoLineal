"""Operaciones del editor libre. La entrada matemática se interpreta en Python."""
import ast
import math
import re

import mpmath
import sympy as sp
from sympy.calculus.util import continuous_domain
from sympy.integrals.manualintegrate import integral_steps
from sympy.integrals.risch import NonElementaryIntegral

from calculo_basico import ejecutar_calculo
from espacios_lineales import aplicar, columnas, ficha, lineal, mat, numero, validar_base, vec
from modulos.calculo_avanzado import derivadas_parciales, edo_analitica, edo_numerica, integral_multiple
from modulos.expresiones_seguras import ExpresionSegura, X, normalizar_notacion
from modulos.metodos_numericos import convertir_base, muestrear_funcion

_ATOMO = r"\{([^{}]+)\}|([+-]?(?:\d+(?:\.\d+)?|\\infty|∞|inf|pi))"


def latex(expr):
    return sp.latex(expr, ln_notation=True)


def _partes(texto, separador=","):
    """Separa argumentos manteniendo los paréntesis y corchetes internos."""
    partes, nivel, inicio = [], 0, 0
    for i, caracter in enumerate(texto):
        if caracter in "([{":
            nivel += 1
        elif caracter in ")]}":
            nivel -= 1
        elif caracter == separador and nivel == 0:
            partes.append(texto[inicio:i].strip())
            inicio = i+1
    return partes+[texto[inicio:].strip()]


def _llamada(texto, nombres):
    m = re.fullmatch(rf"(?:{nombres})\s*\((.*)\)", texto, re.I | re.S)
    return _partes(m[1]) if m else None


def _argumento(texto):
    texto = texto.strip()
    if texto.startswith("(") and texto.endswith(")") and _balanceado(texto[1:-1]):
        return texto[1:-1]
    return texto


def _balanceado(texto):
    nivel = 0
    for c in texto:
        nivel += (c == "(") - (c == ")")
        if nivel < 0:
            return False
    return nivel == 0


def _funcion(texto, permitir_x=True):
    texto = re.sub(r"\\?log\s*_\{([0-9]{1,3})\}", r"log_\1", texto)
    texto = re.sub(r"\\?log_([0-9]{1,3})\s*\{([^{}]+)\}", r"log(\2,\1)", texto)
    return ExpresionSegura(texto, permitir_x, log_decimal=True)


def _real(texto, infinito=False):
    t = str(texto).strip().replace(" ", "").replace("−", "-").replace(r"\infty", "inf").replace("∞", "inf").lower()
    if infinito and t in {"inf", "+inf", "-inf"}:
        return -sp.oo if t[0] == "-" else sp.oo
    f = _funcion(texto, False)
    f.evaluar()
    v = sp.simplify(f.simbolica)
    if v.is_real is not True or v.is_finite is not True:
        raise ValueError("El punto o límite debe ser un número real.")
    return v


def _finito(v):
    y = float(v)
    if not math.isfinite(y):
        raise ValueError("El valor queda fuera del rango de la gráfica.")
    return y


def _salida(titulo, latex, pasos, *, grafica=None, texto="", valor=None):
    return dict(titulo=titulo, latex=latex, pasos=pasos, grafica=grafica or [],
                texto=texto, valor=valor)


def _dominio(f):
    dominio = f.dominio_real()
    if dominio is None:
        return ficha("Dominio", nota="El motor no pudo certificar todo el dominio real.")
    return ficha("Dominio real", r"D_f=" + latex(dominio))


def _serie(nombre, segmentos, tipo="linea"):
    return dict(nombre=nombre, segmentos=segmentos, tipo=tipo)


def _rango(*puntos):
    valores = [_finito(p) for p in puntos if p is not None and p.is_finite is True]
    if not valores:
        return -5, 5
    a, b = min(valores), max(valores)
    margen = min(max((b-a)*.18, 1), 10)
    return a-margen, b+margen


def _rango_funcion(f, punto=None):
    if punto is not None:
        return _rango(punto)
    dominio = f.dominio_real()
    candidatos = dominio.args if isinstance(dominio, sp.Union) else [dominio]
    cotas = []
    for p in candidatos:
        if isinstance(p, sp.Interval):
            if p.start < 5 and p.end > -5:
                return -5, 5
            cotas.append(p.start if p.start >= 5 else p.end)
        elif isinstance(p, sp.FiniteSet):
            cotas.extend(p)
    if cotas:
        cerca = _finito(min(cotas, key=lambda x: abs(x)))
        margen = max(5, 32*math.ulp(cerca))
        return cerca-margen, cerca+margen
    return -5, 5


def _muestras(f, a, b, **opciones):
    try:
        return muestrear_funcion(f, a, b, puntos=321, **opciones)[3]
    except (ArithmeticError, TypeError, ValueError):
        return []


def _dominio_derivada(f, derivada, a, b):
    tramo = sp.Interval(sp.Rational(str(a)), sp.Rational(str(b)))
    dominio = f.dominio_real(sp.Interval(tramo.start-1, tramo.end+1))
    if dominio is None:
        return None
    dominio = dominio.interior & tramo
    try:
        dominio = continuous_domain(derivada, X, dominio)
    except (NotImplementedError, TypeError, ValueError):
        # SymPy no da el dominio de sign; se revisan sus puntos de cambio.
        pass
    for modulo in f.simbolica.atoms(sp.Abs):
        ceros = sp.solveset(modulo.args[0], X, domain=tramo)
        if isinstance(ceros, sp.FiniteSet):
            for cero in ceros:
                if _pendiente(f, derivada, cero) is None:
                    dominio -= sp.FiniteSet(cero)
    return dominio


def _pendiente(f, derivada, punto):
    dominio = f.dominio_real(sp.Interval(punto-1, punto+1))
    if dominio is not None and dominio.contains(punto) == sp.S.false:
        return None
    valor = derivada.subs(X, punto)
    if dominio is not None and dominio.interior.contains(punto) == sp.S.false:
        return None
    if f.simbolica.has(sp.Abs) or valor.is_finite is not True or valor.is_real is not True:
        y = f.simbolica.subs(X, punto)
        if y.is_real is not True or y.is_finite is not True:
            return None
        cociente = (f.simbolica-y)/(X-punto)
        izq, der = (_limite(cociente, punto, lado) for lado in ("-", "+"))
        return izq if izq is not None and izq == der and izq.is_finite is True else None
    return valor


def _reglas_derivada(f):
    pasos = []

    def visitar(n):
        if X not in f._simbolo(n, True, 0).free_symbols:
            return
        if isinstance(n, ast.BinOp):
            u, v = (f._simbolo(t, True, 0) for t in (n.left, n.right))
            reglas = {
                ast.Add: ("Regla de la suma", r"(u+v)'=u'+v'"),
                ast.Sub: ("Regla de la resta", r"(u-v)'=u'-v'"),
                ast.Mult: ("Regla del producto", r"(uv)'=u'v+uv'"),
                ast.Div: ("Regla del cociente", r"\left(\frac{u}{v}\right)'=\frac{u'v-uv'}{v^2}"),
                ast.Pow: ("Regla de la potencia y cadena", r"(u^n)'=nu^{n-1}u'") if X not in v.free_symbols
                         else ("Derivada de una exponencial", r"(a^v)'=a^v\ln(a)v'"),
            }
            titulo, formula = reglas[type(n.op)]
            pasos.append(ficha(titulo, formula, rf"u={latex(u)},\quad v={latex(v)},\quad u'={latex(sp.diff(u,X))},\quad v'={latex(sp.diff(v,X))}"))
            visitar(n.left)
            visitar(n.right)
        elif isinstance(n, ast.Call):
            u = f._simbolo(n.args[0], True, 0)
            g = f._simbolo(n, True, 0)
            pasos.append(ficha("Regla de la cadena", r"(g\circ u)'=g'(u)u'",
                               rf"u={latex(u)},\quad u'={latex(sp.diff(u,X))},\quad \frac{{d}}{{dx}}\left({latex(g)}\right)={latex(sp.diff(g,X))}"))
            visitar(n.args[0])
        elif isinstance(n, ast.UnaryOp):
            visitar(n.operand)
        elif isinstance(n, ast.Name):
            pasos.append(ficha("Derivada de la variable", r"\frac{d}{dx}x=1"))

    visitar(f.arbol)
    return list({(p["titulo"], tuple(p["formulas"])): p for p in pasos}.values())


def _derivada(f, punto):
    d_raw = sp.diff(f.simbolica, X)
    derivada = sp.simplify(d_raw)
    a, b = _rango_funcion(f, punto)
    dominio_d = _dominio_derivada(f, derivada, a, b)
    pasos = [_dominio(f), *_reglas_derivada(f), ficha("Simplificación", rf"f'(x)={latex(d_raw)}={latex(derivada)}")]
    if dominio_d is not None:
        pasos.append(ficha("Derivabilidad en el tramo mostrado", r"x\in " + latex(dominio_d),
                           nota="En los bordes del dominio y las esquinas la derivada bilateral requiere un examen aparte."))
    graficas = [_serie("f(x)", _muestras(f, a, b)),
                _serie("f′(x)", _muestras(f, a, b, dominio=dominio_d, evaluador=lambda x: _finito(derivada.subs(X, x))))]
    valor = None
    if punto is not None:
        m = _pendiente(f, derivada, punto)
        if m is None:
            pasos.append(ficha("Punto de evaluación", rf"x_0={latex(punto)}",
                               nota="La derivada bilateral no está definida en este punto. Revisa los límites del cociente incremental y el dominio."))
        else:
            y = f.simbolica.subs(X, punto)
            pasos.append(ficha("Pendiente y recta tangente", rf"f'({latex(punto)})={latex(m)}",
                               rf"y-{latex(y)}=\left({latex(m)}\right)\left(x-({latex(punto)})\right)"))
            xx, yy, mm = map(_finito, (punto, y, m))
            graficas += [_serie("Tangente", [[[a, yy+mm*(a-xx)], [b, yy+mm*(b-xx)]]]),
                         _serie("Punto de tangencia", [[[xx, yy]]], "punto")]
            valor = mm
    return _salida("Derivada", "f'(x)=" + latex(derivada), pasos, grafica=graficas, valor=valor)


def _limite(expr, punto, lado, *, incluir_oscilacion=False):
    try:
        valor = sp.limit(expr, X, punto, dir=lado)
        if isinstance(valor, sp.AccumBounds):
            return valor if incluir_oscilacion else None
        if valor.has(sp.Limit) or valor in (sp.zoo, sp.nan):
            return None
        return valor if valor.is_real is True or valor in (-sp.oo, sp.oo) else None
    except (ArithmeticError, TypeError, ValueError, NotImplementedError):
        return None


def _lateral(f, punto, lado):
    superior = lado == "+"
    region = sp.Interval.open(punto, punto+1) if superior else sp.Interval.open(punto-1, punto)
    dominio = f.dominio_real(region)
    if dominio is not None and dominio.closure.contains(punto) == sp.S.false:
        return None, "No hay puntos del dominio real que se acerquen por este lado."
    v = _limite(f.simbolica, punto, lado, incluir_oscilacion=True)
    if isinstance(v, sp.AccumBounds):
        return None, "El límite lateral no existe por oscilación."
    if v is not None:
        return v, ""
    if punto.is_finite and dominio is not None and dominio.closure.contains(punto) is sp.S.true:
        return None, "El límite lateral no existe o el motor no pudo determinarlo."
    return None, "No se pudo determinar el límite lateral."


def _resolver_limite(f, punto, lado):
    if punto in (-sp.oo, sp.oo):
        lado = "+" if punto == -sp.oo else "-"
        v = _limite(f.simbolica, punto, lado)
        pasos = [_dominio(f), ficha("Comportamiento al infinito",
                    rf"\lim_{{x\to {latex(punto)}}} {latex(f.simbolica)}" + ("="+latex(v) if v is not None else ""),
                    nota="Se examina el comportamiento al crecer la magnitud de x en la dirección indicada.")]
        a, b = (-20, -1) if punto == -sp.oo else (1, 20)
    else:
        laterales = {direccion: _lateral(f, punto, direccion) for direccion in ("-", "+")}
        izq, der = (laterales[dir_][0] for dir_ in ("-", "+"))
        v = laterales[lado][0] if lado else (izq if izq is not None and izq == der else None)
        pasos = [_dominio(f)]
        y = f.simbolica.subs(X, punto)
        dominio = f.dominio_real()
        if dominio is not None and dominio.contains(punto) == sp.S.true and y.is_real and y.is_finite:
            pasos.append(ficha("Sustitución en el punto", rf"f({latex(punto)})={latex(y)}",
                               nota="Compara este valor con los límites laterales."))
        else:
            pasos.append(ficha("Sustitución no aplicable", nota="Se analiza el comportamiento al acercarse al punto."))
        simplificada = sp.cancel(f.simbolica) if f.simbolica.is_rational_function(X) else f.simbolica
        if simplificada != f.simbolica:
            pasos.append(ficha("Simplificación fuera del punto",
                               rf"{latex(f.simbolica)}={latex(simplificada)}",
                               nota="Se conservan las restricciones del dominio original."))
        for direccion, nombre in (("-", "Izquierda"), ("+", "Derecha")):
            lateral, nota = laterales[direccion]
            pasos.append(ficha(nombre, rf"\lim_{{x\to {latex(punto)}^{{{direccion}}}}}{latex(simplificada)}" +
                               ("="+latex(lateral) if lateral is not None else ""), nota=nota))
        a, b = _rango(punto)
    sufijo = rf"^{{{lado}}}" if lado and punto.is_finite else ""
    formula = rf"\lim_{{x\to {latex(punto)}{sufijo}}}{latex(f.simbolica)}"
    mensaje = ""
    if v is None:
        if punto.is_finite and not lado and izq is not None and der is not None and izq != der:
            mensaje = "El límite bilateral no existe porque los límites laterales son distintos."
        elif punto.is_finite and any(
            "por oscilación" in nota for _, nota in ([laterales[lado]] if lado else laterales.values())
        ):
            mensaje = "El límite no existe por oscilación."
        elif punto.is_finite and not lado and any("No hay puntos" in nota for _, nota in laterales.values()):
            mensaje = "El límite bilateral no existe en el dominio real."
        else:
            mensaje = "El motor no pudo establecer un valor para el límite."
    return _salida("Límite", formula + ("=" + latex(v) if v is not None else ""), pasos,
                   texto=mensaje, grafica=[_serie("f(x)", _muestras(f, a, b))])


def _reglas_integral(regla):
    nombre = type(regla).__name__
    if nombre == "AlternativeRule":
        return _reglas_integral(regla.alternatives[0])
    if regla.contains_dont_know():
        return []
    g, x, valor = regla.integrand, regla.variable, regla.eval()
    titulo, formulas = {
        "AddRule": ("Linealidad de la integral", []),
        "ConstantTimesRule": ("Extraer el factor constante", [rf"c={latex(getattr(regla, 'constant', 1))}"]),
        "PowerRule": ("Regla de la potencia", [r"\int x^n\,dx=\frac{x^{n+1}}{n+1},\quad n\ne-1"]),
        "ReciprocalRule": ("Primitiva logarítmica", [r"\int\frac{1}{x}\,dx=\ln|x|+C,\quad x\ne0"]),
        "URule": ("Sustitución", [rf"u={latex(getattr(regla, 'u_func', x))},\quad du=\left({latex(sp.diff(getattr(regla, 'u_func', x), x))}\right)\,d{latex(x)}"]),
        "PartsRule": ("Integración por partes", [r"\int u\,dv=uv-\int v\,du", rf"u={latex(getattr(regla, 'u', x))},\quad dv={latex(getattr(regla, 'dv', 1))}\,d{latex(x)}"]),
        "RewriteRule": ("Reescritura del integrando", []),
        "ErfRule": ("Función especial erf", [r"\operatorname{erf}(x)=\frac{2}{\sqrt{\pi}}\int_0^x e^{-t^2}\,dt"]),
        "SinRule": ("Primitiva del seno", []),
        "CosRule": ("Primitiva del coseno", []),
        "ExpRule": ("Primitiva exponencial", []),
    }.get(nombre, ("Primitiva del término", []))
    paso = ficha(titulo, *formulas, rf"\int {latex(g)}\,d{latex(x)}={latex(_log_real(valor))}")
    hijos = getattr(regla, "substeps", ())
    if hasattr(regla, "substep"):
        hijos = [regla.substep]
    if nombre == "PartsRule":
        hijos = [p for p in (regla.v_step, regla.second_step) if p is not None]
    return [paso, *(p for hijo in hijos for p in _reglas_integral(hijo))]


def _log_real(expr):
    return expr.replace(lambda v: v.func is sp.log and v.args[0].is_real is True,
                        lambda v: sp.log(sp.Abs(v.args[0])))


def _impropia(f, primitiva, componentes):
    total, pasos = sp.S.Zero, []
    for inter in componentes:
        a, b = inter.start, inter.end
        if primitiva is not None:
            fa = _limite(primitiva, a, "+") if inter.left_open else primitiva.subs(X, a)
            fb = _limite(primitiva, b, "-") if inter.right_open else primitiva.subs(X, b)
            for p, v, lado, abierto in ((a, fa, "+", inter.left_open), (b, fb, "-", inter.right_open)):
                if abierto:
                    pasos.append(ficha("Límite en un extremo impropio",
                                       rf"\lim_{{x\to {latex(p)}{'^'+lado if p.is_finite else ''}}} F(x)"
                                       + ("="+latex(v) if v is not None else "")))
            if fa is not None and fb is not None:
                if any(v in (-sp.oo, sp.oo) for v in (fa, fb)):
                    return "divergente", None, pasos
                total += fb-fa
                continue
        v = sp.integrate(f.simbolica, (X, a, b))
        if v in (-sp.oo, sp.oo):
            return "divergente", None, pasos
        if v.has(sp.Integral) or v.is_finite is not True or v.is_real is not True:
            return "indeterminada", None, pasos
        pasos.append(ficha("Valor del tramo", rf"\int_{{{latex(a)}}}^{{{latex(b)}}}{latex(f.simbolica)}\,dx={latex(v)}"))
        total += v
    return "exacta", sp.simplify(total), pasos


def _integral(f, limites):
    pasos = [_dominio(f)]
    integrando = sp.factor_terms(sp.simplify(f.simbolica))
    regla = integral_steps(integrando, X)
    primitiva_raw = regla.eval()
    no_elemental = False
    if primitiva_raw.has(sp.Integral) or primitiva_raw.has(sp.erf, sp.erfi, sp.Ei, sp.Si, sp.Ci):
        certificado = sp.integrate(integrando, X, risch=True)
        no_elemental = certificado.has(NonElementaryIntegral)
    primitiva = None if primitiva_raw.has(sp.Integral) else sp.simplify(_log_real(primitiva_raw))
    if primitiva is not None:
        pasos.extend(_reglas_integral(regla))
        pasos.append(ficha("Comprobación por derivación", rf"\frac{{d}}{{dx}}\left({latex(primitiva)}\right)={latex(sp.diff(primitiva,X))}"))
    if no_elemental:
        pasos.append(ficha("Primitiva no elemental", nota="El algoritmo de Risch certifica un término sin primitiva elemental."))
    if limites is None:
        a, b = _rango_funcion(f)
        graficas = [_serie("Integrando", _muestras(f, a, b))]
        if primitiva is not None:
            graficas.append(_serie("Primitiva con C = 0", _muestras(f, a, b, evaluador=lambda x: _finito(primitiva.subs(X, x)))))
            return _salida("Integral indefinida", rf"\int {latex(f.simbolica)}\,dx={latex(primitiva)}+C", pasos,
                           grafica=graficas, texto="La constante puede ser distinta en cada intervalo del dominio.")
        return _salida("Integral indefinida", rf"\int {latex(f.simbolica)}\,dx", pasos, grafica=graficas,
                       texto=("No existe una primitiva elemental." if no_elemental else "El motor no encontró una primitiva para esta expresión."))

    a, b = limites
    inicio, fin = min(a, b), max(a, b)
    orientacion = 1 if a <= b else -1
    cuadro = _rango(a, b)
    if not a.is_finite and not b.is_finite:
        cuadro = (-10, 10)
    elif not inicio.is_finite:
        cuadro = (_finito(fin)-10, _finito(fin)+1)
    elif not fin.is_finite:
        cuadro = (_finito(inicio)-1, _finito(inicio)+10)
    graficas = [_serie("Integrando", _muestras(f, *cuadro))]
    formula = rf"\int_{{{latex(a)}}}^{{{latex(b)}}}{latex(f.simbolica)}\,dx"
    if a == b:
        if a.is_finite and f.dominio_real(sp.FiniteSet(a)) == sp.FiniteSet(a):
            return _salida("Integral definida", formula+"=0", pasos, grafica=graficas, valor=0)
        return _salida("Integral definida", formula, pasos, grafica=graficas,
                       texto="El extremo común debe ser finito y pertenecer al dominio.")
    intervalo = sp.Interval(inicio, fin)
    dominio = f.dominio_real(intervalo)
    if dominio is None or intervalo.is_subset(dominio.closure) is not True:
        return _salida("Integral definida", formula, pasos, grafica=graficas,
                       texto="El intervalo contiene tramos fuera del dominio real o el dominio no pudo certificarse.")
    l, r = max(cuadro[0], float(inicio)), min(cuadro[1], float(fin))
    if l < r:
        graficas.append(_serie("Área con signo", _muestras(f, l, r), "area" if orientacion == 1 else "area-invertida"))
    pasos.append(ficha("Lectura del área", nota="Se suma el área por encima del eje y se resta el área por debajo." +
                       (" El orden invertido de los límites cambia el signo del total." if orientacion < 0 else "")))
    operador = "="
    if dominio != intervalo or not (a.is_finite and b.is_finite):
        partes = list(dominio.args) if isinstance(dominio, sp.Union) else [dominio]
        componentes = sorted((p for p in partes if isinstance(p, sp.Interval)), key=lambda p: p.start)
        pasos.append(ficha("Integral impropia", nota="Se parte el dominio en tramos y se exige que cada límite converja por separado."))
        estado, valor, desarrollo = _impropia(f, primitiva, componentes)
        pasos.extend(desarrollo)
        if estado != "exacta":
            mensaje = ("La integral impropia diverge." if estado == "divergente" else
                       "El motor no pudo determinar la convergencia de la integral impropia.")
            return _salida("Integral impropia", formula, pasos, grafica=graficas, texto=mensaje)
        valor *= orientacion
    elif primitiva is not None:
        fa, fb = (primitiva.subs(X, p) for p in (a, b))
        valor = sp.simplify(fb-fa)
        pasos.append(ficha("Evaluar la primitiva en los extremos",
                           rf"F({latex(b)})-F({latex(a)})=\left({latex(fb)}\right)-\left({latex(fa)}\right)={latex(valor)}"))
    else:
        g = sp.lambdify(X, f.simbolica, "mpmath")
        aproximaciones = []
        for dps in (35, 55):
            with mpmath.workdps(dps):
                aproximaciones.append(mpmath.quad(g, [mpmath.mpf(str(p.evalf(dps))) for p in (a, b)]))
        with mpmath.workdps(55):
            valor = sp.Float(mpmath.nstr(aproximaciones[-1], 19), 19)
            diferencia = mpmath.nstr(abs(aproximaciones[-1]-aproximaciones[0]), 5)
        operador = r"\approx "
        pasos.append(ficha("Cuadratura tanh-sinh", nota="Se usaron 35 y 55 dígitos de trabajo. "
                           f"Diferencia entre ejecuciones: {diferencia}. Es una estimación de precisión."))
    if valor.is_finite is not True or valor.is_real is not True:
        return _salida("Integral definida", formula, pasos, grafica=graficas,
                       texto="No se pudo obtener un valor real finito.")
    return _salida("Integral definida", formula+operador+latex(valor), pasos,
                   grafica=graficas, valor=float(valor) if abs(valor) < 1e308 else None)


def _base_vectorial(args):
    if len(args) != 3:
        raise ValueError("Escribe basevec([coordenadas], [[vectores de origen]], [[vectores de destino]]).")

    def vector(cadena):
        if not re.fullmatch(r"\[[^\[\]]+\]", cadena):
            raise ValueError("Encierra cada vector en corchetes y separa sus componentes con comas.")
        componentes = _partes(cadena[1:-1])
        if not 1 <= len(componentes) <= 6:
            raise ValueError("Usa vectores de una a seis componentes.")
        return [numero(c) for c in componentes]

    coords = vector(args[0])
    bases, n = [], len(coords)
    for nombre, texto in zip(("origen", "destino"), args[1:]):
        if not texto.startswith("[") or not texto.endswith("]"):
            raise ValueError("Encierra cada lista de vectores de base entre corchetes.")
        vectores = [vector(v) for v in _partes(texto[1:-1])]
        if any(len(v) != n for v in vectores):
            raise ValueError(f"Cada vector de la base de {nombre} debe tener {n} componentes.")
        validar_base(vectores, n, "base de " + nombre)
        bases.append(columnas(vectores))
    B, C = bases
    v = aplicar(B, coords)
    reduccion = lineal(C, v)
    salida = reduccion["particular"]
    comprobacion = aplicar(C, salida)
    pasos = [ficha("Matrices con los vectores como columnas", "B="+mat(B), "C="+mat(C)),
             ficha("Reconstruir el vector", "v=B[v]_B="+mat(B)+vec(coords)+"="+vec(v)),
             ficha("Resolver las coordenadas en la base destino", r"\left[C\mid v\right]="+
                   mat([fila+[vi] for fila, vi in zip(C, v)], n)+r"\ \longrightarrow\ "+mat(reduccion["rref"], n)),
             ficha("Verificar el vector reconstruido", "C[v]_C="+mat(C)+vec(salida)+"="+vec(comprobacion))]
    return _salida("Cambio de base vectorial", "[v]_C="+vec(salida), pasos)


def _base_numerica(valor, origen, destino):
    if any(not re.fullmatch(r"\d{1,2}", k) for k in (origen, destino)):
        raise ValueError("Indica las bases como enteros entre 2 y 36.")
    r = convertir_base(valor, int(origen), int(destino))
    signo = "-" if r["negativo"] else ""
    terminos = "+".join(rf"{f['digito']}\cdot {origen}^{{{f['potencia']}}}" for f in r["filas"])
    pasos = [ficha("Descomponer según la posición",
                   rf"\left({r['origen']}\right)_{{{origen}}}={signo}\left({terminos}\right)={r['decimal']}")]
    pasos.extend(ficha("Dividir por la base destino",
                      rf"{q['dividendo']}={destino}\cdot {q['cociente']}+{q['resto']}",
                      nota=f"El residuo corresponde al dígito {q['simbolo']}.") for q in r["divisiones"])
    pasos.append(ficha("Leer los residuos de abajo hacia arriba", rf"\left({r['destino']}\right)_{{{destino}}}"))
    texto = f"{r['destino']} (base {destino})"
    return _salida("Cambio de base numérica", rf"\left({r['origen']}\right)_{{{origen}}}=\left({r['destino']}\right)_{{{destino}}}", pasos, texto=texto)


def _despachar_operador(texto, datos):
    m = re.match(r"^(?:d\s*/\s*dx|\\frac\s*\{d\}\s*\{dx\}|derivada|derivar)\s*(.*)$", texto, re.I | re.S)
    if m:
        partes = _partes(m[1], "@")
        if len(partes) == 1:
            partes = _partes(_argumento(partes[0]))
        if len(partes) > 2:
            raise ValueError("Usa d/dx(f) @ punto.")
        t = partes[1] if len(partes) == 2 else datos.get("punto", "")
        punto = _real(re.sub(r"^x\s*=\s*", "", t.strip())) if str(t).strip() else None
        return _derivada(_funcion(_argumento(partes[0])), punto)

    m = re.match(r"^(?:∫|\\int(?=_|\b)|integral\b|integrar\b|int(?=_|\b))\s*(.*)$", texto, re.I | re.S)
    if m:
        expresion = re.sub(r"d\s*x\s*$", "", m[1]).strip()
        expresion = re.sub(r"(?:\\\\[,!; ]\s*)+$", "", expresion)
        cota = re.match(rf"^_\s*(?:{_ATOMO})\s*\^\s*(?:{_ATOMO})\s*(.*)$", expresion, re.S)
        if cota:
            inferior, superior = cota[1] or cota[2], cota[3] or cota[4]
            expresion = cota[5]
        else:
            partes = _partes(_argumento(expresion))
            if len(partes) not in (1, 3):
                raise ValueError("Usa integral(f) o integral(f, inferior, superior).")
            expresion = partes[0]
            inferior, superior = partes[1:] if len(partes) == 3 else (datos.get("inferior", ""), datos.get("superior", ""))
        if bool(inferior) != bool(superior):
            raise ValueError("Indica ambos límites de integración.")
        limites = (_real(inferior, True), _real(superior, True)) if inferior else None
        return _integral(_funcion(_argumento(expresion)), limites)

    m = re.match(r"^(?:lim\b|lim(?=_)|\\lim|límite\b)\s*(.*)$", texto, re.I | re.S)
    if m:
        resto = m[1].replace(r"\to", "→").replace(r"\rightarrow", "→").replace("->", "→").replace("−", "-")
        resto = re.sub(r"\^\{([+-])\}|\^([+-])", lambda c: c[1] or c[2], resto)
        latex = re.fullmatch(r"_\{\s*(x\s*→[^{}]+)\}\s*(.*)", resto, re.S)
        partes = list(latex.groups()) if latex else _partes(_argumento(resto))
        if len(partes) == 1:
            teclado = re.fullmatch(r"(x\s*→\s*\S+)\s+(\S.*)", resto, re.S)
            partes = list(teclado.groups()) if teclado else partes
        if len(partes) != 2 or not re.match(r"^x\s*→", partes[0]):
            raise ValueError("Usa lim(x->0+, f) o lim(x->0, f).")
        t = partes[0].split("→", 1)[1].strip()
        lado = t[-1] if t and t[-1] in "+-" else ""
        return _resolver_limite(_funcion(_argumento(partes[1])), _real(t[:-1] if lado else t, True), lado)
    return None


def ejecutar_editor(datos):
    texto = str(datos.get("expresion", "")).strip()
    if not texto or len(texto) > 1700:
        raise ValueError("Escribe una expresión de hasta 1700 caracteres.")
    modo = datos.get("modo_avanzado", "")
    if modo:
        operacion = {"parcial": derivadas_parciales, "integral2": integral_multiple,
                     "integral3": integral_multiple, "edo": edo_analitica,
                     "edo_numerica": edo_numerica}.get(modo)
        if operacion is None:
            raise ValueError("El modo de cálculo no existe.")
        titulo, resultado, pasos, grafica = operacion({**datos, "expresion": texto})
        return _salida(titulo, resultado, pasos, grafica=grafica)
    operador = _despachar_operador(texto, datos)
    if operador is not None:
        return operador
    args = _llamada(texto, "basevec")
    if args is not None:
        return _base_vectorial(args)
    args = _llamada(texto, "base|convertir")
    if args is not None:
        if len(args) != 3:
            raise ValueError("Usa base(número, base de origen, base de destino).")
        return _base_numerica(*args)
    for nombre, origen, destino in (("binario", "2", "10"), ("decimal", "10", "2")):
        args = _llamada(texto, nombre)
        directo = re.fullmatch(rf"{nombre}\s+([+-]?\d+)", texto, re.I)
        if directo:
            args = [directo[1]]
        if args is not None:
            if len(args) != 1:
                raise ValueError(f"Usa {nombre}(número).")
            return _base_numerica(args[0], origen, destino)

    trigonometria = re.search(r"\b(?:sin|cos|tan|asin|acos|atan)\s*\(", texto)
    requiere_grados = datos.get("grados") and trigonometria and not re.search(r"\bx\b", texto)
    if re.search(r"\b(?:Ans|factorial)\b", texto) or requiere_grados:
        r = ejecutar_calculo({**datos, "accion": "basica", "expresion": normalizar_notacion(texto)})
        valor = float(r["valor"])
        return _salida("Resultado", latex(sp.Rational(r["exacto"])) if r["exacto"] else r["valor"],
                       [], texto=r["exacto"] or r["valor"], valor=valor)
    f = _funcion(texto)
    prefijo = []
    titulo = "Logaritmo" if re.search(r"\b(log(?:_[0-9]+)?|log10|ln)\s*\(", f.texto) else "Función"
    nombre = f.arbol.func.id if isinstance(f.arbol, ast.Call) else ""
    if nombre.startswith("log_") or (nombre == "log" and len(f.arbol.args) == 2):
        u = f._simbolo(f.arbol.args[0], True, 0)
        b = sp.Integer(nombre[4:]) if nombre.startswith("log_") else f._simbolo(f.arbol.args[1], True, 0)
        prefijo.append(ficha("Cambio de base del logaritmo", r"\log_b(u)=\frac{\ln u}{\ln b}",
                             rf"u={latex(u)},\quad b={latex(b)},\quad \frac{{\ln\left({latex(u)}\right)}}{{\ln\left({latex(b)}\right)}}",
                             nota="El argumento debe ser positivo y la base positiva y distinta de 1."))
    elif nombre in ("ln", "log", "log10"):
        u = f._simbolo(f.arbol.args[0], True, 0)
        operador = r"\ln" if nombre == "ln" else r"\log_{10}"
        prefijo.append(ficha("Restricción del logaritmo",
                             rf"{operador}\left({latex(u)}\right),\quad {latex(u)}>0"))
    if re.search(r"\bx\b", f.texto):
        return _salida(titulo, "f(x)="+latex(f.simbolica), prefijo+[_dominio(f)],
                       grafica=[_serie("f(x)", _muestras(f, *_rango_funcion(f)))])
    f.evaluar()
    exacto = sp.simplify(f.simbolica)
    lhs = latex(f.simbolica)
    pasos = prefijo + [ficha("Evaluar y simplificar", lhs+"="+latex(exacto))]
    return _salida("Logaritmo" if titulo == "Logaritmo" else "Resultado", latex(exacto), pasos,
                   texto=str(exacto), valor=_finito(exacto))
