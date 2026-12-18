"""Recorridos para operar, estudiar determinantes y aplicar matrices a vectores."""

from fractions import Fraction
from math import prod

from espacios_lineales import columnas, combinacion_latex, ficha, mat, num, reunir_incisos, resultado, suma_productos
from expresiones_matrices import ejecutar_expresion, forma, leer_matriz, leer_numero, leer_vector_columna, medida
from modulos.modulo_matrices import (
    determinante, elegir_desarrollo, escalar, gauss_jordan_inversa, identidad,
    menor, producto, resta, sarrus, suma, transpuesta,
)
from operaciones_matrices import clasificar_matriz
from taller_matrices import describir_entradas, tipo_matriz


def operandos(datos, exigir_A=True):
    crudas = datos["matrices"]

    def cargar(nombre, obligatorio=False):
        M = crudas.get(nombre)
        if obligatorio or M and any(str(x).strip() for fila in M for x in fila):
            return leer_matriz(M,nombre)
        return None

    return cargar("A",exigir_A), cargar("B")


def _ficha_matriz(nombre, A):
    return ficha("Matriz " + nombre, nombre + "=" + mat(A), nota=medida(A) + ". " + tipo_matriz(A) + ".")


def _operacion(r, titulo, expresion, op, X, Y, R):
    r["solucion"].append(ficha(titulo, expresion + "=" + mat(R), nota="Orden " + medida(R)))
    r["procedimiento"].append(ficha(titulo, expresion + "=" + mat(R)))
    r["procedimiento"].extend(describir_entradas(op, X, Y, R))


def _propiedad_numerica(titulo, izquierda, valor_i, derecha, valor_d):
    render = lambda dato: mat(dato) if isinstance(dato, list) else num(dato)
    return ficha(titulo, izquierda + "=" + render(valor_i), derecha + "=" + render(valor_d),
                 nota="Ambos miembros coinciden con los datos ingresados." if valor_i == valor_d
                 else "Los miembros difieren con los datos ingresados.")


def _prueba_transpuesta_producto():
    return ficha("Transpuesta de un producto · demostración simbólica",
        r"[(AB)^T]_{ij}=(AB)_{ji}=\sum_{k=1}^{n}a_{jk}b_{ki}"
        r"=\sum_{k=1}^{n}(B^T)_{ik}(A^T)_{kj}=(B^TA^T)_{ij}",
        nota="Para A de m × n y B de n × p, se invierte el orden de los factores al transponer el producto.")


def _prueba_det_producto():
    return ficha("Determinante del producto · demostración simbólica",
        r"F(B)=\det(AB),\quad F(I)=\det(A),\quad F(B)=F(I)\det(B)",
        nota="Para A y B cuadradas del mismo orden, F es alternante y multilineal en las columnas de B. "
             "Toda función de ese tipo es un múltiplo del determinante y el valor en I fija el múltiplo.")


def propiedades_operaciones():
    return [
        ficha("Doble transposición · demostración simbólica", r"[(A^T)^T]_{ij}=(A^T)_{ji}=a_{ij}"),
        ficha("Transpuesta de una suma y una diferencia · demostración simbólica",
            r"[(A\pm B)^T]_{ij}=a_{ji}\pm b_{ji}=(A^T\pm B^T)_{ij}",
            nota="A y B deben tener el mismo orden."),
        ficha("Transpuesta de un múltiplo · demostración simbólica",
            r"[(cA)^T]_{ij}=ca_{ji}=(cA^T)_{ij}"),
        _prueba_transpuesta_producto(),
        ficha("Distributividad por la izquierda · demostración simbólica",
            r"[A(B+C)]_{ij}=\sum_k a_{ik}(b_{kj}+c_{kj})=(AB)_{ij}+(AC)_{ij}",
            nota="Si A es de m × n, B y C tienen que compartir el orden n × p."),
        ficha("Distributividad por la derecha · demostración simbólica",
            r"[(B+C)A]_{ij}=\sum_k(b_{ik}+c_{ik})a_{kj}=(BA)_{ij}+(CA)_{ij}",
            nota="Si A es de n × p, B y C tienen que compartir el orden m × n."),
        ficha("Asociatividad del producto · demostración simbólica",
            r"[A(BC)]_{ij}=\sum_k\sum_\ell a_{ik}b_{k\ell}c_{\ell j}"
            r"=\sum_\ell\left(\sum_k a_{ik}b_{k\ell}\right)c_{\ell j}=[(AB)C]_{ij}",
            nota="A, B y C tienen órdenes compatibles m × n, n × p y p × q."),
    ]


