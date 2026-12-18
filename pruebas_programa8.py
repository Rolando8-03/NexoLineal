"""Pruebas de los métodos iterativos y de los casos del Programa 8."""
import unittest

from modulos.metodos_iterativos import (
    EJEMPLOS, paso_gauss_seidel, paso_jacobi, resolver_iterativos,
)


class PruebasPrograma8(unittest.TestCase):
    def test_primera_iteracion_usa_el_vector_correcto(self):
        caso = EJEMPLOS["clase"]
        A, b, inicial = caso["A"], caso["b"], list(caso["x0"])
        for resultado, esperado in [
            (paso_jacobi(A, b, inicial), [1.4, 0.5, 1.4]),
            (paso_gauss_seidel(A, b, inicial), [1.4, 1.2, 0.9]),
        ]:
            for valor, referencia in zip(resultado, esperado):
                self.assertAlmostEqual(valor, referencia)
        self.assertEqual(inicial, [0, 0, 0])

    def test_convergencia_de_clase_y_referencia_exacta(self):
        r = resolver_iterativos(EJEMPLOS["clase"])
        self.assertTrue(r["diagonal"]["dominante"])
        self.assertEqual(r["referencia"], ["125/134", "167/134", "125/134"])
        self.assertEqual(r["menor"], "Gauss-Seidel")
        for metodo, cantidad in [("Jacobi", 16), ("Gauss-Seidel", 5)]:
            datos = r["resultados"][metodo]
            self.assertEqual(datos["estado"], "convergencia")
            self.assertEqual(datos["iteraciones"], cantidad)
            self.assertIsNone(datos["tabla"][0]["error"])
            self.assertLessEqual(datos["error"], r["tolerancia"])
            self.assertLess(datos["diferencia_referencia"], 0.0001)
        self.assertGreater(r["resultados"]["Jacobi"]["residuo"], r["tolerancia"])

    def test_diagonal_cero_y_reordenamiento(self):
        caso = EJEMPLOS["reordenar"]
        with self.assertRaisesRegex(ValueError, "ceros en la diagonal"):
            resolver_iterativos(dict(caso, reordenar=False))
        r = resolver_iterativos(caso)
        self.assertEqual(r["original"]["ceros"], [1])
        self.assertEqual(r["orden"], [2, 1, 3])
        self.assertTrue(r["diagonal"]["dominante"])
        self.assertEqual(r["referencia"], ["1", "2", "3"])

    def test_reordenar_sin_dominancia_y_detectar_imposibilidad(self):
        caso = dict(EJEMPLOS["reordenar"], A=[[1, 1], [2, 0]], b=[2, 2], x0=[0, 0])
        r = resolver_iterativos(caso)
        self.assertEqual(r["orden"], [2, 1])
        self.assertFalse(r["diagonal"]["dominante"])
        self.assertEqual(r["referencia"], ["1", "1"])
        with self.assertRaisesRegex(ValueError, "Ningún reordenamiento"):
            resolver_iterativos(dict(caso, A=[[0, 1], [0, 2]]))

    def test_ausencia_de_dominancia_no_predice_convergencia(self):
        r = resolver_iterativos(EJEMPLOS["sin_dominancia"])
        self.assertFalse(r["diagonal"]["dominante"])
        self.assertTrue(all(m["estado"] == "convergencia" for m in r["resultados"].values()))
        r = resolver_iterativos(EJEMPLOS["divergencia"])
        self.assertIsNone(r["menor"])
        self.assertTrue(all(m["estado"] == "maximo" for m in r["resultados"].values()))
        for metodo in r["resultados"].values():
            self.assertEqual(metodo["iteraciones"], 12)
            self.assertTrue(any("creció" in aviso for aviso in metodo["avisos"]))
            self.assertIsNone(metodo["diferencia_referencia"])

    def test_entrada_invalida(self):
        caso = EJEMPLOS["clase"]
        for campo, valor in [
            ("A", [[1, 0, 2], [0, 1, 3]]), ("b", [1]), ("x0", [0]),
            ("tolerancia", "0"), ("tolerancia", "NaN"), ("maximo", "2.5"), ("maximo", 0),
        ]:
            with self.subTest(campo=campo, valor=valor), self.assertRaises(ValueError):
                resolver_iterativos(dict(caso, **{campo: valor}))

    def test_estado_inicial_exacto_y_desbordamiento(self):
        caso = dict(EJEMPLOS["clase"], A=[[2]], b=[8], x0=[4])
        for metodo in resolver_iterativos(caso)["resultados"].values():
            self.assertEqual(metodo["estado"], "convergencia")
            self.assertEqual(metodo["iteraciones"], 0)
            self.assertEqual(metodo["residuo"], 0)
        caso.update(A=[["1e-308"]], b=["1e308"], x0=[0])
        for metodo in resolver_iterativos(caso)["resultados"].values():
            self.assertEqual(metodo["estado"], "no_finito")
            self.assertEqual(metodo["iteraciones"], 0)
            self.assertEqual(metodo["tabla"][0]["x"], [0])


