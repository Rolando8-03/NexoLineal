"""Operaciones adicionales del editor, sin alterar las operaciones existentes."""
import math
import re

import sympy as sp
from sympy.calculus.util import continuous_domain, function_range

from espacios_lineales import ficha
from modulos.expresiones_seguras import ExpresionSegura, X

Y, Z = sp.symbols("y z", real=True)
VARIABLES = {"x": X, "y": Y, "z": Z}


def latex(expr):
    return sp.latex(expr, ln_notation=True)


def expresion(texto, variables=None):
    return ExpresionSegura(texto, variables=VARIABLES if variables is None else variables,
                           log_decimal=True)


def real(expr, nombre):
    expr = sp.simplify(expr)
    if expr.is_real is not True or expr.is_finite is not True:
        raise ValueError(f"{nombre} debe ser real y finito.")
    return expr


def comprobar_dominio(f, punto):
    for denominador in f.denominadores:
        if real(denominador.subs(punto), "El denominador") == 0:
            raise ValueError("El denominador es cero en el punto indicado.")
    for restriccion in f.restricciones:
        real(restriccion.subs(punto), "La función en el punto indicado")


def muestra(funcion, *argumentos):
    try:
        numero = float(funcion(*argumentos))
        return numero if math.isfinite(numero) else None
    except (ArithmeticError, TypeError, ValueError):
        return None


def puntos_entre(a, b, cantidad=33):
    posiciones = [i/(cantidad-1) for i in range(cantidad)]
    return [(1-t)*a+t*b for t in posiciones]


def superficie(f, variables, nombre):
    if len(variables) != 2:
        return []
    u, v = variables
    funcion = sp.lambdify((u,v), f.simbolica, "math")
    restricciones = [sp.lambdify((u,v), d, "math") for d in f.denominadores]
    eje = puntos_entre(-4, 4)
    filas = [[[a,b,muestra(funcion,a,b) if all(muestra(d,a,b) not in (None,0) for d in restricciones)
               else None] for a in eje] for b in eje]
    return [{"nombre":nombre, "tipo":"superficie", "segmentos":filas, "ejes":[str(u),str(v),"f"]}]


def region(limites):
    exterior, a, b = limites[-1]
    medio, c, d = limites[-2]
    valores_a_b = [muestra(float, limite) for limite in (a,b)]
    if any(v is None for v in valores_a_b):
        return []
    intervalo = puntos_entre(*valores_a_b)
    desde, hasta = [sp.lambdify(exterior, l, "math") for l in (c,d)]
    bordes = [[muestra(f,u) for u in intervalo] for f in (desde,hasta)]
    if any(v is None for borde in bordes for v in borde):
        return []
    if len(limites) == 2:
        base, techo = [[list(p) for p in zip(intervalo,borde)] for borde in bordes]
        return [{"nombre":"Región de integración", "tipo":"region",
                 "segmentos":[base+techo[::-1]+base[:1]], "ejes":[str(exterior),str(medio)]}]

    interior, e, f = limites[0]
    cotas = [sp.lambdify((exterior,medio), l, "math") for l in (e,f)]
    malla = [[[u,v] for v in puntos_entre(lo,hi)] for u,lo,hi in zip(intervalo,*bordes)]
    ejes = [str(exterior),str(medio),str(interior)]
    superficies = []
    alturas = [[[p+[muestra(cota,*p)] for p in fila] for fila in malla] for cota in cotas]
    for nombre, altura in zip(("Límite inferior","Límite superior"),alturas):
        superficies.append({"nombre":nombre, "tipo":"superficie", "segmentos":altura, "ejes":ejes})
    for i, lado in enumerate((lambda grid: grid[0], lambda grid: grid[-1],
                              lambda grid: [fila[0] for fila in grid], lambda grid: [fila[-1] for fila in grid])):
        superficies.append({"nombre":f"Frontera {i+1}", "tipo":"superficie",
                            "segmentos":[lado(altura) for altura in alturas], "ejes":ejes})
    return superficies