def _es_det_producto(arbol):
    if arbol.get("op") != "igualdad":
        return False
    izquierda, derecha = arbol["args"]
    if izquierda.get("op") != "det" or derecha.get("op") != "producto":
        return False
    interior = izquierda["args"][0]
    return (interior.get("op") == "producto" and
            all(det.get("op") == "det" and det["args"] == [factor]
                for det, factor in zip(derecha["args"], interior["args"])))


def operacion_principal(datos):
    if "expresiones" in datos:
        incisos = datos["expresiones"]
        if (not isinstance(incisos, list) or not 1 <= len(incisos) <= 8 or
                any(not isinstance(i, dict) or set(i) != {"expresion", "interpretada", "arbol"} or not i["arbol"]
                    for i in incisos)):
            raise ValueError("Revisa las expresiones de los incisos.")
        comunes = {k: v for k, v in datos.items() if k != "expresiones"}
        return reunir_incisos([_operacion_principal({**comunes, **inciso}) for inciso in incisos])
    return _operacion_principal(datos)


def _operacion_principal(datos):
    if datos.get("familia_matrices") is not True:
        return ejecutar_expresion(datos)
    arbol = datos.get("arbol")
    A, B = operandos(datos, exigir_A=not arbol)
    r = ejecutar_expresion({**datos, "detalle_entradas": True,
                           "informar_incompatibilidad": True}) if arbol else resultado()
    matrices = [(nombre, M) for nombre,M in (("A",A),("B",B)) if M is not None]
    r["resumen"] = [_ficha_matriz(nombre,M) for nombre,M in matrices] + [
        f for f in r["resumen"] if f["titulo"] not in ("Matriz A", "Matriz B")]
    propiedades = propiedades_operaciones()
    verificaciones = []
    if arbol and _es_det_producto(arbol):
        propiedades.append(_prueba_det_producto())

    transpuestas = {nombre: transpuesta(M) for nombre,M in matrices}
    for nombre, M in matrices:
        T = transpuestas[nombre]
        _operacion(r, "Transpuesta de " + nombre, nombre + "^T", "transpuesta", M, None, T)
        verificaciones.append(_propiedad_numerica("Doble transposición de " + nombre,
            rf"({nombre}^T)^T", transpuesta(T), nombre, M))

    if A is not None and B is not None:
        if forma(A) == forma(B):
            for nombre, op, signo, funcion in (("Suma", "suma", "+", suma), ("Diferencia", "resta", "-", resta)):
                R = funcion(A, B)
                _operacion(r, nombre, f"A{signo}B", op, A, B, R)
                verificaciones.append(_propiedad_numerica("Transpuesta de la " + nombre.lower(),
                    f"(A{signo}B)^T", transpuesta(R), f"A^T{signo}B^T",
                    funcion(transpuestas["A"], transpuestas["B"])))
            _operacion(r, "Diferencia B − A", "B-A", "resta", B, A, resta(B,A))
        else:
            r["solucion"].append(ficha("Suma y resta no definidas",
                nota=f"A es de orden {medida(A)} y B de {medida(B)}. La suma y la resta requieren órdenes iguales."))
        for x, y, X, Y in (("A","B",A,B), ("B","A",B,A)):
            if len(X[0]) != len(Y):
                r["solucion"].append(ficha(f"Producto {x}{y} no definido",
                    nota=f"{x} tiene {len(X[0])} columnas y {y} tiene {len(Y)} filas. Esas dimensiones deben coincidir."))
                continue
            R = producto(X, Y)
            _operacion(r, f"Producto {x}{y}", x+y, "producto", X, Y, R)
            verificaciones.append(_propiedad_numerica(f"Transpuesta de {x}{y}",
                f"({x}{y})^T", transpuesta(R), f"{y}^T{x}^T", producto(transpuestas[y], transpuestas[x])))
    factores = r.pop("factores_usados", [])
    for c in map(Fraction, factores):
        p = rf"\left({num(c)}\right)"
        for nombre, M in matrices:
            R = escalar(M,c)
            _operacion(r, "Múltiplo escalar de " + nombre, p + nombre, "producto", c, M, R)
            verificaciones.append(_propiedad_numerica("Transpuesta del múltiplo de " + nombre,
                rf"({p}{nombre})^T", transpuesta(R), p+nombre+"^T", escalar(transpuestas[nombre],c)))
    r["propiedades"] = verificaciones + propiedades
    return r


