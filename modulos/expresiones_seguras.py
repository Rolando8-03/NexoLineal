"""Interpreta expresiones matemáticas mediante AST, sin ejecutar código del usuario.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""
import ast
import math
import re
import sympy as sp
from sympy.calculus.util import continuous_domain

X = sp.Symbol('x', real=True)
FUNCIONES = {
    'sin': (math.sin, sp.sin), 'cos': (math.cos, sp.cos),
    'tan': (math.tan, sp.tan), 'exp': (math.exp, sp.exp),
    'log': (math.log, sp.log), 'ln': (math.log, sp.log),
    'log10': (math.log10, lambda x: sp.log(x, 10)),
    'sqrt': (math.sqrt, sp.sqrt), 'abs': (abs, sp.Abs),
    'asin': (math.asin, sp.asin), 'acos': (math.acos, sp.acos),
    'atan': (math.atan, sp.atan), 'sinh': (math.sinh, sp.sinh),
    'cosh': (math.cosh, sp.cosh), 'tanh': (math.tanh, sp.tanh),
}


def normalizar_notacion(texto, variables=("x",)):
    """Convierte la notación de una función real a la gramática de la lista blanca."""
    texto = str(texto).strip()
    if len(texto) > 300:
        raise ValueError("Escribe una expresión de hasta 300 caracteres.")
    texto = re.sub(r"^\s*f\(x\)\s*=\s*", "", texto)
    texto = re.sub(r"\\(?:left|right)|\\[,;! ]", "", texto)
    texto = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", texto)
    fraccion = re.compile(r"\\(?:dfrac|tfrac|frac)\s*\{([^{}]+)\}\s*\{([^{}]+)\}")
    radical = re.compile(r"\\sqrt\s*\{([^{}]+)\}")
    while True:
        resultado = radical.sub(r"sqrt(\1)", fraccion.sub(r"((\1)/(\2))", texto))
        if resultado == texto:
            break
        texto = resultado
    texto = re.sub(r"\\(sin|cos|tan|log10|log|ln|exp|pi|cdot|times|div)\b",
                   lambda m: {"cdot":"*", "times":"*", "div":"/"}.get(m[1], m[1]), texto)
    texto = texto.translate(str.maketrans({"π":"pi", "×":"*", "÷":"/", "·":"*", "−":"-",
                                          "²":"^2", "³":"^3", "{":"(", "}":")"}))
    texto = re.sub(r"\bsen(?=\s*\()", "sin", texto)
    funciones = "|".join(FUNCIONES) + r"|log_[0-9]{1,3}"
    numero = r"(?<![\w.])(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
    nombres = "|".join(map(re.escape, variables)) or "x"
    texto = re.sub(rf"(\)|{numero})\s*(?=(?:{nombres})\b|pi\b|e\b(?![+-]?\d)|\(|(?:{funciones})\s*\()", r"\1*", texto)
    texto = re.sub(rf"\b({nombres})\s*(?=\()", r"\1*", texto)
    return texto.replace("^", "**")


class ExpresionSegura:
    """Valida una lista blanca y conserva las restricciones del texto original."""

    def __init__(self, texto, permitir_x=True, *, log_decimal=False, variables=None):
        """Construye un árbol seguro y su equivalente simbólico, sin sympify de texto."""
        self.variables = {"x": X} if variables is None else variables
        self.texto = normalizar_notacion(texto, self.variables)
        if not self.texto or len(self.texto) > 300:
            raise ValueError('Escribe una expresión de hasta 300 caracteres; por ejemplo, x**3 - 2*x - 5.')
        try:
            self.arbol = ast.parse(self.texto, mode='eval').body
        except (SyntaxError, ValueError, RecursionError):
            raise ValueError('Revisa la función. Usa * para multiplicar y ** para elevar a una potencia.') from None
        if sum(1 for _ in ast.walk(self.arbol)) > 110:
            raise ValueError('La expresión es demasiado extensa. Divídela en operaciones más sencillas.')
        self.denominadores = set()
        self.restricciones = set()
        self.log_decimal = log_decimal
        self.simbolica = self._simbolo(self.arbol, permitir_x, 0)

    def _simbolo(self, n, permitir_x, nivel):
        """Traduce solo números, nombres autorizados, operaciones y llamadas simples."""
        if nivel > 22:
            raise ValueError('La expresión tiene demasiados niveles de paréntesis.')
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            if len(str(n.value)) > 300 or not math.isfinite(n.value):
                raise ValueError('Usa constantes reales finitas.')
            return sp.Rational(ast.get_source_segment(self.texto, n).replace('_', ''))
        if isinstance(n, ast.Name) and (n.id in self.variables or n.id in ('pi', 'e')):
            if n.id in self.variables and not permitir_x:
                raise ValueError('Este dato debe ser un número; puedes usar pi, e, fracciones o sqrt(2).')
            return {'pi': sp.pi, 'e': sp.E, **self.variables}[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            y = self._simbolo(n.operand, permitir_x, nivel + 1)
            return -y if isinstance(n.op, ast.USub) else y
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            a, b = [self._simbolo(v, permitir_x, nivel + 1) for v in (n.left, n.right)]
            if isinstance(n.op, ast.Add): return sp.Add(a, b, evaluate=False)
            if isinstance(n.op, ast.Sub): return sp.Add(a, -b, evaluate=False)
            if isinstance(n.op, ast.Mult): return sp.Mul(a, b, evaluate=False)
            if isinstance(n.op, ast.Div):
                if b == 0: raise ValueError('La expresión contiene una división entre cero.')
                self.denominadores.add(b)
                return sp.Mul(a, sp.Pow(b, -1, evaluate=False), evaluate=False)
            if b.free_symbols:
                if a.free_symbols or a.is_positive is not True:
                    raise ValueError('Para exponentes con x, usa una base constante positiva; por ejemplo 2**x o exp(x).')
            elif abs(float(b)) > 1000:
                raise ValueError('Usa exponentes entre -1000 y 1000.')
            if b.is_negative: self.denominadores.add(a)
            return sp.Pow(a, b, evaluate=False)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            nombre = n.func.id
            base_escrita = re.fullmatch(r'log_([0-9]{1,3})', nombre)
            if (nombre == 'log' and len(n.args) == 2) or (base_escrita and len(n.args) == 1):
                u = self._simbolo(n.args[0], permitir_x, nivel+1)
                base = sp.Integer(base_escrita[1]) if base_escrita else self._simbolo(n.args[1], permitir_x, nivel+1)
                if base.free_symbols or base.is_positive is not True or sp.simplify(base-1) == 0:
                    raise ValueError('La base del logaritmo debe ser constante, positiva y distinta de 1.')
                self.restricciones.add(sp.log(u, evaluate=False))
                return sp.log(u, base)
            if nombre in FUNCIONES and len(n.args) == 1:
                u = self._simbolo(n.args[0], permitir_x, nivel+1)
                if nombre in ('log', 'ln', 'log10'):
                    self.restricciones.add(sp.log(u, evaluate=False))
                elif nombre == 'sqrt':
                    self.restricciones.add(sp.Pow(u, sp.S.Half, evaluate=False))
                elif nombre in ('asin', 'acos', 'tan'):
                    self.restricciones.add(FUNCIONES[nombre][1](u, evaluate=False))
                if nombre == 'log' and self.log_decimal:
                    nombre = 'log10'
                return FUNCIONES[nombre][1](u)

        raise ValueError('Expresión no permitida. Usa x, pi, e, +, -, *, /, ** y las funciones de la ayuda.')

    def evaluar(self, x=0):
        """Evalúa el árbol validado; rechaza complejos, divisiones por cero y no finitos."""
        def valor(n):
            if isinstance(n, ast.Constant): return float(n.value)
            if isinstance(n, ast.Name): return {'x': x, 'pi': math.pi, 'e': math.e}[n.id]
            if isinstance(n, ast.UnaryOp): return (-1 if isinstance(n.op, ast.USub) else 1) * valor(n.operand)
            if isinstance(n, ast.BinOp):
                a, b = valor(n.left), valor(n.right)
                if isinstance(n.op, ast.Add): return a + b
                if isinstance(n.op, ast.Sub): return a - b
                if isinstance(n.op, ast.Mult): return a * b
                if isinstance(n.op, ast.Div): return a / b
                return a ** b
            nombre, argumento = n.func.id, valor(n.args[0])
            if nombre.startswith('log_'):
                return math.log(argumento, int(nombre[4:]))
            if nombre == 'log' and len(n.args) == 2:
                return math.log(argumento, valor(n.args[1]))
            if nombre == 'log' and self.log_decimal:
                nombre = 'log10'
            return FUNCIONES[nombre][0](argumento)
        try:
            y = valor(self.arbol)
            if isinstance(y, complex) or not math.isfinite(y): raise ValueError
            return float(y)
        except (ValueError, OverflowError, ZeroDivisionError, TypeError):
            raise ValueError(f'La función no está definida como número real finito en x = {x:.12g}. Revisa el dominio.') from None

    def dominio_real(self, intervalo=sp.S.Reals):
        """Obtiene el dominio continuo y excluye denominadores incluso si se cancelan."""
        try:
            dominio = continuous_domain(self.simbolica, X, intervalo)
            for restriccion in self.restricciones:
                if restriccion != self.simbolica:
                    dominio &= continuous_domain(restriccion, X, intervalo)
            for d in self.denominadores:
                ceros = sp.solveset(d, X, domain=intervalo)
                if isinstance(ceros, sp.ConditionSet): return None
                dominio = dominio - ceros
            return dominio
        except (NotImplementedError, ValueError, TypeError, RecursionError):
            return None

    def dominio(self, a, b):
        return self.dominio_real(sp.Interval(sp.Rational(str(a)), sp.Rational(str(b))))

    def exigir_continuidad(self, a, b):
        """Rechaza intervalos con discontinuidades y casos que no pueden certificarse."""
        intervalo = sp.Interval(sp.Rational(str(a)), sp.Rational(str(b)))
        dominio = self.dominio(a, b)
        if dominio is None or intervalo.is_subset(dominio) is not True:
            raise ValueError('No se cumplen las condiciones del método cerrado: la función tiene una discontinuidad o una restricción de dominio en el intervalo, o no se pudo certificar su continuidad. Elige otro intervalo.')
        return dominio


def numero_real(texto, nombre='El dato'):
    """Admite constantes o fracciones y devuelve un float real finito."""
    try:
        return ExpresionSegura(texto, permitir_x=False).evaluar()
    except ValueError as error:
        raise ValueError(f'{nombre}: {error}') from None
