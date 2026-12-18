"""Presentación exacta de los ejercicios de álgebra del banco."""
from fractions import Fraction
from math import gcd, lcm
import re

from analisis_sistema import resolver_sistema
from espacios_lineales import (
    aplicar, columnas, combinacion_latex, familia, ficha, filas, lineal, mat as matriz_latex, num as numero_latex, numero,
    producto_verificado, registrar_reduccion, resultado, suma_productos, vector,
)
from expresiones_matrices import ejecutar_expresion
from formas_matriciales import analizar_forma
from formato_latex import operacion_latex, sistema_latex
from modulos.factorizacion import resolver_con_factores
from modulos.modulo_matrices import determinante, producto
from modulos.modulo_sistemas import resolver_desde_interfaz
from taller_matrices import desarrollar_determinante, desarrollar_inversa
from taller_transformaciones import leer_polinomio, polinomio_latex
from taller_vectores import desarrollar_operaciones


def dados(t):
    M = filas(t, "la matriz aumentada")
    if len(M[0]) < 2:
        raise ValueError("La matriz aumentada requiere por lo menos un coeficiente y un término independiente.")
    return [f[:-1] for f in M], [f[-1] for f in M]


def _escalar(k):
    return r"\left(" + num(k) + r"\right)"


def num(valor):
    return numero_latex(Fraction(valor))


def mat(M, corte=None, *, simbolica=False):
    return matriz_latex(M if simbolica else [[Fraction(v) for v in f] for f in M], corte, simbolica=simbolica)


def vec(v):
    return mat([[u] for u in v])


def _operacion(op):
    datos = {k: Fraction(v) if isinstance(v, str) and k != "tipo" else v for k,v in op.items()}
    return operacion_latex(datos)

def _pasos(r, pasos, corte, prefijo):
    for p in pasos:
        formula = _operacion(p["operacion"])
        formulas = [formula] if formula else []
        if p.get("mostrar_matriz") and p["matriz"]:
            formulas.append(mat(p["matriz"], corte))
        if formulas:
            r["procedimiento"].append(ficha(prefijo + " · " + p["titulo"], *formulas))


def tabla(titulo, columnas, filas, *, nota="", marcas=()):
    return {**ficha(titulo, nota=nota), "tabla": {"columnas": list(columnas),
             "filas": [list(fila) for fila in filas], "marcas": list(marcas)}}


def _tabla_pivotes(titulo, M, marcas, corte=None):
    etiquetas = [f"C{j+1}" if j != corte else "b" for j in range(len(M[0]))]
    return tabla(titulo, etiquetas, [[str(x) for x in fila] for fila in M], marcas=marcas,
                 nota="Los círculos indican las posiciones pivote.")


def _posiciones(rref):
    return [(i,j) for i,f in enumerate(rref) for j in [next((k for k, v in enumerate(f) if Fraction(v)), None)]
            if j is not None]


def _resumen_sistema(A, b, s):
    n = len(A[0])
    va = [rf"x_{{{i+1}}}" for i in range(n)]
    M = [f+[v] for f,v in zip(A,b)]
    r = resultado(
        ficha("Sistema de ecuaciones", sistema_latex(A,b)),
        ficha("Forma matricial", "A=" + mat(A), "x=" + mat([[v] for v in va], simbolica=True), "b=" + vec(b), "Ax=b"),
        ficha("Ecuación vectorial", combinacion_latex([1]*n, [v+c for v,c in zip(va,map(vec,columnas(A)))]) + "=" + vec(b)),
        ficha("Matriz aumentada", mat(M,n)),
    )
    r["solucion"].append(ficha("Forma escalonada", mat(s["matriz_escalonada"], n)))
    r["solucion"].append(_tabla_pivotes("Forma escalonada reducida", s["matriz_rref"], s["posiciones_pivote"], n))
    libres = ", ".join("x"+str(j+1) for j in s["variables_libres"]) or "ninguna"
    basicas = ", ".join("x"+str(j+1) for j in s["variables_basicas"]) or "ninguna"
    pivotes = ", ".join(str(j+1) for j in s["columnas_pivote_aumentada"]) or "ninguna"
    clase = "independientes" if s["columnas_linealmente_independientes"] else "dependientes"
    r["solucion"].append(ficha("Clasificación y pivotes",
        rf"\operatorname{{rango}}(A)={s['rango_A']},\quad\operatorname{{rango}}([A\mid b])={s['rango_aumentada']}",
        nota=f"{s['clasificacion']}. {s['naturaleza_sistema']}. Columnas de A {clase}. "
             f"Básicas: {basicas}. Libres: {libres}. Columnas pivote de [A | b]: {pivotes}."))
    p = s.get("solucion_particular")
    if p is None:
        contradiccion = s.get("fila_contradiccion_datos")
        r["comprobacion"].append(ficha("Contradicción", "0=" + num(contradiccion[-1]) if contradiccion else "",
                                      nota=s["conclusion"]))
    else:
        x = [Fraction(v) for v in p]
        direcciones = [[Fraction(v) for v in d] for d in s["direcciones"]]
        r["solucion"].append(ficha("Solución general" if direcciones else "Solución única", familia(x,direcciones)))
        r["comprobacion"].append(ficha("Sustitución en Ax = b",
            *producto_verificado(A,x,direcciones,b), nota="Las direcciones libres pertenecen al núcleo de A." if direcciones else ""))
        r["comprobacion"].append(ficha("Productos por ecuación",
            *(rf"\mathrm{{Fila}}\ {i}:\quad {suma_productos(f,x)}={num(v)}" for i,(f,v) in enumerate(zip(A,b),1))))
    r["verificacion"] = {"tipo": s["tipo"], "rref": s["matriz_rref"], "x": p, "libres": s["variables_libres"]}
    return r