def _determinante_cofactores(A, nombre):
    n = len(A)
    if n == 1:
        return A[0][0], [ficha("Única entrada", rf"\det({nombre})={num(A[0][0])}")]
    seleccion = elegir_desarrollo(A)
    eje, indice = seleccion["eje"], seleccion["indice"]
    fichas = [ficha(f"Expansión por {eje} {indice}",
        nota=f"Es el eje con más ceros ({seleccion['ceros']}). Los coeficientes cero aportan un término nulo.")]
    valor = Fraction(0)
    elementos, cofactores = [], []
    for posicion in range(1,n+1):
        i,j = (indice,posicion) if eje == "fila" else (posicion,indice)
        M = menor(A,i-1,j-1)
        d = determinante(M)
        signo = (-1)**(i+j)
        cofactor = signo*d
        elemento = A[i-1][j-1]
        aporte = elemento*cofactor
        valor += aporte
        elementos.append(elemento)
        cofactores.append(cofactor)
        explicacion = _valor_menor(M,d)
        fichas.append(ficha(f"Menor y cofactor ({i}, {j})", rf"M_{{{i},{j}}}={mat(M)}",
            explicacion,
            rf"C_{{{i},{j}}}=(-1)^{{{i}+{j}}}\left({num(d)}\right)={num(cofactor)}",
            rf"a_{{{i},{j}}}C_{{{i},{j}}}=\left({num(elemento)}\right)\left({num(cofactor)}\right)={num(aporte)}"))
    fichas.append(ficha("Suma de contribuciones", rf"\det({nombre})={suma_productos(elementos,cofactores)}={num(valor)}",
        nota="Los determinantes de los menores de orden mayor que dos se calculan por reducción exacta." if n > 3 else ""))
    return valor, fichas


def _valor_menor(M,d):
    if len(M) == 2:
        a,b = M[0]
        c,e = M[1]
        return rf"\det M=ad-bc=\left({num(a)}\right)\left({num(e)}\right)-\left({num(b)}\right)\left({num(c)}\right)={num(d)}"
    return r"\det M=" + num(d)


def _por_sarrus(A, nombre):
    s = sarrus(A)
    fichas = [ficha("Regla de Sarrus", mat(s["arreglo"]),
        nota="En este arreglo se repiten las dos primeras filas abajo.")]
    for i, diagonal in enumerate(s["diagonales"],1):
        titulo = "descendente" if diagonal["sentido"] == "positiva" else "ascendente"
        coordenadas = diagonal["coordenadas"]
        # El registro compartido enumera cada diagonal en el arreglo transcurrido por columnas.
        factores = diagonal["factores"]
        fichas.append(ficha(f"Producto {titulo} {1 + (i-1)%3}",
            r"\cdot ".join(rf"\left({num(x)}\right)" for x in factores) + "=" + num(diagonal["producto"]),
            nota="Posiciones del arreglo " + ", ".join(f"({i}, {j})" for i,j in coordenadas) + "."))
    valor = s["determinante"]
    fichas.append(ficha("Suma de diagonales", rf"\det({nombre})=\left({num(s['suma_positivas'])}\right)"
                         rf"-\left({num(s['suma_negativas'])}\right)={num(valor)}"))
    return valor, fichas


def _estudiar_determinante(A, nombre, metodo):
    inicial = [_ficha_matriz(nombre,A)]
    if len(A) != len(A[0]):
        return None, inicial + [ficha("Determinante no definido",
            nota=f"{nombre} es de orden {medida(A)}. El determinante requiere una matriz cuadrada.")]
    if metodo == "sarrus" and len(A) == 3:
        valor, detalle = _por_sarrus(A,nombre)
    else:
        if metodo == "sarrus":
            inicial.append(ficha("Sarrus solo se aplica a matrices 3 × 3",
                nota=f"Para {nombre}, de orden {medida(A)}, se muestra el desarrollo por cofactores."))
        valor, detalle = _determinante_cofactores(A,nombre)
    diagnostico = (rf"\det({nombre})\ne0\ \Longrightarrow\ \operatorname{{rg}}({nombre})={len(A)}"
                   if valor else rf"\det({nombre})=0\ \Longrightarrow\ \operatorname{{rg}}({nombre})<{len(A)}")
    inicial.append(ficha("Determinante de " + nombre, rf"\det({nombre})={num(valor)}", diagnostico,
        nota="Las columnas son linealmente independientes y la matriz es invertible." if valor else
             "La matriz es singular. Sus columnas son linealmente dependientes."))
    return valor, inicial + detalle