def curva_solucion(solucion, inicial, originales, d1):
    if solucion.free_symbols - {X}:
        return []
    centro = muestra(float, inicial[0]) if inicial else 0
    if centro is None:
        return []
    funcion, pendiente = [sp.lambdify(X, expr, "math") for expr in (solucion, solucion.diff(X))]
    dominios = [sp.lambdify((X,Y,d1), expr, "math") for f in originales for expr in f.restricciones]
    denominadores = [sp.lambdify((X,Y,d1), expr, "math") for f in originales for expr in f.denominadores]
    tramos, tramo = [], []
    for x in puntos_entre(centro-4, centro+4, 161):
        y, dy = muestra(funcion,x), muestra(pendiente,x)
        if (y is not None and dy is not None and all(muestra(f,x,y,dy) is not None for f in dominios)
                and all(muestra(f,x,y,dy) not in (None,0) for f in denominadores)):
            tramo.append([x,y])
        elif tramo:
            tramos.append(tramo)
            tramo = []
    if tramo:
        tramos.append(tramo)
    return [{"nombre":"Solución y(x)", "tipo":"linea", "segmentos":tramos}]

def derivadas_parciales(datos):
    texto = datos["expresion"]
    declaracion = re.match(r"^\s*f\(([xyz,\s]+)\)\s*=\s*", texto)
    f = expresion(texto[declaracion.end():] if declaracion else texto)
    nombres = set(re.findall(r"[xyz]", declaracion[1])) if declaracion else set()
    variables = [v for n, v in VARIABLES.items() if n in nombres or v in f.simbolica.free_symbols] or [X]
    orden = str(datos.get("orden_parcial", "")).replace(" ", "").lower()
    if not re.fullmatch(r"[xyz]{0,6}", orden):
        raise ValueError("Indica hasta seis variables en orden, por ejemplo xy para derivar primero en x.")
    secuencias = [[VARIABLES[n] for n in orden]] if orden else [[v] for v in variables]
    textos = datos.get("punto_parcial", "").strip()
    punto = {}
    if textos:
        coordenadas = textos.strip("()").split(",")
        necesarias = [v for v in VARIABLES.values() if v in variables or any(v in s for s in secuencias)]
        if len(coordenadas) != len(necesarias):
            raise ValueError("Escribe las coordenadas separadas por comas en orden " +
                             ", ".join(map(str, necesarias)) + ".")
        punto = {v: real(expresion(t, {}).simbolica, "La coordenada")
                 for v, t in zip(necesarias, coordenadas)}
        comprobar_dominio(f, punto)

    pasos, resultados = [], []
    for secuencia in secuencias:
        actual = f.simbolica
        for variable in secuencia:
            derivada = sp.diff(actual, variable)
            if punto and actual.has(sp.Abs, sp.sign):
                incremento = sp.Dummy("h", real=True)
                fijo = actual.subs({k: v for k, v in punto.items() if k != variable})
                valor = fijo.subs(variable, punto[variable])
                cociente = (fijo.subs(variable, punto[variable]+incremento)-valor)/incremento
                laterales = [sp.limit(cociente, incremento, 0, dir=lado) for lado in ("-","+")]
                if laterales[0] != laterales[1] or laterales[0].is_finite is not True:
                    raise ValueError(f"La derivada respecto de {variable} no está definida en ese punto.")
            otras = [latex(v) for v in actual.free_symbols if v != variable]
            pasos.append(ficha(
                f"Derivar respecto de {variable}",
                rf"\frac{{\partial}}{{\partial {latex(variable)}}}"
                rf"\left({latex(actual)}\right)={latex(derivada)}",
                nota="Se mantienen constantes " + ", ".join(sorted(otras)) + "." if otras else "",
            ))
            actual = derivada
        etiqueta = "f_{" + "".join(map(str, secuencia)) + "}"
        if punto:
            actual = real(actual.subs(punto), "La derivada parcial")
            pasos.append(ficha("Evaluar en el punto",
                               etiqueta + r"\left(" + ",".join(map(latex, punto.values())) +
                               r"\right)=" + latex(actual)))
        resultados.append((etiqueta, actual))
    salida = r",\quad ".join(nombre + "=" + latex(v) for nombre, v in resultados)
    if not orden and len(resultados) > 1:
        pasos.append(ficha("Gradiente", r"\nabla f=\left(" +
                           ",".join(latex(v) for _, v in resultados) + r"\right)"))
    return "Derivadas parciales", salida, pasos, superficie(f, variables, "Función original")


