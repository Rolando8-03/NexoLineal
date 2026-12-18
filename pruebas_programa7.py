"""Pruebas de requisitos del Programa 7, dominios y LU con permutaciones."""
import math
import random
import unittest
from fractions import Fraction
from modulos.metodos_numericos import (biseccion, graficar, muestrear_funcion,
    notacion_posicional, calcular_errores, propagacion, punto_flotante, ejecutar_numericos)
from modulos.expresiones_seguras import ExpresionSegura
from modulos.editor_calculo import ejecutar_editor
from modulos.modulo_lu import ejecutar_lu
from modulos.modulo_matrices import producto
import sympy as sp


class Programa7(unittest.TestCase):
    """Contrasta casos del enunciado y límites relevantes para el usuario."""

    def test_cuatro_raices(self):
        for f,a,b,ref in [('x**3-2*x-5',2,3,2.0945514815423),('cos(x)-x',0,1,.73908513321516),
                           ('x**2-2',1,2,math.sqrt(2)),('x**3+x-1',0,1,.68232780382802)]:
            with self.subTest(f=f):
                r=biseccion(f,a,b)
                self.assertEqual((r['teoricas'],r['iteraciones']),(14,14))
                self.assertTrue(r['convergio'])
                self.assertLessEqual(abs(r['raiz']-ref),r['cota']+1e-14)
                self.assertLessEqual(r['cota'],1e-4)
                self.assertTrue(r['referencia']['disponible'])
                self.assertIsNone(r['tabla'][0]['ea'])
                self.assertIsNone(r['tabla'][0]['er'])
                for t in r['tabla']:
                    self.assertEqual(t['xr'],t['a']/2+t['b']/2)
                    self.assertEqual(t['cota'],(t['b']-t['a'])/2)

    def test_raices_desde_latex_y_cero_redondeado(self):
        self.assertEqual(ExpresionSegura(r"f(x)=\frac{x^{2}}{2}-2x").evaluar(6), 6)
        datos = {"funcion": "x+(1e16+1)-1e16", "a": "0", "b": "2",
                 "tolerancia": "1e-6", "max_iter": 30, "opcion": "biseccion", "metodo": "newton"}
        resultado = ejecutar_numericos(datos)
        self.assertEqual(resultado["raiz"], -1)
        self.assertEqual(resultado["estado"], "exacta")
        self.assertEqual(resultado["derivada"], "1")
        with self.assertRaisesRegex(ValueError, "cambio de signo"):
            biseccion(datos["funcion"], 0, 2, comparar=False)

    def test_aproximacion_abierta_no_certifica_raiz(self):
        datos = {"funcion": "x^2-2", "a": "1", "b": "2", "tolerancia": "1e-6",
                 "max_iter": 40, "opcion": "biseccion", "metodo": "newton"}
        resultado = ejecutar_numericos(datos)
        self.assertEqual(resultado["estado"], "tolerancia")
        self.assertIn("sin certificar", resultado["mensaje"])
        self.assertAlmostEqual(resultado["raiz"], math.sqrt(2))

    def test_extremo(self):
        r=biseccion('x**2-1',1,2)
        self.assertEqual((r['raiz'],r['iteraciones'],r['estado']),(1,0,'extremo'))

    def test_sin_cambio(self):
        with self.assertRaisesRegex(ValueError,'cambio de signo'):biseccion('x**2+1',-1,1)

    def test_discontinuidades(self):
        for f,a,b in [('1/x',-1,1),('1/(x-0.137)',0,1),('tan(x)',1,2),('(x-1)/(x-1)',0,2)]:
            with self.subTest(f=f),self.assertRaisesRegex(ValueError,'continuidad|discontinuidad'):
                biseccion(f,a,b)

    def test_maximo_insuficiente(self):
        r=biseccion('cos(x)-x',0,1,max_iter=3)
        self.assertEqual(r['estado'],'limite');self.assertFalse(r['convergio'])
        self.assertGreater(r['cota'],1e-4)

    def test_xr_cero(self):
        r=biseccion('x+0.25',-1,3)
        self.assertEqual(r['tabla'][1]['xr'],0)
        self.assertEqual(r['tabla'][1]['er_estado'],'No definido')
        self.assertIsNone(r['tabla'][1]['er'])

    def test_validacion_entradas(self):
        for argumentos in [('x',1,0,'1e-4',100),('x',0,1,0,100),('x',0,1,-1,100),
                           ('x',0,1,'nan',100),('x',0,1,'1e-4',0),('x',0,1,'1e-4','2.5')]:
            with self.subTest(argumentos=argumentos),self.assertRaises(ValueError): biseccion(*argumentos)

    def test_parser_lista_blanca(self):
        for f in ['__import__("os").system("id")','x.__class__','open("x")','[x for x in (1,2)]','(lambda:1)()', 'sin(x,2)','x[0]','2**100000']:
            with self.subTest(f=f),self.assertRaises(ValueError):ExpresionSegura(f)
        self.assertEqual(ExpresionSegura('2^3 + sen(0)').evaluar(),8)
        self.assertEqual(ExpresionSegura('2**x').evaluar(3),8)

    def test_dominios_muestreo(self):
        f,a,b,tramos,excluidos,dominio=muestrear_funcion('1/(x-0.137)',-1,1)
        self.assertEqual(len(tramos),2)
        self.assertTrue(all(not (seg[0][0]<.137<seg[-1][0]) for seg in tramos))
        for expresion in ['log(x)','sqrt(x)']:
            r=muestrear_funcion(expresion,-2,3)
            self.assertGreater(r[4],0)
            self.assertTrue(all(p[0]>=0 for seg in r[3] for p in seg))
        with self.assertRaises(ValueError):muestrear_funcion('sqrt(x)',-3,-1)

    def test_graficador_png(self):
        for f in ['2*x+1','x**3','1/x','sqrt(x)','2**x','log(x)','sin(x)','abs(x)']:
            with self.subTest(f=f):
                r=graficar(f,-2,3)
                self.assertTrue(r['imagen'].startswith('data:image/png;base64,iVBOR'))
                self.assertEqual(r['puntos'],1601)

    def test_graficador_interactivo_sin_renderizado_png(self):
        from unittest.mock import patch
        for funcion in ["1/x", "sqrt(x)", "e^(2x)", "e^(x^2-3x+2)", "sin(x)"]:
            with self.subTest(funcion=funcion), patch("modulos.metodos_numericos._imagen_grafica", side_effect=AssertionError("Se intentó crear un PNG")):
                r = graficar(funcion, -2, 3, interactiva=True)
                self.assertNotIn("imagen", r)
                self.assertTrue(r["grafica"][0]["segmentos"])
                self.assertEqual(r["tramos"], len(r["grafica"][0]["segmentos"]))
                self.assertTrue(all(math.isfinite(v) for tramo in r["grafica"][0]["segmentos"] for punto in tramo for v in punto))
        r = graficar("x^2-2", 0, 3, raiz=math.sqrt(2), intervalo_raiz=[0,3], interactiva=True)
        self.assertEqual(r["grafica"][1]["segmentos"], [[[math.sqrt(2), 0]]])
        self.assertEqual(r["grafica"][0]["intervalo"], [0,3])

    def test_exponenciales_con_polinomios(self):
        from modulos.expresiones_seguras import ExpresionSegura
        for texto in ["e^(2x)", "exp(2x)", r"e^{2x}"]:
            f = ExpresionSegura(texto)
            for x in [-2, -1, 0, 1, 2]:
                with self.subTest(texto=texto, x=x):
                    self.assertAlmostEqual(f.evaluar(x), math.exp(2*x))
        f = ExpresionSegura("e^(x^2-3x+2)")
        for x in [-2, -1, 0, 1, 2, 3]:
            self.assertAlmostEqual(f.evaluar(x), math.exp(x*x-3*x+2))

    def test_notacion(self):
        r=notacion_posicional('84506',10)
        self.assertEqual(sum(int(f['aporte']) for f in r['filas']),84506)
        self.assertEqual(int(r['binario'],2),84506)
        self.assertEqual(notacion_posicional('11110011',2)['decimal'],'243')
        self.assertEqual(notacion_posicional('-11110011',2)['decimal'],'-243')
        self.assertEqual(notacion_posicional('0',10)['binario'],'0')
        for x,b in [('102',2),('1.5',10),('--1',10),('',10),('abc',10)]:
            with self.assertRaises(ValueError):notacion_posicional(x,b)

    def test_errores(self):
        r=calcular_errores('2','1.9')
        self.assertAlmostEqual(float(r['absoluto']),.1)
        self.assertAlmostEqual(float(r['relativo']),.05)
        self.assertAlmostEqual(float(r['porcentual']),5)
        r=calcular_errores('0','.1');self.assertIsNone(r['relativo']);self.assertIsNone(r['porcentual'])
        self.assertAlmostEqual(float(calcular_errores('-2','-1.9')['relativo']),.05)
        self.assertEqual(float(calcular_errores('1/3','1/3')['absoluto']),0)

    def test_propagacion(self):
        r=propagacion(1,'.01')
        self.assertAlmostEqual(float(r['aproximado']),(math.cos(1)+2)*.01)
        self.assertAlmostEqual(float(r['real']),math.sin(1.01)+1.01**2-math.sin(1)-1)
        self.assertLess(float(propagacion(1,'.001')['diferencia']),float(r['diferencia']))
        self.assertEqual(float(propagacion(1,'0')['real']),0)
        with self.assertRaisesRegex(ValueError,'derivable'):propagacion(0,'.1','abs(x)')

    def test_punto_flotante(self):
        import numpy as np
        r=punto_flotante()
        self.assertFalse(r['iguales'])
        self.assertEqual(float(r['epsilon']),np.finfo(float).eps)
        self.assertEqual(len(r['tipos']),6)
        self.assertEqual(r['demos'][0]['resultado'],'inf')
        self.assertEqual(r['demos'][1]['resultado'],'0.0')

    def test_lu_pivotes_tardios(self):
        A=[[1,1,0],[1,1,1],[2,3,4]]
        r=ejecutar_lu(A,[2,3,9])
        self.assertTrue(r['usa_permutacion']);self.assertTrue(r['verificada']);self.assertTrue(r['solucion_verificada'])
        self.assertEqual(r['A'],A)
        self.assertEqual(producto(r['P'],A),producto(r['L'],r['U']))

    def test_lu_todos_tamanos(self):
        rng=random.Random(7)
        for m in range(1,6):
            for n in range(1,6):
                for caso in range(8):
                    A=[[rng.randint(-2,2) for _ in range(n)] for _ in range(m)]
                    x=[rng.randint(-2,2) for _ in range(n)]
                    b=[sum(a*v for a,v in zip(f,x)) for f in A]
                    r=ejecutar_lu(A,b)
                    with self.subTest(m=m,n=n,caso=caso):
                        self.assertTrue(r['verificada']);self.assertTrue(r['solucion_verificada'])
                        self.assertTrue(r['L_reducida_a_I'])
                        self.assertEqual(sp.Matrix(r['A']).rank(),len(r['columnas_pivote']))
        self.assertEqual(ejecutar_lu([[0,0],[0,0]],[1,0])['sistema']['tipo'],'incompatible')
        self.assertEqual(ejecutar_lu([[0,0],[0,0]],[0,0])['sistema']['tipo'],'infinitas')