def _resolver_gauss(A, b):
    s = resolver_sistema(A,b)
    r = _resumen_sistema(A,b,s)
    _pasos(r,s["pasos_gauss"],len(A[0]),"Gauss")
    _pasos(r,s["pasos_jordan"],len(A[0]),"Gauss-Jordan")
    return r,s


def _vincular_contexto(r,s,A,b,contexto,d):
    p = s.get("solucion_particular")
    x = [Fraction(v) for v in p] if p else None
    definiciones = {
        "minas": "x₁ y x₂ son los días de operación de las minas 1 y 2. Las filas miden toneladas de cobre y kg de plata. Los días deben ser no negativos.",
        "cereales": "x₁ y x₂ son porciones de Cheerios y Quaker, respectivamente. Las filas miden kcal, proteínas, carbohidratos y grasa. Se requieren porciones no negativas.",
        "fabrica": "x₁, x₂ y x₃ cuentan sillas, mesas y escritorios. Las filas representan madera (m²), tornillos y horas. Las cantidades deben ser enteras y no negativas.",
        "fondos": "x₁, x₂ y x₃ son montos en dólares en los fondos al 4 %, 6 % y 8 %. Deben ser no negativos. La última fila impone que el tercer monto sea el doble del primero.",
    }
    r["resumen"].insert(0,ficha("Modelo e incógnitas", nota=definiciones[contexto]))
    if contexto == "minas":
        dias = numero(d["dias"])
        if dias < 0:
            raise ValueError("Los días de operación no pueden ser negativos.")
        v1 = columnas(A)[0]
        r["solucion"].insert(0,ficha("a) Producción de la primera mina",
            num(dias) + vec(v1) + "=" + vec([v*dias for v in v1]),
            nota="Primera componente en toneladas de cobre y segunda en kg de plata."))
    if x is None:
        nota = "No existe una solución que satisfaga simultáneamente las cantidades pedidas."
    elif s["variables_libres"]:
        nota = "Hay que restringir la familia a valores no negativos" + (" y enteros." if contexto=="fabrica" else ".")
    elif any(v<0 or (contexto=="fabrica" and v.denominator!=1) for v in x):
        nota = "La solución algebraica viola las restricciones del modelo. Las cantidades pedidas no son factibles."
    else:
        unidad = {"minas":"días","cereales":"porciones","fabrica":"unidades","fondos":"dólares"}[contexto]
        nota = "La solución satisface las restricciones. Cantidades en " + unidad + " y en el orden de las incógnitas."
    r["solucion"].append(ficha("Interpretación", vec(x) if x is not None else "",nota=nota))