def continua_en_reales(expr):
    """Certifica expresiones continuas en variables reales sin restricciones de dominio."""
    for nodo in sp.preorder_traversal(expr):
        if nodo.func in (sp.log, sp.tan, sp.asin, sp.acos):
            if nodo.is_real is not True or nodo.is_finite is not True:
                return False
        if nodo.is_Pow:
            base, exponente = nodo.args
            if not (exponente.is_nonnegative and exponente.is_integer) and base.is_positive is not True:
                return False
    return expr.is_real is not False and not expr.has(sp.zoo, sp.oo, sp.nan, sp.I)


def dominio_certificado(f, intervalos):
    componentes = (f.simbolica, *f.restricciones)
    for expr in componentes:
        if continua_en_reales(expr):
            continue
        if len(expr.free_symbols) != 1:
            return False
        variable = next(iter(expr.free_symbols))
        intervalo = intervalos.get(variable)
        if intervalo is None:
            return False
        try:
            if not intervalo.is_subset(continuous_domain(expr, variable, intervalo)):
                return False
        except (ValueError, NotImplementedError):
            return False
    for denominador in f.denominadores:
        if denominador.is_nonzero is True:
            continue
        if len(denominador.free_symbols) != 1:
            return False
        variable = next(iter(denominador.free_symbols))
        intervalo = intervalos.get(variable)
        if intervalo is None:
            return False
        if sp.solveset(denominador, variable, domain=intervalo) != sp.S.EmptySet:
            return False
    return True


def rango_limite(expr, intervalos):
    if not expr.free_symbols:
        valor = real(expr, "El límite")
        return valor, valor
    if len(expr.free_symbols) == 1:
        variable = next(iter(expr.free_symbols))
        intervalo = intervalos.get(variable)
        if intervalo is not None:
            try:
                rango = function_range(expr, variable, intervalo)
                return rango.inf, rango.sup
            except (NotImplementedError, ValueError):
                pass


def validar_region(f, limites, cotas):
    intervalos = {}
    for (variable, _, _), par in zip(reversed(limites), reversed(cotas)):
        if not all(dominio_certificado(limite, intervalos) for limite in par):
            return False
        rangos = [rango_limite(limite.simbolica, intervalos) for limite in par]
        if all(rangos):
            intervalo = sp.Interval(sp.Min(*(r[0] for r in rangos)), sp.Max(*(r[1] for r in rangos)))
            intervalos[variable] = intervalo
    return dominio_certificado(f, intervalos)

