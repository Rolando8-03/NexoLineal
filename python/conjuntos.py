"""Álgebra de conjuntos y cardinalidades con regiones disjuntas."""
import re
from itertools import combinations

import sympy as sp


def elemento(s):
    s = s.strip()
    if re.fullmatch(r"[+-]?\d+(?:/\d+|\.\d+)?", s):
        q = sp.Rational(s)
        if not q.is_finite:
            raise ValueError("El denominador debe ser distinto de cero.")
        return q
    if not re.fullmatch(r"[\wáéíóúñ]+", s):
        raise ValueError("Escribe un entero, una fracción o un nombre por elemento.")
    return sp.Symbol(s)


def notacion(texto):
    """Acepta operadores de teclado y sus equivalentes usuales en LaTeX."""
    for comando, operador in {
        r"\left": "", r"\right": "", r"\mathbb{Z}": "ℤ", r"\{": "{", r"\}": "}",
        r"\varnothing": "∅", r"\emptyset": "∅", r"\cup": "∪", r"\cap": "∩",
        r"\setminus": "∖", r"\triangle": "△", r"\subseteq": "⊆", r"\in": "∈",
        r"\leq": "≤", r"\le": "≤", r"\mid": "|", r"^{c}": "′", r"^c": "′",
    }.items():
        texto = texto.replace(comando, operador)
    return re.sub(r"\\(?:d|t)?frac\s*\{([+-]?\d+)\}\s*\{(\d+)\}", r"\1/\2", texto).replace("−", "-")


def conjunto(s):
    s = notacion(s).strip()
    if s.startswith(("[","(")) and s.endswith(("]",")")):
        extremos = s[1:-1].split(",")
        if len(extremos) != 2:
            raise ValueError("Intervalo esperado, por ejemplo [0,3).")
        a,b = map(elemento,extremos)
        if not a.is_number or not b.is_number or a>b:
            raise ValueError("Revisa los extremos numéricos del intervalo.")
        return sp.Interval(a,b,s[0]=="(",s[-1]==")")
    condicion = re.fullmatch(r"\{\s*(\w+)\s*∈\s*(?:ℤ|Z)\s*[|:]\s*(-?\d+)\s*(≤|<=|<)\s*\1\s*(≤|<=|<)\s*(-?\d+)\s*\}", s)
    if condicion:
        _, a, izq, der, b = condicion.groups()
        valores = range(int(a)+(izq=="<"),int(b)+(der!="<"))
        if len(valores) > 10000:
            raise ValueError("La enumeración admite hasta 10 000 enteros por conjunto.")
        return sp.FiniteSet(*valores)
    if s in ("", "∅", "{}"):
        return sp.S.EmptySet
    return sp.FiniteSet(*(elemento(v) for v in s.strip("{}").split(",")))


def expresion(texto, conjuntos):
    texto = notacion(texto)
    partes = re.findall(r"\d+(?:/\d+|\.\d+)?|[^\W\d]\w*|[()'′|∪∩△Δ∖\\+\-∈⊆=]", texto)
    if "".join(partes) != re.sub(r"\s+","",texto) or not partes:
        raise ValueError("Revisa los símbolos de la expresión.")
    posicion = 0
    niveles = {"=":1,"∈":1,"⊆":1,"∪":2,"△":2,"Δ":2,"∖":2,"\\":2,"−":2,"-":2,"∩":3}
    def leer(nivel=1):
        nonlocal posicion
        if posicion == len(partes):
            raise ValueError("Falta un operando.")
        nombre = partes[posicion]
        posicion += 1
        if nombre in ("(", "|"):
            valor = leer()
            fin = ")" if nombre=="(" else "|"
            if posicion == len(partes) or partes[posicion] != fin:
                raise ValueError("Cierra los delimitadores de la expresión.")
            posicion += 1
            if nombre == "|":
                if not isinstance(valor,sp.Set):
                    raise ValueError("La cardinalidad requiere un conjunto.")
                valor = sp.oo if valor.is_finite_set is False else len(valor)
        elif nombre in conjuntos:
            valor = conjuntos[nombre]
        elif nombre.isupper():
            raise ValueError(f"Define el conjunto {nombre}.")
        elif nombre in ("-", "+") and posicion<len(partes) and partes[posicion][0].isdigit():
            valor = elemento(nombre + partes[posicion])
            posicion += 1
        else:
            valor = elemento(nombre)
        while posicion < len(partes) and partes[posicion] in ("'", "′"):
            if "U" not in conjuntos:
                raise ValueError("Define el universo U para el complemento.")
            valor = conjuntos["U"] - valor
            posicion += 1
        while posicion < len(partes) and niveles.get(partes[posicion],0)>=nivel:
            op = partes[posicion]
            posicion += 1
            otro = leer(niveles[op]+1)
            if not isinstance(otro,sp.Set):
                raise ValueError("Se requiere un conjunto a la derecha del operador.")
            if op == "∈":
                valor = otro.contains(valor)
            elif not isinstance(valor,sp.Set):
                raise ValueError("Esta operación requiere dos conjuntos.")
            elif op == "=":
                valor = sp.S.true if valor == otro else sp.S.false
            elif op == "⊆":
                valor = sp.sympify(valor.is_subset(otro))
            elif op == "∩":
                valor = valor.intersect(otro)
            elif op == "∪":
                valor = valor.union(otro)
            elif op in ("△","Δ"):
                valor = valor.symmetric_difference(otro)
            else:
                valor = valor - otro
        return valor
    valor = leer()
    if posicion != len(partes):
        raise ValueError("Revisa el orden de los operadores.")
    return valor