def sistema(e,d):
    A,b = dados(d["M"])
    if e["seleccion"] == "cramer":
        s = resolver_desde_interfaz({"textos_A":_cadenas(A),"textos_b":list(map(str,b)),"metodo":"cramer"})
        r = _resumen_sistema(A,b,s)
        detalle = s["detalleMetodo"]
        r["verificacion"]["det"] = str(detalle["determinante"])
        r["verificacion"]["determinantes_cramer"] = detalle.get("determinantes_cramer", [])
        r["verificacion"]["x"] = detalle.get("solucion")
        r["procedimiento"].append(ficha("Condición de Cramer", r"\det(A)=" + num(detalle["determinante"])))
        if detalle["matrices_cramer"]:
            matrices = [A,*detalle["matrices_cramer"]]
            razones = [detalle["determinante"],*detalle["determinantes_cramer"]]
            for i,(M,det) in enumerate(zip(matrices,razones)):
                nombre = "A" if i==0 else rf"A_{{{i}}}"
                r["procedimiento"].append(ficha("Matriz de coeficientes" if i==0 else f"Sustituir la columna {i} por b",
                                               nombre + "=" + mat(M)))
                desarrollar_determinante([[Fraction(v) for v in f] for f in M],r,{},
                                         "sarrus" if len(A)==3 else "cofactores",simbolo=nombre)
                if i:
                    r["procedimiento"].append(ficha("Cociente de determinantes",
                        rf"x_{{{i}}}=\frac{{\det({nombre})}}{{\det(A)}}="
                        + r"\frac{" + _escalar(det) + "}{" + _escalar(razones[0]) + "}=" + num(detalle["solucion"][i-1])))
        else:
            r["procedimiento"].append(ficha("Cramer no aplicable", nota="El determinante se anuló. La clasificación se obtiene de los rangos."))
        return r
    r,s = _resolver_gauss(A,b)
    if e.get("forma")=="pertenencia":
        nota = ("b pertenece al espacio generado por las columnas de A. La solución da los coeficientes."
                if s["es_combinacion_lineal"] else "b no pertenece al espacio generado por las columnas de A.")
        r["solucion"].append(ficha("Pertenencia al generado", nota=nota))
    if e["numero"] in (35,36):
        nota = ("La solución incluye vectores distintos del vector cero." if s["tiene_solucion_no_trivial"] else s["clasificacion"])
        r["solucion"].append(ficha("Conclusión", nota=nota))
    if e["numero"] in (10,11,49):
        nota = {"unica":"La intersección es un único punto.","infinitas":"La intersección es la familia parametrizada.",
                "inconsistente":"Las ecuaciones no tienen puntos en común."}[s["tipo"]]
        r["solucion"].append(ficha("Intersección",nota=nota))
    if e.get("contexto"):
        _vincular_contexto(r,s,A,b,e["contexto"],d)
    if len(A[0]) in (2,3) and e["numero"] not in (35,36,37,38,39,40,41,42,50,57,59,60):
        r["grafica"]={"sistema":s}
    return r


def _cadenas(M):
    return [list(map(str,f)) for f in M]


def formas(e,d):
    r = resultado()
    clasificaciones = []
    criterios = ("Filas nulas al final","Pivotes desplazados hacia la derecha","Ceros bajo cada pivote",
                 "Pivotes iguales a uno","Ceros arriba de cada pivote")
    for c in e["campos"]:
        k = c["id"]
        M = filas(d[k],"la matriz "+k)
        a = analizar_forma(M)
        clasificaciones.append(a["clasificacion"])
        r["solucion"].extend([ficha(k+") "+a["clasificacion"],mat(M)),
                              tabla("Justificación del inciso "+k, ["Condición","Veredicto"],
                                   ((q,"Sí" if v else "No") for q,v in zip(criterios,a["propiedades"])))])
    r["verificacion"] = clasificaciones
    return r


def pivotes(e,d):
    A = filas(d["A"],"A")
    a = lineal(A)
    posiciones = _posiciones(a["rref"])
    r = resultado(_tabla_pivotes("Posiciones pivote en la matriz original", A, posiciones))
    registrar_reduccion(r,a)
    r["solucion"].extend([ficha("Forma escalonada",mat(a["ref"])),
                         _tabla_pivotes("Posiciones pivote en RREF",a["rref"],posiciones),
                         ficha("Columnas pivote", ", ".join(str(i+1) for i in a["pivotes"]))])
    r["verificacion"] = {"rref":_cadenas(a["rref"]),"pivotes":a["pivotes"]}
    return r