def integral_multiple(datos):
    cantidad = int(datos["modo_avanzado"][-1])
    filas = datos.get("limites_multiples", [])
    if len(filas) != cantidad:
        raise ValueError("Completa los límites de todas las integrales.")
    nombres = [fila["variable"] for fila in filas]
    if len(set(nombres)) != cantidad or any(v not in VARIABLES for v in nombres):
        raise ValueError("Usa una variable diferente para cada integral.")
    f = expresion(datos["expresion"], {n: VARIABLES[n] for n in nombres})
    actual = f.simbolica
    limites, cotas = [], []
    for i, fila in enumerate(filas):
        externas = {n: VARIABLES[n] for n in nombres[i+1:]}
        inferior, superior = [expresion(fila[k], externas) for k in ("inferior", "superior")]
        cotas.append((inferior, superior))
        a, b = inferior.simbolica, superior.simbolica
        limites.append((VARIABLES[fila["variable"]], a, b))
    if not validar_region(f, limites, cotas):
        raise ValueError("Esta operación requiere un integrando y límites continuos que el sistema pueda validar. "
                         "La integral múltiple impropia o con una restricción de dominio sin comprobar queda fuera del modo actual.")
    pasos = [ficha("Orden de integración", latex(sp.Integral(actual, *limites)),
                   nota="Se resuelve de la integral interior hacia la exterior.")]
    for variable, a, b in limites:
        primitiva = sp.integrate(actual, variable)
        if primitiva.has(sp.Integral):
            raise ValueError(f"No se obtuvo una primitiva exacta respecto de {variable}.")
        arriba, abajo = primitiva.subs(variable, b), primitiva.subs(variable, a)
        resultado = sp.simplify(arriba - abajo)
        if resultado.has(sp.zoo, sp.oo, sp.nan, sp.I):
            raise ValueError(f"La evaluación de los límites de {variable} no produjo un valor real finito.")
        pasos.append(ficha(f"Integrar respecto de {variable}",
                          latex(sp.Integral(actual, variable)) + "=" + latex(primitiva),
                          latex(sp.Integral(actual, (variable, a, b))) + "=" +
                          rf"\left[{latex(primitiva)}\right]_{{{latex(variable)}={latex(a)}}}^{{{latex(variable)}={latex(b)}}}",
                          latex(arriba) + "-\\left(" + latex(abajo) + "\\right)=" + latex(resultado)))
        actual = resultado
    return ("Integral doble" if cantidad == 2 else "Integral triple"), latex(real(actual, "La integral")), pasos, region(limites)


def ecuacion(datos):
    texto = datos["expresion"].replace("′", "'").replace("″", "''")
    partes = texto.split("=")
    if len(partes) != 2:
        raise ValueError("Escribe la ecuación con ambos lados, por ejemplo y' = x + y.")
    derivada1, derivada2 = sp.symbols("D1 D2", real=True)
    variables = {"x": X, "y": Y, "D1": derivada1, "D2": derivada2}
    izq, der = [expresion(re.sub(r"\by('{1,2})(?!')", lambda m: "D"+str(len(m[1])), t), variables) for t in partes]
    orden = 2 if derivada2 in (izq.simbolica.free_symbols | der.simbolica.free_symbols) else 1
    objetivo = derivada2 if orden == 2 else derivada1
    residual = izq.simbolica - der.simbolica
    try:
        coeficientes = sp.Poly(residual, objetivo).all_coeffs()
    except sp.PolynomialError:
        coeficientes = []
    if len(coeficientes) != 2 or coeficientes[0].is_zero is True:
        raise ValueError("La derivada de mayor orden debe aparecer linealmente y con coeficiente no nulo.")
    return orden, sp.simplify(-coeficientes[1]/coeficientes[0]), (derivada1, derivada2), (izq, der), residual, coeficientes[0]


def condiciones(datos, orden, obligatorias=False):
    campos = [datos.get(k, "").strip() for k in ("edo_x0", "edo_y0", "edo_dy0")[:orden+1]]
    if not any(campos) and not obligatorias:
        return []
    if not all(campos):
        raise ValueError("Completa el punto inicial y los valores iniciales de la ecuación.")
    return [real(expresion(t, {}).simbolica, "La condición inicial") for t in campos]