class Paso05(unittest.TestCase):
    def raiz(self, f, a, b, metodo="biseccion", tolerancia=.01, max_iter=100, criterio="porcentual", **opciones):
        return ejecutar_numericos(dict(opcion="biseccion", metodo=metodo, funcion=f, a=a, b=b,
            tolerancia=tolerancia, max_iter=max_iter, criterio=criterio, **opciones))

    def test_criterio_de_la_guia_109_a_125(self):
        casos = [
            ("x^3-2*x-5",2,3,.01,100,13,2.094604),
            ("x^3+x-1",0,1,.01,100,14,.682312),
            ("exp(x)-3*x",0,1,.01,100,14,.619080),
            ("x^4-x-10",1,2,.01,100,13,1.855591),
            ("x^3-4*x-1",2,3,.01,5,5,2.093750),
            ("x^3-x-2",1,2,1.5,6,6,1.515625),
            ("x^4-5*x^2+4",.6,1.2,1.5,6,6,1.003125),
            ("x^3+4*x^2-10",1,2,1.5,6,6,1.359375),
            ("x^3-x-2",1.5,None,.01,100,3,1.521380),
            ("x^3-2*x-5",2,None,.01,100,3,2.094551),
            ("exp(-x)-x",0,None,.01,100,4,.567143),
            ("x^10-1",1.1,None,.01,100,4,1.000000),
            ("x^5-4*x^4+5*x^3-6*x+4",-1.25,None,.01,100,4,-1.000000),
            ("x^3-2*x-5",2,None,.01,3,3,2.094551),
            ("cos(x)-x",.5,None,.001,100,4,.739085),
            ("cos(x)-x",1,None,.0001,100,4,.739085),
            ("x^2-5",2,None,.0001,100,4,2.236068),
        ]
        for numeral,(f,a,b,tol,maximo,filas,aproximado) in enumerate(casos,109):
            with self.subTest(numeral=numeral):
                fijo = numeral in (113,122)
                r = self.raiz(f,a,b,metodo="biseccion" if b is not None else "newton",
                              tolerancia=tol,max_iter=maximo,criterio="fijo" if fijo else "porcentual")
                self.assertEqual((r["iteraciones"], round(r["raiz"],6)),(filas,aproximado))
                self.assertEqual(r["estado"], "fijo" if fijo else "tolerancia")
                self.assertEqual(r["verifica_tolerancia"], numeral != 113)
                if not fijo:
                    self.assertLess(r["porcentaje"],tol)
                    self.assertTrue(all(t["porcentaje"] is None or t["porcentaje"] >= tol for t in r["tabla"][:-1]))

    def test_validacion_parada_y_graficas_de_raices(self):
        r = self.raiz("x-.66",0,2,tolerancia=100)
        self.assertEqual(r["tabla"][1]["porcentaje"],100)
        self.assertEqual(r["iteraciones"],3)
        r = self.raiz("x+.25",-1,3,criterio="fijo",max_iter=2)
        self.assertEqual((r["raiz"],r["tabla"][-1]["er_estado"]),(0,"No definido"))
        r = self.raiz("x^2-2","sqrt(2)",2)
        self.assertEqual((r["estado"],r["tabla"]),("extremo",[]))
        self.assertTrue(r["curva"])
        for metodo in ("biseccion","falsa"):
            with self.assertRaisesRegex(ValueError,"discontinuidad"):
                self.raiz("1/(x-.37)",0,1,metodo=metodo)
        self.assertEqual(self.raiz("x^2+1",0,None,metodo="newton")["estado"],"pendiente")
        self.assertEqual(self.raiz("x^2+1",-1,1,metodo="secante")["estado"],"denominador")
        for metodo in ("falsa","secante"):
            r = self.raiz("x^2-2",1,2,metodo=metodo,tolerancia="1e-6")
            self.assertAlmostEqual(r["raiz"],math.sqrt(2),places=7)
            self.assertTrue(r["curva"])
        for metodo in ("newton","secante"):
            r = self.raiz("1/x+1",-3,1,metodo=metodo,max_iter=2)
            self.assertEqual(len(r["curva"]),2)
            self.assertTrue(all(not (s[0][0] < 0 < s[-1][0]) for s in r["curva"]))
        fila = self.raiz("x^2-2",1,None,metodo="newton",derivacion="numerica",h=".0001")["tabla"][0]
        self.assertAlmostEqual(fila["pendiente"],2.)
        self.assertAlmostEqual(fila["f_menos"], .9999**2-2)
        self.assertAlmostEqual(fila["f_mas"], 1.0001**2-2)

    def test_errores_y_maclaurin_107_108(self):
        r = ejecutar_numericos(dict(opcion="comparacion",verdadero="10000",aproximado="9999",
                                    verdadero2="10",aproximado2="9"))
        self.assertIn("segunda medición",r["mensaje"])
        self.assertEqual([float(f["porcentual"]) for f in r["mediciones"]],[.01,10])
        r = calcular_errores("-1","-1.265",2)
        self.assertEqual((float(r["redondeo"]),float(r["truncamiento"])),(-1.27,-1.26))
        self.assertAlmostEqual(float(r["signo"]),.265)
        r = ejecutar_numericos(dict(opcion="maclaurin"))
        self.assertEqual(r["primera"],5)
        self.assertGreater(float(r["filas"][4]["aproximado"]),.05)
        self.assertLess(float(r["filas"][5]["aproximado"]),.05)
        self.assertAlmostEqual(float(r["filas"][5]["suma"]),1.6486979166667,places=13)

    def test_editor_libre_con_dominios_y_graficas(self):
        def editor(t):
            return ejecutar_editor(dict(expresion=t))

        r = editor(r"\frac{d}{dx}(x^2+1) @ 3")
        self.assertEqual(r["valor"],6)
        self.assertIn([[[3.,10.]]],[s["segmentos"] for s in r["grafica"] if s["tipo"] == "punto"])
        self.assertIsNone(editor("d/dx(abs(x)) @ 0")["valor"])
        self.assertIsNone(editor("d/dx(sqrt(x)) @ 0")["valor"])
        self.assertEqual(editor(r"\int_{0}^{2} 2x\,dx")["valor"],4)
        self.assertEqual(editor(r"\int_{0}^{1}\frac{1}{\sqrt{x}}\,dx")["valor"],2)
        self.assertIn("diverge",editor("integral(1/x,-1,1)")["texto"])
        self.assertIn("Primitiva no elemental",[p["titulo"] for p in editor("integral(exp(-x^2))")["pasos"]])
        self.assertIn(r"=\infty",editor("lim(x->0+,1/x)")["latex"])
        self.assertIn("laterales son distintos",editor("lim(x->0,abs(x)/x)")["texto"])
        self.assertIn("oscilación",editor("lim(x->0,sin(1/x))")["texto"])
        self.assertEqual(len(editor("(x-1)/(x-1)")["grafica"][0]["segmentos"]),2)
        self.assertTrue(editor("ln(x-100)")["grafica"][0]["segmentos"])
        self.assertEqual(editor("sqrt(-(x-10)^2)")["grafica"][0]["segmentos"],[[[10.0,0.0]]])
        self.assertEqual(ExpresionSegura("exp(ln(x))").dominio_real(),sp.Interval.open(0,sp.oo))
        self.assertEqual(editor(r"\log_{2}{8}")["valor"],3)
        with self.assertRaisesRegex(ValueError, "distinta de 1"):
            editor("log(5,1)")
        self.assertEqual(editor("binario(1011)")["texto"],"11 (base 10)")
        self.assertEqual(editor("base(FF,16,2)")["texto"],"11111111 (base 2)")
        r = editor("basevec([2,3],[[1,0],[0,1]],[[1,1],[1,-1]])")
        self.assertIn(r"\frac{5}{2}",r["latex"])
        self.assertIn(r"-\frac{1}{2}",r["latex"])
        with self.assertRaisesRegex(ValueError, "independientes"):
            editor("basevec([2,3],[[1,0],[0,1]],[[1,1],[2,2]])")


if __name__=='__main__':unittest.main(verbosity=2)