def producto_vector(e,d):
    A = filas(d["A"],"A")
    v = vector(d["v"],"v",len(A[0]))
    y = aplicar(A,v)
    r = resultado(ficha("Datos", "A=" + mat(A), "v=" + vec(v)))
    r["procedimiento"].append(ficha("Producto fila por columna",
        *(rf"(Av)_{{{i}}}={suma_productos(f,v)}={num(z)}" for i,(f,z) in enumerate(zip(A,y),1))))
    r["solucion"].append(ficha("Combinación de columnas",
        "Av=" + combinacion_latex(v, [vec(c) for c in columnas(A)]) + "=" + vec(y)))
    r["verificacion"] = list(map(str,y))
    return r


def distributiva(e,d):
    A = filas(d["A"],"A")
    u,v = (vector(d[k],k,len(A[0])) for k in "uv")
    suma = [x+y for x,y in zip(u,v)]
    izq = aplicar(A,suma)
    au,av = (aplicar(A,w) for w in (u,v))
    der = [x+y for x,y in zip(au,av)]
    r = resultado(ficha("Preparar la suma", "u+v=" + vec(u) + "+" + vec(v) + "=" + vec(suma)))
    for t,w,z in (("u+v",suma,izq),("u",u,au),("v",v,av)):
        r["procedimiento"].append(ficha("Producto con "+t,
            *(rf"[A({t})]_{{{i}}}={suma_productos(f,w)}={num(y)}" for i,(f,y) in enumerate(zip(A,z),1))))
    r["solucion"].append(ficha("Calcular ambos miembros",
        "A(u+v)=" + vec(izq), "Au+Av=" + vec(au) + "+" + vec(av) + "=" + vec(der)))
    r["comprobacion"].append(ficha("Distributividad", "A(u+v)=Au+Av", nota="Ambas columnas coinciden componente a componente."))
    r["verificacion"] = [list(map(str,f)) for f in (izq,der)]
    return r


def _incorporar(r,a,prefijo=""):
    for k in ("resumen","procedimiento","solucion","comprobacion"):
        r[k].extend({**f,"titulo":prefijo+f["titulo"]} for f in a[k])


def sumas(e,d):
    r = resultado()
    salidas = []
    for k in "ab":
        u = vector(d["u"+k],"u")
        v = vector(d["v"+k],"v",len(u))
        a = desarrollar_operaciones("suma",u,v)
        doble = [2*y for y in v]
        b = desarrollar_operaciones("resta",u,doble)
        r["procedimiento"].append(ficha(k+") Multiplicar primero por 2", "2v=2"+vec(v)+"="+vec(doble)))
        _incorporar(r,a,k+") ")
        _incorporar(r,b,k+") ")
        salidas.extend([[str(x+y) for x,y in zip(u,v)], [str(x-y) for x,y in zip(u,doble)]])
    r["verificacion"] = salidas
    return r


def parametro(e,d):
    V = filas(d["V"],"los vectores")
    objetivo = d["y"].split()
    if len(objetivo)!=len(V[0]) or objetivo.count("h")!=1:
        raise ValueError("Escribe un vector de la misma dimensión con una componente h.")
    b = [Fraction(0) if v=="h" else numero(v) for v in objetivo]
    c = [Fraction(v=="h") for v in objetivo]
    A = columnas(V)
    M = [f+[-u] for f,u in zip(A,c)]
    a = lineal(M,b)
    r = resultado(ficha("Pertenencia a Gen", r"[v_1\ \cdots\ v_m]\,s=b_0+h\,e_j",
                        "b_0=" + vec(b), "e_j=" + vec(c)),
                  ficha("Llevar h al primer miembro", mat([f+[v] for f,v in zip(M,b)],len(M[0]))))
    registrar_reduccion(r,a,len(M[0]))
    x = a["particular"]
    valor = None
    if x is None:
        nota = "No hay valor de h que haga compatible el sistema."
    elif any(v[-1] for v in a["nulo"]):
        nota = "Todo h real es admisible, porque la última componente varía libremente en la familia."
        valor = "todos"
    else:
        nota = "El último componente fija el único valor admisible de h."
        valor = str(x[-1])
        r["comprobacion"].append(ficha("Reconstruir el vector objetivo",
            mat(A)+vec(x[:-1])+"="+vec(aplicar(A,x[:-1]))+"="+vec([u+x[-1]*v for u,v in zip(b,c)])))
    r["solucion"].append(ficha("Resultado para h", "h="+num(valor) if valor not in (None,"todos") else "",
                               nota=nota))
    if x is not None:
        r["solucion"].append(ficha("Coeficientes de combinación y parámetro",familia(x,a["nulo"])))
    r["verificacion"] = valor
    return r