def edo_analitica(datos):
    orden, derecha, (d1, d2), originales, residual, coeficiente = ecuacion(datos)
    if coeficiente.is_nonzero is not True:
        raise ValueError("Para aislar la derivada, escribe la ecuación con un coeficiente de la derivada mayor que sea distinto de cero en todo su dominio.")
    funcion = sp.Function("y")(X)
    c1, c2 = sp.symbols("C_1 C_2", real=True)
    derecha_funcion = derecha.subs({Y: funcion, d1: funcion.diff(X)})
    eq = sp.Eq(funcion.diff(X, orden), derecha_funcion)
    pasos = [ficha("Aislar la derivada", latex(eq))]
    if orden == 1 and sp.diff(derecha, Y, 2).simplify() == 0:
        p = -sp.diff(derecha, Y).simplify()
        q = derecha.subs(Y, 0).simplify()
        primitiva = sp.integrate(p, X)
        mu = sp.exp(primitiva)
        integral = sp.integrate(mu*q, X)
        if primitiva.has(sp.Integral) or integral.has(sp.Integral):
            raise ValueError("No se obtuvo una primitiva explícita para el método del factor integrante.")
        pasos.extend([
            ficha("Identificar la ecuación lineal",
                  r"y'+p(x)y=q(x)", f"p(x)={latex(p)},\\quad q(x)={latex(q)}"),
            ficha("Calcular el factor integrante", r"\mu(x)=e^{\int p(x)\,dx}=" + latex(mu)),
            ficha("Integrar el producto", r"(\mu y)'=\mu q",
                  rf"\mu y=\int {latex(mu*q)}\,dx={latex(integral)}+C_1"),
        ])
        solucion = (integral+c1)/mu
    elif orden == 1:
        factores = sp.separatevars(derecha, symbols=(X,Y), dict=True)
        if not factores:
            raise ValueError("El modo analítico admite ecuaciones de primer orden lineales o separables.")
        g, h = factores[X]*factores["coeff"], factores[Y]
        izquierda = sp.integrate(1/h, Y)
        integral = sp.integrate(g, X)
        izquierda, integral = (primitiva.replace(
            lambda expr: expr.func is sp.log and expr.args[0].is_real is True,
            lambda expr: sp.log(sp.Abs(expr.args[0])),
        ) for primitiva in (izquierda, integral))
        if izquierda.has(sp.Integral) or integral.has(sp.Integral):
            raise ValueError("No se obtuvieron primitivas explícitas al separar las variables.")
        equilibrio = sp.solveset(h, Y, domain=sp.S.Reals)
        pasos.append(ficha("Separar e integrar", rf"\frac{{dy}}{{{latex(h)}}}={latex(g)}\,dx",
                          latex(izquierda) + "=" + latex(integral) + "+C_1",
                          nota="La separación se hace donde el factor que depende de y es distinto de cero."))
        if equilibrio != sp.S.EmptySet:
            pasos.append(ficha("Posibles soluciones de equilibrio", "y\\in " + latex(equilibrio),
                              nota="Deben pertenecer al dominio de la ecuación original."))
        inicial = condiciones(datos, orden)
        if inicial:
            x0, y0 = inicial
            comprobar_dominio(originales[0], {X:x0, Y:y0, d1:derecha.subs({X:x0,Y:y0})})
            comprobar_dominio(originales[1], {X:x0, Y:y0, d1:derecha.subs({X:x0,Y:y0})})
            if h.subs(Y, y0).simplify() == 0:
                pasos.append(ficha("Comprobar la solución constante",
                                   "y'=0,\\qquad " + latex(derecha.subs(Y,y0).simplify()) + "=0"))
                return "Solución de equilibrio", "y=" + latex(y0), pasos, curva_solucion(y0, inicial, originales, d1)
            constante = real(izquierda.subs(Y, y0) - integral.subs(X, x0), "La constante de integración")
            pasos.append(ficha("Aplicar la condición inicial", "C_1=" + latex(constante)))
        else:
            constante = c1
        verificacion = sp.simplify(sp.diff(izquierda, Y)*derecha - sp.diff(integral,X))
        pasos.append(ficha("Comprobar por diferenciación implícita",
                           r"\frac{d}{dx}(F(y)-G(x))=" + latex(verificacion)))
        return "Solución implícita", latex(izquierda) + "=" + latex(integral + constante), pasos, []
    else:
        a = -sp.diff(derecha, d1).simplify()
        b = -sp.diff(derecha, Y).simplify()
        if a.free_symbols or b.free_symbols or sp.simplify(derecha+a*d1+b*Y) != 0:
            raise ValueError("En segundo orden se admiten ecuaciones lineales homogéneas con coeficientes constantes.")
        r = sp.Symbol("r")
        polinomio = r**2+a*r+b
        discriminante = sp.simplify(a*a-4*b)
        raices = sp.solve(polinomio, r)
        pasos.append(ficha("Ecuación característica", latex(polinomio)+"=0",
                           r"\Delta=" + latex(discriminante),
                           r"r\in\left\{" + ",".join(map(latex, raices)) + r"\right\}"))
        if discriminante == 0:
            solucion = (c1+c2*X)*sp.exp(-a*X/2)
        elif discriminante.is_negative:
            angulo = sp.sqrt(-discriminante)*X/2
            solucion = sp.exp(-a*X/2)*(c1*sp.cos(angulo)+c2*sp.sin(angulo))
        else:
            solucion = c1*sp.exp(raices[0]*X)+c2*sp.exp(raices[1]*X)
    pasos.append(ficha("Solución general", "y(x)=" + latex(solucion)))
    inicial = condiciones(datos, orden)
    if inicial:
        x0, y0 = inicial[:2]
        ecuaciones = [solucion.subs(X,x0)-y0]
        if orden == 2:
            ecuaciones.append(solucion.diff(X).subs(X,x0)-inicial[2])
        constantes = sp.solve(ecuaciones, (c1,c2)[:orden], dict=True)
        if len(constantes) != 1:
            raise ValueError("Las condiciones no determinan las constantes de integración.")
        pasos.append(ficha("Aplicar las condiciones iniciales",
                           *[latex(v)+"=0" for v in ecuaciones],
                           r",\quad ".join(latex(k)+"="+latex(v) for k,v in constantes[0].items())))
        solucion = sp.simplify(solucion.subs(constantes[0]))
        punto = {X:x0, Y:y0, d1:solucion.diff(X).subs(X,x0), d2:solucion.diff(X,2).subs(X,x0)}
        for original in originales:
            comprobar_dominio(original, punto)
        pasos.append(ficha("Verificar las condiciones iniciales",
                           rf"y({latex(x0)})={latex(solucion.subs(X,x0))}",
                           *([rf"y'({latex(x0)})={latex(solucion.diff(X).subs(X,x0))}"] if orden == 2 else [])))
    comprobacion = sp.simplify(residual.subs(
        {Y:solucion, d1:solucion.diff(X), d2:solucion.diff(X,2)}, simultaneous=True))
    pasos.append(ficha("Verificar la ecuación", r"\text{Lado izquierdo original}-\text{lado derecho original}=" +
                       latex(comprobacion), nota="En los intervalos donde la ecuación original y la solución están definidas."))
    return "Ecuación diferencial ordinaria", "y(x)=" + latex(solucion), pasos, curva_solucion(solucion, inicial, originales, d1)


