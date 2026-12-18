"""Verificación independiente de las precargas y del resultado de los 131 numerales."""
from decimal import Decimal, localcontext
from fractions import Fraction
import json
import math
import re
import unittest

import sympy as sp

from modulos.banco_examen import catalogo, formar_sistema
from modulos.operaciones_web import ejecutar_operacion


def _matriz(texto):
    return sp.Matrix([[sp.Rational(v) for v in f.split()] for f in texto.splitlines()])


def _vector(texto):
    return sp.Matrix([sp.Rational(v) for v in texto.split()])


def _cadenas(M):
    return [[str(v) for v in f] for f in M.tolist()]


def _sistema(M):
    A, b = M[:,:-1], M[:,-1]
    reducida, pivotes = M.rref()
    libres = [j for j in range(A.cols) if j not in pivotes]
    if A.cols in pivotes:
        return {"tipo":"inconsistente","rref":_cadenas(reducida),"x":None,"libres":libres}
    general, variables = A.gauss_jordan_solve(b)
    particular = general.subs({v:0 for v in variables})
    return {"tipo":"infinitas" if libres else "unica","rref":_cadenas(reducida),
            "x":list(map(str,particular)),"libres":libres}


def _raiz_numerica(e,d):
    x = sp.Symbol("x")
    f = sp.sympify(re.sub(r"(\d)x",r"\1*x",d["funcion"]).replace("^","**"),locals={"x":x})
    g = sp.diff(f,x)
    with localcontext() as ctx:
        ctx.prec = 48

        def evaluar(formula,t):
            return Decimal(str(formula.subs(x,sp.Rational(str(t))).evalf(48)))

        a = Decimal(d["a"])
        b = Decimal(d["b"]) if "b" in d else None
        tol = Decimal(d["tolerancia"])
        anterior = None if b is not None else a
        fijo = e["criterio"] == "fijo"
        porcentaje = None
        estado = "fijo" if fijo else "limite"
        for k in range(1,int(d["max_iter"])+1):
            punto = (a+b)/2 if b is not None else anterior-evaluar(f,anterior)/evaluar(g,anterior)
            y = evaluar(f,punto)
            porcentaje = 100*abs(1-anterior/punto) if anterior is not None and punto else None
            if y==0:
                estado = "exacta"
                break
            if not fijo and porcentaje is not None and porcentaje<tol:
                estado = "tolerancia"
                break
            if b is not None:
                if evaluar(f,a)*y<0:
                    b = punto
                else:
                    a = punto
            anterior = punto
    return {"x":float(punto),"k":k,"estado":estado,
            "porcentaje":float(porcentaje) if porcentaje is not None else None,"residuo":float(y)}


def _iteraciones(d):
    lineas = [[Fraction(v) for v in f.split()] for f in d["M"].splitlines()]
    n = len(lineas)
    x0 = [Fraction(v) for v in d["x0"].split()]
    tol = Fraction(d["tolerancia"])
    salidas = {}
    for metodo, simultaneo in (("Gauss-Seidel",False),("Jacobi",True)):
        x = x0[:]
        primera = None
        for k in range(1, int(d["maximo"])+1):
            anterior = x[:]
            for i,fila in enumerate(lineas):
                origen = anterior if simultaneo else x
                x[i] = (fila[-1]-sum(fila[j]*origen[j] for j in range(n) if i!=j))/fila[i]
            if k==1:
                primera = list(map(float,x))
            porcentajes = [abs(100*(a-b)/a) if a else None for a,b in zip(x,anterior)]
            cumple = all(p is not None and p<tol for p in porcentajes)
            if cumple:
                break
        error = max(abs(sum(a*b for a,b in zip(f,x))-f[-1]) for f in lineas)
        salidas[metodo] = {"k":k,"x":list(map(float,x)),
            "porcentajes":[float(v) if v is not None else None for v in porcentajes],
            "residuo":float(error),"cumple":cumple,"primera":primera}
    return salidas