def _verificar_inversa(A, I, nombre):
    derecho = producto(A,I)
    unidad = identidad(len(A))
    visual = nombre + nombre + "^{-1}=" + mat(derecho) + ("=I" if derecho == unidad else r"\ne I")
    return {**ficha("Verificación de la inversa", visual),
            "desarrollo": describir_entradas("producto",A,I,derecho)}


def _presentar_cofactores_inversa(A, d, nombre):
    n = len(A)
    cofactores = []
    detalle = []
    for i in range(n):
        fila_actual = []
        for j in range(n):
            M = menor(A,i,j)
            valor = determinante(M) if M else Fraction(1)
            c = (-1)**(i+j) * valor
            fila_actual.append(c)
            detalle.append(ficha(f"Cofactor ({i+1}, {j+1})", rf"M_{{{i+1},{j+1}}}={mat(M)}",
                _valor_menor(M,valor),
                rf"C_{{{i+1},{j+1}}}=(-1)^{{{i+1}+{j+1}}}\left({num(valor)}\right)={num(c)}"))
        cofactores.append(fila_actual)
    adjunta = transpuesta(cofactores)
    I = escalar(adjunta,1/d)
    inversa = nombre + "^{-1}"
    tarjetas = [
        {**ficha("Matriz de cofactores", "C=" + mat(cofactores)), "desarrollo": detalle},
        ficha("Adjunta por transposición", rf"\operatorname{{adj}}({nombre})=C^T=" + mat(adjunta)),
        ficha("División por el determinante", inversa + rf"=\frac{{1}}{{{num(d)}}}\operatorname{{adj}}({nombre})=" + mat(I)),
    ]
    return I, tarjetas


def _presentar_gauss_jordan(A, nombre):
    n = len(A)
    g = gauss_jordan_inversa(A, con_matrices=n <= 8)
    tarjetas = [ficha("Matriz aumentada", rf"[{nombre}\mid I]=" + mat(g["inicial"],n))]
    for paso in g["pasos"]:
        tarjetas.append(ficha(paso["descripcion"], *([mat(paso["matriz"],n)] if "matriz" in paso else [])))
    tarjetas.append(ficha("Reducción final", mat(g["reducida"],n),
        nota=("La parte izquierda llegó a la identidad. La derecha es la inversa." if g["inversa"] else
              f"La parte izquierda quedó con {g['pivotes']} pivotes de {n}. No puede llegar a la identidad.")))
    return g["inversa"], tarjetas


def _estudiar_inversa(A, d, nombre, metodo):
    if d is None:
        return None, [ficha("Inversa no definida", nota="Se requiere una matriz cuadrada.")]
    if not d:
        tarjetas = [ficha("Matriz singular", rf"\det({nombre})=0",
                          nota="La matriz carece de inversa. Por adjunta, el denominador sería cero.")]
        if metodo == "gauss":
            _, pasos = _presentar_gauss_jordan(A,nombre)
            tarjetas.extend(pasos)
        return None, tarjetas
    I, pasos = (_presentar_cofactores_inversa(A,d,nombre) if metodo == "adjunta"
                else _presentar_gauss_jordan(A,nombre))
    return I, [ficha("Inversa de " + nombre, nombre + "^{-1}=" + mat(I)), *pasos, _verificar_inversa(A,I,nombre)]