def edo_numerica(datos):
    orden, derecha, (d1, _), originales, _, coeficiente = ecuacion(datos)
    if orden != 1:
        raise ValueError("Euler y RK4 en este modo requieren una ecuación de primer orden.")
    def valor(t):
        return real(expresion(t, {}).simbolica, "El dato numérico")
    x0, y0 = condiciones(datos, orden, obligatorias=True)
    xf = valor(datos.get("edo_xf", ""))
    if xf == x0:
        raise ValueError("El extremo final debe ser distinto del punto inicial.")
    paso_o_cantidad = valor(datos.get("edo_paso", ""))
    if datos.get("edo_medida") == "h":
        if paso_o_cantidad.is_positive is not True:
            raise ValueError("La magnitud del paso h debe ser positiva.")
        n = sp.simplify(abs(xf-x0)/paso_o_cantidad)
    else:
        n = paso_o_cantidad
    if n.is_integer is not True or not 1 <= n <= 500:
        raise ValueError("Usa de 1 a 500 pasos enteros. Si escribís h, debe dividir la longitud del intervalo.")
    x_inicial, x_final, y_inicial = map(float, (x0,xf,y0))
    h = float((xf-x0)/n)
    if not all(map(math.isfinite, (x_inicial,x_final,y_inicial,h))) or x_inicial+h == x_inicial:
        raise ValueError("El tamaño de paso queda fuera de la precisión disponible.")
    rk4 = datos.get("edo_metodo") == "rk4"
    formulas = (r"k_1=f(x_i,y_i),\quad k_2=f(x_i+h/2,y_i+hk_1/2)",
                r"k_3=f(x_i+h/2,y_i+hk_2/2),\quad k_4=f(x_i+h,y_i+hk_3)",
                r"y_{i+1}=y_i+\tfrac h6(k_1+2k_2+2k_3+k_4)") if rk4 else (
                r"k_1=f(x_i,y_i),\quad y_{i+1}=y_i+hk_1",)
    pasos = [ficha("Runge-Kutta de cuarto orden" if rk4 else "Euler", "f(x,y)="+latex(derecha),
                   "h="+latex((xf-x0)/n), *formulas)]
    y = y_inicial
    grafica = [[x_inicial, y]]
    def fmt(valor):
        return latex(sp.Float(valor, 10))
    filas = []
    for i in range(int(n)):
        x = x_inicial + i*h
        detalles = []
        def pendiente(k, u, v):
            punto = {X:u,Y:v}
            if real(coeficiente.subs(punto), "El coeficiente de la derivada") == 0:
                raise ValueError("El coeficiente de la derivada se anula.")
            valor = float(real(derecha.subs(punto), "La pendiente"))
            for original in originales:
                comprobar_dominio(original, {**punto, d1:valor})
            detalles.append(rf"k_{k}=f({fmt(u)},{fmt(v)})\approx {fmt(valor)}")
            return valor
        try:
            k1 = pendiente(1,x,y)
            if rk4:
                k2 = pendiente(2,x+h/2,y+h*k1/2)
                k3 = pendiente(3,x+h/2,y+h*k2/2)
                k4 = pendiente(4,x+h,y+h*k3)
                nuevo = y+h*(k1+2*k2+2*k3+k4)/6
                sustitucion = rf"{fmt(y)}+\frac{{{fmt(h)}}}6\left({fmt(k1)}+2({fmt(k2)})+2({fmt(k3)})+{fmt(k4)}\right)"
            else:
                nuevo = y+h*k1
                sustitucion = rf"{fmt(y)}+({fmt(h)})({fmt(k1)})"
            if not math.isfinite(nuevo):
                raise ValueError("La aproximación dejó de ser finita.")
        except (ValueError, OverflowError) as error:
            pasos.append(ficha(f"Paso {i+1} interrumpido", *detalles, nota=str(error)))
            break
        pasos.append(ficha(f"Paso {i+1}", *detalles,
                          rf"y_{{{i+1}}}\approx {sustitucion}\approx {fmt(nuevo)}"))
        siguiente_x = x_final if i+1 == int(n) else x_inicial+(i+1)*h
        grafica.append([siguiente_x,nuevo])
        pendientes = (k1,k2,k3,k4) if rk4 else (k1,)
        filas.append(" & ".join([str(i), fmt(x), fmt(y), *map(fmt,pendientes), fmt(nuevo)]))
        y = nuevo
    encabezado = (
        r"{c|r|r|r|r|r|r|r}i&x_i&y_i&k_1&k_2&k_3&k_4&y_{i+1}" if rk4
        else r"{c|r|r|r|r}i&x_i&y_i&k_1&y_{i+1}"
    )
    for inicio in range(0, len(filas), 25):
        tabla = r"\begin{array}" + encabezado + r"\\\hline " + (
            r"\\".join(filas[inicio:inicio+25])) + r"\end{array}"
        pasos.append(ficha("Tabla de pasos", tabla))
    completo = len(filas) == int(n)
    return ("Solución numérica" if completo else "Aproximación interrumpida",
            rf"y({fmt(grafica[-1][0])})\approx {fmt(y)}", pasos,
            [{"nombre":"Aproximación de la EDO", "segmentos":[grafica], "tipo":"linea"}])