def _independencia(r,V,prefijo="",expresiones=None):
    A = columnas(V)
    a = lineal(A,[Fraction(0)]*len(A))
    registrar_reduccion(r,a,len(V))
    independiente = len(a["pivotes"])==len(V)
    r["solucion"].append(ficha(prefijo+("Linealmente independientes" if independiente else "Linealmente dependientes"),
        mat(a["rref"],len(V)), nota="Solo existe la solución trivial." if independiente else "Hay una relación no trivial."))
    if not independiente:
        coef = a["nulo"][0]
        terminos = ([r"\left("+p+r"\right)" for p in expresiones] if expresiones else list(map(vec,V)))
        r["comprobacion"].append(ficha(prefijo+"Relación de dependencia",
            combinacion_latex(coef,terminos)+"="+("0" if expresiones else vec(aplicar(A,coef)))))
    return independiente


def independencia(e,d):
    r = resultado()
    if "pares" in e:
        v = {k:vector(d[k],k,3) for k in "uvwz"}
        r["verificacion"] = [_independencia(r,[v[x] for x in par],i+") {"+", ".join(par)+"} · ")
                             for i,par in zip(e["incisos"],e["pares"])]
    else:
        r["verificacion"] = _independencia(r,filas(d["V"],"la familia"))
    return r


def polinomios(e,d):
    p = [leer_polinomio(v,1) for v in d["P"].splitlines() if v.strip()]
    if not 1<=len(p)<=6:
        raise ValueError("Escribe de uno a seis polinomios.")
    n = max((k[0] for P in p for k in P),default=0)+1
    V = [[P.get((k,),Fraction(0)) for k in range(n)] for P in p]
    expresiones = [polinomio_latex(P).replace("x_{1}","x") for P in p]
    base = ["1","x",*(rf"x^{k}" for k in range(2,n))][:n]
    r = resultado(ficha("Coordenadas en la base ordenada",
        r"\mathcal B=\left("+", ".join(base)+r"\right)",
        *(expr+r"\longmapsto "+vec(v) for expr,v in zip(expresiones,V))))
    r["verificacion"] = _independencia(r,V,expresiones=expresiones)
    return r


def _especie(texto):
    carga = re.search(r"\^([1-9]\d*)?([+-])$",texto)
    formula = texto[:carga.start()] if carga else texto
    tokens = re.findall(r"[A-Z][a-z]?|\d+|[()]",formula)
    if not tokens or "".join(tokens)!=formula or len(tokens)>60:
        raise ValueError("Usa fórmulas como H2O, Ca(OH)2 o Ca^2+.")
    pila = [{}]
    i = 0
    while i<len(tokens):
        t = tokens[i]
        i += 1
        if t=="(":
            pila.append({})
            continue
        if t==")" and len(pila)>1 and pila[-1]:
            grupo = pila.pop()
        elif t[0].isupper():
            grupo = {t:1}
        else:
            raise ValueError("Revisa los subíndices y los paréntesis de las especies.")
        cantidad = int(tokens[i]) if i<len(tokens) and tokens[i].isdigit() else 1
        i += int(i<len(tokens) and tokens[i].isdigit())
        if not 1<=cantidad<=999:
            raise ValueError("Los subíndices deben estar entre 1 y 999.")
        for elemento,n in grupo.items():
            pila[-1][elemento] = pila[-1].get(elemento,0)+n*cantidad
    if len(pila)!=1:
        raise ValueError("Falta cerrar un grupo en la fórmula.")
    return pila[0],(int(carga[1] or 1)*(1 if carga[2]=="+" else -1)) if carga else 0