def _propiedades_determinante(A, d, I, nombre, c):
    if d is None:
        return []
    n = len(A)
    fichas = [_propiedad_numerica(f"Transposición de {nombre}", rf"\det({nombre}^T)", determinante(transpuesta(A)),
                                 rf"\det({nombre})",d)]
    if n > 1:
        intercambiada = [A[1],A[0],*A[2:]]
        fichas.append(ficha(f"Intercambio de filas de {nombre}", r"F_1\leftrightarrow F_2",
            mat(intercambiada), rf"\det({nombre}_{{\mathrm{{int}}}})={num(determinante(intercambiada))}=-\det({nombre})",
            nota="El determinante es alternante en las filas."))
        if c is None:
            fichas.append(ficha(f"Reemplazo de una fila de {nombre}",
                r"\det(F_1+kF_2,F_2,\ldots)=\det(F_1,F_2,\ldots)+k\det(F_2,F_2,\ldots)=\det(F_1,F_2,\ldots)",
                rf"\det({nombre})={num(d)}",
                nota="El segundo determinante vale cero por repetir una fila. La igualdad vale para cualquier k real."))
        else:
            filas = [[x+c*y for x,y in zip(A[0],A[1])],*A[1:]]
            fichas.append(ficha(f"Reemplazo de una fila de {nombre}", rf"F_1\leftarrow F_1+\left({num(c)}\right)F_2",
                mat(filas), rf"\det({nombre}_{{\mathrm{{reemp}}}})={num(determinante(filas))}=\det({nombre})",
                nota="Por multilinealidad, el término añadido tiene dos filas iguales y su determinante es cero."))
    else:
        fichas.append(ficha(f"Intercambio y reemplazo de filas de {nombre}",
            nota="Se necesitan dos filas distintas. La matriz tiene una sola fila."))
    if c is None:
        fichas.append(ficha(f"Escalamiento de {nombre}", r"\det(kF_1,F_2,\ldots)=k\det(F_1,F_2,\ldots)",
            rf"\det(k{nombre})=k^{{{n}}}\det({nombre})=k^{{{n}}}\left({num(d)}\right)",
            nota="La multilinealidad aporta un factor k por cada fila multiplicada."))
    else:
        M = escalar(A,c)
        fila_escalada = [M[0],*A[1:]]
        fichas += [
            _propiedad_numerica(f"Escalamiento de la primera fila de {nombre}",
                rf"\det\left({mat(fila_escalada)}\right)", determinante(fila_escalada),
                rf"\left({num(c)}\right)\det({nombre})", c*d),
            _propiedad_numerica(f"Escalamiento global de {nombre}", rf"\det\left({mat(M)}\right)", determinante(M),
                rf"\left({num(c)}\right)^{{{n}}}\det({nombre})", c**n*d),
        ]
    tipo = clasificar_matriz(A)
    triangular = tipo["triangular_superior"] or tipo["triangular_inferior"]
    if triangular:
        diagonal = [A[i][i] for i in range(n)]
        fichas.append(ficha(f"Triangularidad de {nombre}", rf"\det({nombre})=\prod_i a_{{ii}}="
            + r"\cdot ".join(rf"\left({num(x)}\right)" for x in diagonal) + "=" + num(prod(diagonal))))
    else:
        fichas.append(ficha(f"Propiedad de una matriz triangular para {nombre}",
            r"\det(U)=\prod_i u_{ii}", nota=f"{nombre} no es triangular. El producto diagonal se aplica a una matriz triangular."))
    if I is not None:
        fichas.append(_propiedad_numerica(f"Determinante de la inversa de {nombre}",
            rf"\det({nombre}^{{-1}})", determinante(I), rf"\frac{{1}}{{\det({nombre})}}", 1/d))
    else:
        fichas.append(ficha(f"Determinante de la inversa de {nombre}", nota="Se requiere una matriz invertible."))
    return fichas


def determinante_e_inversa(datos):
    A, B = operandos(datos)
    metodo, metodo_inv = datos.get("metodo_determinante"), datos.get("metodo_inversa")
    if metodo not in ("cofactores","sarrus") or metodo_inv not in ("adjunta","gauss"):
        raise ValueError("Selecciona un método de determinante y otro de inversa.")
    factor = str(datos.get("factor","")).strip()
    c = leer_numero(factor) if factor else None
    det_a, fichas_a = _estudiar_determinante(A,"A",metodo)
    inv_a, inv_fichas_a = _estudiar_inversa(A,det_a,"A",metodo_inv)
    propiedades = _propiedades_determinante(A,det_a,inv_a,"A",c)
    tabs = [["determinante-a","Determinante A",fichas_a]]
    if B is not None:
        det_b, fichas_b = _estudiar_determinante(B,"B",metodo)
        inv_b, inv_fichas_b = _estudiar_inversa(B,det_b,"B",metodo_inv)
        propiedades.extend(_propiedades_determinante(B,det_b,inv_b,"B",c))
        if det_a is not None and det_b is not None and forma(A) == forma(B):
            M = producto(A,B)
            propiedades.append(_propiedad_numerica("Determinante del producto", r"\det(AB)", determinante(M),
                                                    r"\det(A)\det(B)",det_a*det_b))
            propiedades.append(ficha("Producto AB", "AB=" + mat(M)))
        else:
            propiedades.append(ficha("Determinante del producto bajo sus hipótesis",
                nota=f"A es de {medida(A)} y B es de {medida(B)}. La identidad requiere matrices cuadradas del mismo orden."))
        propiedades.append(_prueba_det_producto())
        tabs.extend([["determinante-b","Determinante B",fichas_b],
                     ["propiedades-det","Propiedades de determinantes",propiedades],
                     ["inversa-a","Inversa de A",inv_fichas_a],
                     ["inversa-b","Inversa de B",inv_fichas_b]])
    else:
        fichas_a.extend(propiedades)
        tabs.append(["inversa-a","Inversa de A",inv_fichas_a])
    r = resultado()
    r["pestanas_matrices"] = tabs
    return r