class PruebasPresentacionIterativa(unittest.TestCase):
    """Evita diferencias entre el método ejecutado y las fórmulas mostradas."""

    def test_norma_euclidiana_y_porcentaje(self):
        import math
        r = resolver_iterativos(EJEMPLOS["clase"])
        for metodo in r["resultados"].values():
            for antes, actual in zip(metodo["tabla"], metodo["tabla"][1:]):
                esperado = math.sqrt(sum((a-b)**2 for a,b in zip(actual["x"], antes["x"])))
                self.assertAlmostEqual(actual["error2"], esperado)
            ref = [125/134, 167/134, 125/134]
            resta = [a-b for a,b in zip(metodo["x"], ref)]
            self.assertEqual(metodo["resta_referencia"], resta)
            esperado = max(abs(v) for v in resta) / max(abs(v) for v in ref) * 100
            self.assertAlmostEqual(metodo["porcentaje_referencia"], esperado)

    def test_porcentaje_con_solucion_cero(self):
        r = resolver_iterativos(dict(EJEMPLOS["clase"], A=[[2]], b=[0], x0=[0]))
        for datos in r["resultados"].values():
            self.assertEqual(datos["resta_referencia"], [0])
            self.assertIsNone(datos["porcentaje_referencia"])

    def test_formas_matriciales_corresponden_a_cada_paso(self):
        from fractions import Fraction
        r = resolver_iterativos(EJEMPLOS["clase"])
        for forma in r["presentacion"]["formas"]:
            m = r["resultados"][forma["metodo"]]
            T = [[Fraction(v) for v in fila] for fila in forma["T"]]
            c = [Fraction(v) for v in forma["c"]]
            for anterior, actual in zip(m["tabla"], m["tabla"][1:]):
                for i in range(3):
                    calculado = sum(float(a)*v for a,v in zip(T[i],anterior["x"])) + float(c[i])
                    self.assertAlmostEqual(calculado, actual["x"][i])

    def test_intercambios_de_filas_y_sustituciones(self):
        from modulos.presentacion_iterativos import procedimiento_iteracion
        r = resolver_iterativos(EJEMPLOS["reordenar"])
        self.assertEqual(r["presentacion"]["pasos_orden"][0]["operacion"],
                         r"F_{1}\leftrightarrow F_{2}")
        r = resolver_iterativos(EJEMPLOS["clase"])
        for nombre, valor in [("Jacobi", "1.11"), ("Gauss-Seidel", "0.95")]:
            paso = procedimiento_iteracion(r, nombre, 2)
            self.assertIn(valor, paso["variables"][0])
            self.assertEqual(len(paso["normas"]), 5)
            self.assertEqual(len(paso["residuos"]), 4)


if __name__ == "__main__":
    unittest.main()