def modelo_balance(d):
    reactivos,productos = (d[k].split() for k in ("reactivos","productos"))
    especies = reactivos+productos
    if not 1<=len(reactivos) or not 1<=len(productos) or len(especies)>8:
        raise ValueError("Escribe reactivos y productos, con hasta ocho especies en total.")
    datos = [_especie(formula) for formula in especies]
    elementos = sorted({e for atomos,_ in datos for e in atomos})
    conteos = [[m.get(k,0) for k in elementos]+([c] if any(z for _,z in datos) else []) for m,c in datos]
    etiquetas = elementos+(["Carga"] if len(conteos[0])>len(elementos) else [])
    corte = len(reactivos)
    A = [[Fraction(v*(1 if j<corte else -1)) for j,v in enumerate(f)] for f in zip(*conteos)]
    b = [Fraction(0)]*len(A)
    return A, b, reactivos, productos, conteos, etiquetas


def balance(e,d):
    A, b, reactivos, productos, conteos, etiquetas = modelo_balance(d)
    especies = reactivos + productos
    corte = len(reactivos)
    a = lineal(A,b)
    r = resultado(tabla("Asignar variables y contar por especie",["Variable","Especie",*etiquetas],
                         ((f"x{i}",s,*v) for i,(s,v) in enumerate(zip(especies,conteos),1))),
                  ficha("Sistema homogéneo de conservación", sistema_latex(A,b),mat(A)+r"x=0",
                        nota="Los reactivos cuentan como positivos y los productos como negativos."))
    registrar_reduccion(r,a,len(especies))
    if len(a["nulo"])!=1:
        r["solucion"].append(ficha("Balance",nota="La nulidad no es uno. Estas especies no determinan un balance proporcional único."))
        r["verificacion"] = None
        return r
    v = a["nulo"][0]
    signo = -1 if v[0]<0 else 1
    enteros = [int(z*lcm(*(q.denominator for q in v)))*signo for z in v]
    if any(z<=0 for z in enteros):
        r["solucion"].append(ficha("Balance",nota="La relación no admite coeficientes estrictamente positivos para todas las especies."))
        r["verificacion"] = None
        return r
    divisor = gcd(*enteros)
    coefs = [x//divisor for x in enteros]
    terminos = [f"{x} {s}" if x!=1 else s for x,s in zip(coefs,especies)]
    r["solucion"].append(ficha("Coeficientes mínimos", "x="+vec(coefs),
        nota=" + ".join(terminos[:corte])+" → "+" + ".join(terminos[corte:])+". Las columnas son dependientes."))
    r["comprobacion"].append(tabla("Conservar átomos y carga",["Magnitud","Reactivos","Productos"],
        ((k,sum(x*v[i] for x,v in zip(coefs[:corte],conteos[:corte])),
          sum(x*v[i] for x,v in zip(coefs[corte:],conteos[corte:]))) for i,k in enumerate(etiquetas))))
    r["verificacion"] = coefs
    return r


def modelo_flujos(d):
    entradas,salidas = (vector(d[k],k,5) for k in ("entradas","salidas"))
    if min(*entradas,*salidas)<0:
        raise ValueError("Las entradas y salidas externas deben ser no negativas.")
    nodos = list("AEBDC")
    arcos = [("A","E"),("B","A"),("E","B"),("B","D"),("C","B"),("D","C")]
    A = [[Fraction((n==v)-(n==u)) for u,v in arcos] for n in nodos]
    b = [s-i for i,s in zip(entradas,salidas)]
    return A, b, nodos, entradas, salidas


def flujos(e,d):
    A, b, nodos, entradas, salidas = modelo_flujos(d)
    r,s = _resolver_gauss(A,b)
    r["resumen"].insert(0,tabla("Flechas y cantidades externas",["Nodo","Entrada externa","Salida externa"],
                                 ((n,str(i),str(o)) for n,i,o in zip(nodos,entradas,salidas)),
                                 nota="x₁: A → E, x₂: B → A, x₃: E → B, x₄: B → D, x₅: C → B, x₆: D → C. "
                                      "Se exige entrada = salida en cada nodo y xⱼ ≥ 0."))
    if s["tipo"]=="inconsistente":
        r["solucion"].append(ficha("Flujo no factible",nota="El total de las entradas externas difiere del total de salidas."))
        return r
    a = [Fraction(x) for x in s["solucion_particular"]]
    direcciones = [[Fraction(x) for x in f] for f in s["direcciones"]]
    # Con la topología de la guía cada componente depende, a lo sumo, de uno de los dos flujos libres.
    limites = [max(-a[i]/v for i,v in enumerate(c) if v>0) for c in direcciones]
    minimos = [a[i]+sum(t*v[i] for t,v in zip(limites,direcciones)) for i in range(6)]
    r["procedimiento"].append(ficha("Imponer no negatividad a las ramas",
        *(rf"t_{{{j}}}\geq {num(lim)}" for j,lim in enumerate(limites,1)),
        nota="Cada cota se obtiene de la rama más restrictiva que depende de ese parámetro."))
    r["solucion"].append(tabla("Flujos mínimos solicitados",["Rama","Mínimo"],((f"x{j+1}",str(minimos[j])) for j in (1,2,3,4))))
    r["comprobacion"].append(ficha("Balance en los mínimos",mat(A)+vec(minimos)+"="+vec(b)))
    r["verificacion"]["minimos"] = list(map(str,minimos))
    return r


def modelo_economia(d):
    P = filas(d["intercambio"],"la tabla de intercambio")
    precio = numero(d["precio"])
    if len(P)!=3 or len(P[0])!=3 or precio<0 or any(v<0 for f in P for v in f) or any(sum(c)!=1 for c in columnas(P)):
        raise ValueError("La tabla necesita tres sectores, participaciones no negativas y columnas que sumen 1.")
    A = [[Fraction(i==j)-v for j,v in enumerate(f)] for i,f in enumerate(P)]
    b = [Fraction(0)]*3+[precio]
    return A + [[Fraction(0), Fraction(0), Fraction(1)]], b, P, precio


def economia(e,d):
    A, b, P, precio = modelo_economia(d)
    r,s = _resolver_gauss(A,b)
    sectores = ["Energía","Manufactura","Servicios"]
    r["resumen"].insert(0,tabla("Compradores por fila, vendedores por columna",
        ["Sector",*sectores],((k,*map(str,f)) for k,f in zip(sectores,P)),
        nota="p contiene los precios de producción. Los ingresos de cada sector deben igualar sus gastos."))
    r["resumen"].insert(1,ficha("Ecuación de equilibrio", "p=Pp", r"(I-P)p=0,\quad p_3="+num(precio)))
    if s["tipo"]=="unica":
        x = [Fraction(v) for v in s["solucion_particular"]]
        r["comprobacion"].append(ficha("Precios de equilibrio", "Pp="+vec(aplicar(P,x))+"="+vec(x)))
    return r


def _arbol(e,d):
    a,b,c = ({"op":"matriz","nombre":k} for k in "ABC")
    esc = {"op":"escalar","nombre":"c1","simbolo":"r" if e["numero"] in (66,67) else "c"}
    binaria = lambda op,x,y: {"op":op,"args":[x,y]}
    trans = lambda x: {"op":"transpuesta","args":[x]}
    prod = lambda x,y: binaria("producto",x,y)
    resta = lambda x,y: binaria("resta",x,y)
    suma = lambda x,y: binaria("suma",x,y)
    n = e["numero"]
    if n==64:
        return [prod(resta(a,prod(esc,b)),c)]
    if n==65:
        return [prod(a,resta(b,prod(esc,c)))]
    if n in (66,67):
        return [binaria("igualdad",trans(prod(esc,suma(a,b))),prod(esc,suma(trans(a),trans(b))))]
    return [resta(trans(a),prod(a,b)),resta(prod(a,b),trans(b))]


def expresiones(e,d):
    r = resultado()
    matrices = {k:_cadenas(filas(d[k],k)) for k in "ABC" if k in d}
    datos = {"matrices":matrices,"escalares":{"c1":d.get("c","0")},"detalle_entradas":True}
    calculados = []
    for i,a in enumerate(_arbol(e,d)):
        prefijo = "ab"[i]+") " if e["numero"]==68 else ""
        respuesta = ejecutar_expresion({**datos,"arbol":a,"mostrar_analisis":False,"incluir_valor":True})
        _incorporar(r,respuesta,prefijo)
        calculados.append(respuesta["valor"])
    r["verificacion"] = calculados[0] if len(calculados)==1 else calculados
    return r


def det_producto(e,d):
    A,B = (filas(d[k],k) for k in "AB")
    if any(len(M)!=len(M[0]) for M in (A,B)) or len(A)!=len(B):
        raise ValueError("A y B deben ser cuadradas del mismo orden.")
    AB = producto(A,B)
    r = resultado(ficha("Producto", "AB="+mat(A)+mat(B)+"="+mat(AB)))
    valores = [determinante(M) for M in (A,B,AB)]
    for M,k in zip((A,B,AB),("A","B","AB")):
        desarrollar_determinante(M,r,{},"sarrus" if len(A)==3 else "cofactores",simbolo=k)
    dab = num(valores[-1])
    r["comprobacion"].append(ficha("Compatibilidad de los dos miembros",
        r"\det(A)\det(B)="+_escalar(valores[0])+_escalar(valores[1])+"="+dab,r"\det(AB)="+dab))
    r["verificacion"] = list(map(str,valores))
    return r


def det_guia(e,d):
    A = filas(d["A"],"la matriz")
    if len(A)!=len(A[0]):
        raise ValueError("El determinante requiere una matriz cuadrada.")
    if e["numero"]==74:
        M = [f[:] for f in A]
        r = resultado(ficha("Matriz original",mat(A)))
        col = min(range(len(M)),key=lambda j: sum(bool(f[j]) for f in M))
        opciones = [i for i,f in enumerate(M) if f[col]]
        if opciones:
            i = min(opciones,key=lambda k: abs(M[k][col]))
            r["procedimiento"].append(ficha("Elegir la columna con más ceros",
                nota=f"La columna {col+1} ya tiene {len(M)-len(opciones)} ceros. Crear ceros solo en esta columna reduce la expansión a un cofactor."))
            for j in opciones:
                if j==i:
                    continue
                k = -M[j][col]/M[i][col]
                M[j] = [u+k*v for u,v in zip(M[j],M[i])]
                r["procedimiento"].append(ficha("Reemplazo que conserva el determinante",
                    rf"F_{{{j+1}}}\leftarrow F_{{{j+1}}}+"+_escalar(k)+rf"F_{{{i+1}}}",mat(M)))
        valor = desarrollar_determinante(M,r,{},"cofactores")
    else:
        nombre = "B" if e["numero"] in (70,72,73) else "A"
        r = resultado(ficha("Datos",nombre+"="+mat(A)))
        valor = desarrollar_determinante(A,r,{},e["seleccion"],todos=e["opcion"]=="ambos",simbolo=nombre)
        if e["opcion"]=="ambos":
            inv = desarrollar_inversa(A,r,e["seleccion"])
            r["verificacion"] = {"det":str(valor),"inversa":_cadenas(inv) if inv else None}
            return r
    if e["numero"]==75:
        r["comprobacion"].append(ficha("Independencia de las columnas", r"\det(A)="+num(valor),
            nota="Los vectores son linealmente independientes." if valor else "Los vectores son linealmente dependientes."))
    r["verificacion"] = {"det":str(valor)}
    return r


def lu(e,d):
    A,L,U = (filas(d[k],k) for k in "ALU")
    b = vector(d["b"],"b",len(A))
    s = resolver_con_factores(L,U,b)
    if s["producto_LU"]!=A:
        raise ValueError("El producto de los factores editados debe reproducir la matriz A.")
    r = resultado(ficha("Verificar los factores dados", "LU="+mat(L)+mat(U)+"="+mat(A)))
    for nombre,etapa in (("Ly = b",s["etapa_Ly"]),("Ux = y",s["etapa_Ux"])):
        corte = len(etapa["inicial"][0])-1
        r["procedimiento"].append(ficha("Aumentada inicial · "+nombre,mat(etapa["inicial"],corte)))
        r["procedimiento"].extend(ficha(p["descripcion"],mat(p["matriz"],corte)) for p in etapa["pasos"])
        r["procedimiento"].append(ficha("Aumentada reducida · "+nombre,mat(etapa["reducida"],corte)))
    x = s.get("solucion")
    r["solucion"].append(ficha("Primera sustitución", "y="+vec(s["y"])))
    r["solucion"].append(ficha("Segunda sustitución", familia(x,s["sistema"].get("direcciones",[])),
                               nota=s["sistema"]["clasificacion"]))
    r["comprobacion"].append(ficha("Comprobar en los sistemas originales",mat(L)+vec(s["y"])+"="+vec(b)))
    if x is not None:
        r["comprobacion"].extend([ficha("Comprobar Ux = y",mat(U)+vec(x)+"="+vec(s["y"])),
                                 ficha("Comprobar Ax = b",mat(A)+vec(x)+"="+vec(aplicar(A,x)))])
    r["verificacion"] = {"y":list(map(str,s["y"])),"x":list(map(str,x)) if x is not None else None}
    return r