def esperado(e):
    """Construye una referencia con herramientas independientes de la app."""
    n, operacion = e["numero"], e["operacion"]
    d = {f["id"]:f["valor"] for f in e["campos"]}
    if operacion == "sistema":
        M = _matriz(d["M"])
        z = _sistema(M)
        if e["seleccion"]=="cramer":
            A = M[:,:-1]
            z["det"] = str(A.det())
            z["determinantes_cramer"] = []
            for j in range(A.cols):
                Aj = A.copy()
                Aj[:,j] = M[:,-1]
                z["determinantes_cramer"].append(str(Aj.det()))
        return z
    if operacion == "formas":
        R, E, N = "Forma escalonada reducida","Solo forma escalonada","No está en forma escalonada"
        return [R,R,N,E,E] if n==12 else [R,E,N]
    if operacion == "pivotes":
        R,pivotes = _matriz(d["A"]).rref()
        return {"rref":_cadenas(R),"pivotes":list(pivotes)}
    if operacion in ("producto_vector","distributiva"):
        A = _matriz(d["A"])
        v = _vector(d["v"])
        if n<60:
            return list(map(str,A*v))
        u = _vector(d["u"])
        return [list(map(str,r)) for r in (A*(u+v),A*u+A*v)]
    if operacion == "sumas":
        salida = []
        for k in "ab":
            u,v = (_vector(d[l+k]) for l in "uv")
            salida.extend(list(map(str,r)) for r in (u+v,u-2*v))
        return salida
    if operacion == "parametro":
        h = sp.Symbol("h")
        A = _matriz(d["V"]).T
        y = sp.Matrix([-4,3,h])
        return str(sp.solve([(v.T*y)[0] for v in A.T.nullspace()],h)[h])
    if operacion == "independencia":
        if n in (44,45):
            return [sp.Matrix.hstack(*(_vector(d[k]) for k in par)).rank()==2 for par in e["pares"]]
        V = _matriz(d["V"])
        return V.rank()==V.rows
    if operacion == "polinomios":
        x = sp.Symbol("x")
        P = [sp.Poly(sp.sympify(re.sub(r"(\d)x",r"\1*x",p).replace("^","**")),x) for p in d["P"].splitlines()]
        return sp.Matrix([[p.nth(k) for k in range(3)] for p in P]).rank()==len(P)
    if operacion == "balance":
        return {51:[2,3,4,3],52:[3,1,1,3,3],53:[2,1,3,1,1],54:[1,6,2,3],55:[6,6,1,6]}[n]
    if operacion == "flujos":
        M = sp.Matrix([[-1,1,0,0,0,0,50],[1,0,-1,0,0,0,-40],[0,-1,1,-1,1,0,0],
                       [0,0,0,1,0,-1,50],[0,0,0,0,1,-1,60]])
        return {**_sistema(M),"minimos":["0","50","40","50","60","0"]}
    if operacion == "economia":
        P = _matriz(d["intercambio"])
        return _sistema((sp.eye(3)-P).col_join(sp.Matrix([[0,0,1]])).row_join(sp.Matrix([0,0,0,100])))
    if operacion == "expresiones":
        A,B = (_matriz(d[k]) for k in "AB")
        if n==68:
            return [_cadenas(A.T-A*B),_cadenas(A*B-B.T)]
        c = sp.Rational(d["c"])
        if n in (66,67):
            return [_cadenas((c*(A+B)).T),_cadenas(c*(A.T+B.T))]
        C = _matriz(d["C"])
        return _cadenas((A-c*B)*C if n==64 else A*(B-c*C))
    if operacion == "determinante":
        A = _matriz(d["A"])
        z = {"det":str(A.det())}
        if n>=77:
            z["inversa"] = _cadenas(A.inv()) if A.det() else None
        return z
    if operacion == "det_producto":
        A,B = (_matriz(d[k]) for k in "AB")
        return list(map(str,(A.det(),B.det(),(A*B).det())))
    if operacion == "lu":
        A,L,U = (_matriz(d[k]) for k in "ALU")
        b = _vector(d["b"])
        assert L*U==A
        y = L.inv()*b
        return {"y":list(map(str,y)),"x":list(map(str,U.inv()*y))}
    if operacion == "posicional":
        return [str(int(c["valor"],b)) for c,b in zip(e["campos"],e["bases"])]
    if operacion == "propagacion":
        x,dx = Fraction(d["x"]),Fraction(d["dx"])
        dif,exacto = 3*x*x*dx,(x+dx)**3-x**3
        return list(map(float,(dif,exacto,exacto-dif)))
    if operacion == "comparacion":
        return [[1.,.01],[1.,10.]]
    if operacion == "maclaurin":
        x = Fraction(d["x"])
        serie = 0
        for k in range(100):
            termino = x**k/math.factorial(k)
            serie += termino
            if k and abs(100*termino/serie)<Fraction(d["tolerancia"]):
                return {"k":k,"suma":float(serie),"error":float(abs(100*termino/serie))}
    if operacion == "raices":
        return _raiz_numerica(e,d)
    if operacion == "iterativos":
        return _iteraciones(d)
    raise AssertionError(f"Falta una referencia independiente para {n}")