def cantidades(d):
    from scipy.optimize import linprog
    nombres = "ABC" if d.get("tres") else "AB"
    regiones = ["".join(g) for n in range(len(nombres)+1) for g in combinations(nombres,n)]
    filas, valores = [], []
    for k in regiones:
        s = str(d.get(k or "U","")).strip()
        if not s:
            continue
        if not re.fullmatch(r"\d{1,9}",s):
            raise ValueError(f"{k or 'Total'} requiere un entero no negativo de hasta nueve cifras.")
        filas.append([int(set(k)<=set(g)) for g in regiones])
        valores.append(int(s))
        control = linprog([0]*len(regiones),A_eq=filas,b_eq=valores,integrality=[1]*len(regiones))
        if not control.success:
            raise ValueError(f"{k or 'Total'} es incompatible con las cantidades anteriores.")
    objetivos = [(("Solo " if len(g)==1 else "Exactamente ")+g if g else "Ninguno",
                  [int(r==g) for r in regiones]) for g in regiones]
    objetivos.extend([("Unión",[int(bool(r)) for r in regiones]),("Exactamente uno",[int(len(r)==1) for r in regiones])])
    salida = []
    for nombre,c in objetivos:
        def extremo(signo):
            r = linprog([signo*v for v in c],A_eq=filas or None,b_eq=valores or None,integrality=[1]*len(c))
            return round(signo*r.fun) if r.success else None
        a,b = extremo(1),extremo(-1)
        salida.append([nombre,str(a) if a==b and a is not None else "Indeterminado"])
    procedimiento = []
    datos = dict(zip((k or "U" for k in regiones if str(d.get(k or "U", "")).strip()), valores))
    if all(k in datos for k in regiones if k):
        union = next(v for k, v in salida if k == "Unión")
        aportes = " + ".join(str(datos[k]) for k in nombres)
        cruces = " + ".join(str(datos[k]) for k in regiones if len(k) == 2)
        triple = f"+{datos['ABC']}" if nombres == "ABC" else ""
        procedimiento.append(r"\lvert " + r"\cup ".join(nombres) + rf"\rvert={aportes}-({cruces}){triple}={union}")
        if "U" in datos:
            procedimiento.append(rf"\lvert\text{{Ninguno}}\rvert={datos['U']}-{union}={datos['U']-int(union)}")
    return {"filas":salida,"procedimiento":procedimiento,"regiones":[s[1] for s in salida[:len(regiones)]],"nombres":nombres,
            "nota":"Las regiones son disjuntas. Cada intersección dada incluye a quienes pertenecen también al tercer conjunto."}


def estudiar(d):
    if d.get("modo") == "cantidades":
        return cantidades(d)
    datos = {}
    for linea in d.get("definiciones","").splitlines():
        if not linea.strip():
            continue
        m = re.fullmatch(r"\s*([A-Z])\s*=\s*(.*?)\s*",linea)
        if not m or m[1] in datos:
            raise ValueError("Usa un nombre distinto por línea, por ejemplo A = {1,2}.")
        datos[m[1]] = conjunto(m[2])
    if "U" in datos and any(v.is_subset(datos["U"]) is False for v in datos.values()):
        raise ValueError("El universo U debe contener todos los conjuntos.")
    r = expresion(d.get("expresion",""),datos)
    latex = {sp.S.true: r"\text{Verdadero}", sp.S.false: r"\text{Falso}"}.get(r, sp.latex(r))
    filas = [["Resultado",latex]]
    if isinstance(r,sp.Set):
        filas.append(["Cardinalidad",r"\infty" if r.is_finite_set is False else str(len(r))])
    nombres = [k for k in datos if k!="U"]
    regiones = []
    if len(nombres) in (2,3):
        for n in range(len(nombres)+1):
            for grupo in combinations(nombres,n):
                v = sp.Intersection(*(datos[k] for k in grupo)) if grupo else datos.get("U")
                if v is None:
                    regiones.append("—")
                    continue
                for k in nombres:
                    if k not in grupo:
                        v = v - datos[k]
                regiones.append("∞" if v.is_finite_set is False else str(len(v)))
    resaltadas = []
    if isinstance(r, sp.Set) and regiones:
        grupos = [g for n in range(len(nombres)+1) for g in combinations(nombres,n)]
        atomos = {k: sp.FiniteSet(*(i for i,g in enumerate(grupos) if k in g)) for k in nombres}
        atomos["U"] = sp.FiniteSet(*range(len(grupos)))
        tipo = expresion(d.get("expresion", ""), atomos)
        if isinstance(tipo, sp.FiniteSet):
            resaltadas = [int(i) for i in tipo if regiones[int(i)] not in ("0", "—")]
    intervalos = []
    if isinstance(r,sp.Set):
        for s in (r.args if isinstance(r,sp.Union) else [r]):
            if isinstance(s,sp.Interval):
                intervalos.append([float(s.start),float(s.end),bool(s.left_open),bool(s.right_open)])
    return {"filas":filas,"latex":True,"nombres":"".join(nombres),"regiones":regiones,"intervalos":intervalos,"resaltadas":resaltadas,
            "nota":"Se evalúan primero los paréntesis y las intersecciones."}