def producto_matriz_vector(datos):
    A = leer_matriz(datos["matrices"].get("A"),"A")
    texto = datos.get("vectores",{}).get("v")
    v = leer_vector_columna(texto,"v",len(A[0]))
    c = leer_numero(datos["escalares"].get("c1",""))
    r = resultado(_ficha_matriz("A",A),ficha("Vector v y escalar", "v=" + mat(v), "c=" + num(c)))
    Av = producto(A,v)
    _operacion(r,"Producto matriz-vector","Av","producto",A,v,Av)
    r["procedimiento"].append(ficha("Combinación de columnas",
        r"Av=\sum_{j=1}^{n}v_j\,\mathbf a_j,\qquad (v_1,\ldots,v_n)=\left(" +
        ",".join(num(f[0]) for f in v) + r"\right)",
        "Av=" + combinacion_latex([f[0] for f in v], [mat([[x] for x in col]) for col in columnas(A)]) + "=" + mat(Av)))
    cv = escalar(v,c)
    izq, der = producto(A,cv), escalar(Av,c)
    r["comprobacion"].append(_propiedad_numerica("Homogeneidad con los datos", "A(cv)",izq,"c(Av)",der))
    r["procedimiento"].append(ficha("Sustitución del escalar", "cv=" + num(c) + mat(v) + "=" + mat(cv)))
    r["procedimiento"].extend(describir_entradas("producto",A,cv,izq))
    r["procedimiento"].extend(describir_entradas("producto",c,Av,der))
    simbolos = [rf"u_{{{j+1}}}" for j in range(len(v))]
    r["comprobacion"].append(ficha("Aditividad con u simbólica",
        rf"u\in\mathbb R^{{{len(v)}}},\quad A(u+v)=Au+Av",
        nota="u es cualquier vector de igual dimensión que v. Cada término se distribuye en la suma de la fila."))
    for i, (fila,q) in enumerate(zip(A,Av),1):
        suma_uv = [rf"\left({u}+\left({num(x[0])}\right)\right)" for u,x in zip(simbolos,v)]
        part = combinacion_latex(fila,simbolos)
        r["comprobacion"].append(ficha(f"Aditividad · componente {i}",
            rf"[A(u+v)]_{{{i}}}=" + combinacion_latex(fila,suma_uv),
            rf"[Au+Av]_{{{i}}}=\left({part}\right)+\left({num(q[0])}\right)",
            r"\text{Al distribuir, ambos miembros son }\ " + rf"\left({part}\right)+\left({num(q[0])}\right)"))
    if datos.get("arbol"):
        expresion = ejecutar_expresion({**datos,"detalle_entradas":True,"mostrar_analisis":False,
                                      "informar_incompatibilidad":True})
        if any(f["titulo"] == "Vector u" for f in expresion["resumen"]):
            u = leer_vector_columna(datos["vectores"]["u"], "u")
            if len(u) == len(v):
                _operacion(r, "Suma de los vectores", "u+v", "suma", u, v, suma(u, v))
                _operacion(r, "Producto matriz-vector con u", "Au", "producto", A, u, producto(A, u))
        r["resumen"].extend(f for f in expresion["resumen"] if f["titulo"] in ("Expresión interpretada","Vector u"))
        r["solucion"].extend(expresion["solucion"])
        r["procedimiento"].extend(expresion["procedimiento"])
        r["comprobacion"].extend(expresion["comprobacion"])
    return r