def contrastar(obtenido, referencia, ruta="resultado"):
    if isinstance(referencia, float):
        assert isinstance(obtenido,(float,int)) and math.isclose(obtenido,referencia,rel_tol=1e-8,abs_tol=2e-9), (
            ruta,obtenido,referencia)
    elif isinstance(referencia,dict):
        assert obtenido.keys()==referencia.keys(), (ruta,obtenido.keys(),referencia.keys())
        for k,v in referencia.items():
            contrastar(obtenido[k],v,ruta+"."+k)
    elif isinstance(referencia,list):
        assert len(obtenido)==len(referencia), (ruta,obtenido,referencia)
        for i,(a,b) in enumerate(zip(obtenido,referencia)):
            contrastar(a,b,f"{ruta}[{i}]")
    else:
        assert obtenido==referencia, (ruta,obtenido,referencia)


class Banco(unittest.TestCase):
    def test_catalogo_completo_y_contraste_de_131_ejercicios(self):
        banco = catalogo()
        self.assertEqual(list(banco),list(range(1,132)))
        for n,e in banco.items():
            with self.subTest(ejercicio=n):
                self.assertTrue(e["enunciado"] and e["metodo"] and e["evidencia"] and 3<=e["pagina"]<=26)
                self.assertTrue(e["campos"])
                self.assertEqual(len({f["id"] for f in e["campos"]}),len(e["campos"]))
                r = ejecutar_operacion({"accion":"banco_examen","numero":n})
                json.dumps(r,allow_nan=False)
                self.assertTrue(r["solucion"] or r.get("metodos"))
                contrastar(r["verificacion"],esperado(e),str(n))

    def test_modelos_precargados_como_sistemas(self):
        for n in (51, 52, 53, 54, 55, 56, 58):
            with self.subTest(ejercicio=n):
                e = catalogo()[n]
                datos = formar_sistema({"numero": n})
                self.assertEqual(e["sistema"], datos)
                z = ejecutar_operacion({"accion": "sistemas", "metodo": "gauss-jordan", **datos})
                referencia = esperado(e)
                if e["operacion"] == "balance":
                    aumentada = sp.Matrix([[sp.Rational(v) for v in fila] for fila in z["matriz_rref"]])
                    self.assertEqual(aumentada * sp.Matrix([*referencia, 0]), sp.zeros(aumentada.rows, 1))
                    self.assertEqual(len(z["variables_libres"]), 1)
                else:
                    self.assertEqual(z["matriz_rref"], referencia["rref"])
                    self.assertEqual(z["tipo"], referencia["tipo"])

    def test_figuras_y_precargas_compartidas(self):
        banco = catalogo()
        self.assertEqual([n for n,e in banco.items() if e.get("figura")],[11,56,57])
        for a,b in [(126,127),(128,129),(130,131)]:
            self.assertEqual(banco[a]["campos"],banco[b]["campos"])
            self.assertEqual([banco[a]["seleccion"],banco[b]["seleccion"]],["Gauss-Seidel","Jacobi"])

    def test_minimos_no_negativos_desde_ecuaciones(self):
        entrada = {"accion": "sistemas", "metodo": "gauss-jordan", "minimos_no_negativos": True}
        separados = ejecutar_operacion({**entrada, "ecuaciones": "x1 + x2 = 3/2"})
        self.assertEqual(separados["minimos_no_negativos"], {"estado": "calculado", "valores": ["0", "0"]})
        inviable = ejecutar_operacion({**entrada, "ecuaciones": "x1 + x2 = -1"})
        self.assertEqual(inviable["minimos_no_negativos"], {"estado": "inviable"})
        self.assertEqual(inviable["tipo"], "infinitas")

    def test_se_pueden_editar_y_validar_los_campos(self):
        d = {"accion":"banco_examen","numero":97,"campos":{"b":"0 0 0"}}
        self.assertEqual(ejecutar_operacion(d)["verificacion"]["x"],["0","0","0"])
        d = {"accion":"banco_examen","numero":108,"campos":{"tolerancia":"3"}}
        self.assertEqual(ejecutar_operacion(d)["verificacion"]["k"],3)
        for invalido in (0,132,True,"97"):
            with self.subTest(numero=invalido),self.assertRaises(ValueError):
                ejecutar_operacion({"accion":"banco_examen","numero":invalido})
        with self.assertRaises(ValueError):
            ejecutar_operacion({"accion":"banco_examen","numero":97,"campos":{"seleccion":"cramer"}})


if __name__ == "__main__":
    unittest.main()
