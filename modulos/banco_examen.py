"""Catálogo y contrato compartido por el servidor local y el worker de Pyodide."""
from functools import lru_cache
import json
from pathlib import Path

import banco_lineal as algebra
from banco_lineal import tabla
from espacios_lineales import ficha, resultado


@lru_cache(maxsize=1)
def catalogo():
    ruta = Path(__file__).resolve().parents[1] / "assets" / "banco" / "ejercicios.json"
    return {e["numero"]:e for e in json.loads(ruta.read_text(encoding="utf-8"))}


def seis(x):
    if x is None:
        return "—"
    return f"{float(x):.6f}"


def _rel(x):
    return "No definido" if x is None else seis(x)


def posicional(e,d):
    from modulos.metodos_numericos import notacion_posicional

    r = resultado()
    valores = []
    for campo,base in zip(e["campos"],e["bases"]):
        k = campo["id"]
        z = notacion_posicional(d[k],base)
        terminos = "+".join(rf"{f['digito']}\cdot {base}^{{{f['potencia']}}}" for f in z["filas"])
        suma = r"\left("+terminos+r"\right)"
        if z["negativo"]:
            suma = "-"+suma
        r["solucion"].append(ficha(k+") Descomposición en potencias",
            rf"\left({z['origen']}\right)_{{{base}}}={suma}=\left({z['decimal']}\right)_{{10}}"))
        r["procedimiento"].append(tabla(k+") Aportes por posición",["Dígito","Exponente","Aporte decimal"],
            ((f["digito"],f["potencia"],f["aporte"]) for f in z["filas"])))
        valores.append(z["decimal"])
    r["verificacion"] = valores
    return r


def errores(e,d):
    from modulos.metodos_numericos import ejecutar_numericos

    z = ejecutar_numericos({"opcion":e["operacion"],**d})
    r = resultado()
    if e["operacion"]=="maclaurin":
        r["procedimiento"].append(ficha("Desarrollo término por término",
            r"t_k=x^k/k!,\qquad S_k=S_{k-1}+t_k",
            r"\varepsilon_t=100\left|\frac{v-S_k}{v}\right|,\quad\varepsilon_a=100\left|\frac{S_k-S_{k-1}}{S_k}\right|"))
        r["procedimiento"].append(tabla("Serie de Maclaurin",["k","Término","Suma","εₜ (%)","εₐ (%)"],[
            (f["k"],seis(f["termino"]),seis(f["suma"]),_rel(f["verdadero"]),_rel(f["aproximado"]) if f["k"] else "—")
            for f in z["filas"]]))
        f = z["filas"][-1]
        nota = ("Se alcanzó el máximo de términos." if z["primera"] is None else
                f"Primera fila que cumple el umbral: k = {z['primera']} ({z['primera']+1} términos).")
        r["solucion"].append(ficha("Aproximación obtenida",r"S_k\simeq "+seis(f["suma"]),
                                  r"\varepsilon_a\simeq "+_rel(f["aproximado"])+r"\%" if f["aproximado"] is not None else "",nota=nota))
        r["verificacion"] = {"k":z["primera"],"suma":float(f["suma"]),"error":float(f["aproximado"]) if f["aproximado"] is not None else None}
    elif e["operacion"]=="comparacion":
        r["procedimiento"].append(ficha("Error verdadero y relativo",
             r"E_t=v_{\rm verdadero}-v_{\rm medido}",
             r"\varepsilon_t=100\left|\frac{E_t}{v_{\rm verdadero}}\right|"))
        r["solucion"].append(tabla("Comparación de las mediciones",["Objeto","Verdadero (cm)","Medido (cm)","Error (cm)","εₜ (%)"],
            ((k,seis(m["verdadero"]),seis(m["aproximado"]),seis(m["signo"]),_rel(m["porcentual"]))
             for k,m in zip(("Puente","Remache"),z["mediciones"])),nota=z["mensaje"]))
        r["verificacion"] = [[float(m["signo"]),float(m["porcentual"]) if m["porcentual"] is not None else None] for m in z["mediciones"]]
    else:
        r["resumen"].append(ficha("Función y derivada", "f(x)="+z["latex"],"f'(x)="+z["derivada"]))
        r["procedimiento"].extend([
            ficha("a) Diferencial",rf"df=f'({z['x']})\,({z['dx']})=({seis(z['pendiente'])})({z['dx']})={seis(z['aproximado'])}"),
            ficha("b) Cambio exacto",rf"\Delta f=f({z['x']}+{z['dx']})-f({z['x']})={seis(z['real'])}"),
        ])
        r["solucion"].append(ficha("c) Comparar los dos cambios",r"|\Delta f-df|="+seis(z["diferencia"]),
                                  nota="El valor es la diferencia absoluta entre el cambio exacto y la aproximación diferencial."))
        r["verificacion"] = [float(z[k]) for k in ("aproximado","real","diferencia")]
    return r


def raices(e,d):
    from modulos.metodos_numericos import ejecutar_numericos

    z = ejecutar_numericos({**d,"opcion":"biseccion","metodo":e["seleccion"],"criterio":e["criterio"]})
    cerrado = e["seleccion"]=="biseccion"
    r = resultado(ficha("Función", "f(x)="+z["latex"]))
    r["solucion"].append(ficha("Aproximación", "x\\simeq "+seis(z["raiz"]),
        r"|f(x)|\simeq "+seis(abs(z["residuo"])),nota=f"{z['iteraciones']} iteraciones. "+z["mensaje"]))
    criterio = ("Cantidad fija de iteraciones y contraste final con el umbral."
                if e["criterio"]=="fijo" else "Parada cuando εₐ es estrictamente menor que la tolerancia.")
    r["procedimiento"].append(ficha("Criterio y error con unidad",
        r"\varepsilon_a=100\left|\frac{x_{\rm nuevo}-x_{\rm anterior}}{x_{\rm nuevo}}\right|",
        r"\varepsilon_s="+str(z["tolerancia"])+r"\%",nota=criterio+" El residuo se informa por separado."))
    if cerrado:
        encabezado = ["k","a","b","xᵣ","f(a)","f(b)","f(xᵣ)","Signo f(a)f(xᵣ)","Intervalo conservado","Cota","Cambio","εₐ (%)"]
        filas = [[f["k"],*[seis(f[k]) for k in ("a","b","xr","fa","fb","fr")],
                  {-1:"−",0:"0",1:"+"}[f["signo"]],"["+ ", ".join(seis(v) for v in f["siguiente"])+"]",
                  seis(f["cota"]),seis(f["ea"]),_rel(f["porcentaje"]) if f["ea"] is not None else "—"] for f in z["tabla"]]
        r["procedimiento"].append(ficha("Punto medio y cota", r"x_r=(a+b)/2", r"E_b=(b-a)/2",
            nota="Se verifica continuidad y cambio de signo antes del primer paso. Una raíz en un extremo se reconoce por separado."))
    else:
        encabezado = ["k","xₖ","f(xₖ)","f′(xₖ)","xₖ₊₁","Cambio","εₐ (%)","Residuo absoluto"]
        filas = [[f["k"],*[seis(f[k]) for k in ("b","fb","pendiente","xr","ea")],
                  _rel(f["porcentaje"]),seis(abs(f["fr"]))] for f in z["tabla"]]
        r["procedimiento"].append(ficha("Tangente y derivada analítica",
            "f'(x)="+z["derivada"], r"x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)}"))
    if z["tabla"]:
        primera,ultima = z["tabla"][0],z["tabla"][-1]
        for f in ([primera,ultima] if primera is not ultima else [primera]):
            formula = (rf"x_r=({seis(f['a'])}+({seis(f['b'])}))/2" if cerrado else
                       rf"x_{{k+1}}={seis(f['b'])}-\frac{{{seis(f['fb'])}}}{{{seis(f['pendiente'])}}}")
            r["procedimiento"].append(ficha(f"Sustitución de la fila {f['k']}",formula+r"\simeq "+seis(f["xr"])))
        r["procedimiento"].append(tabla("Registro completo",encabezado,filas))
    porcent = z["porcentaje"]
    r["comprobacion"].append(ficha("Verificar la parada",
        r"\varepsilon_a\simeq "+seis(porcent)+r"\%" if porcent is not None else "",
        r"|f(x_r)|\simeq "+seis(abs(z["residuo"])),nota=z["mensaje"]))
    r["grafica"] = {"raiz":z}
    r["verificacion"] = {"x":z["raiz"],"k":z["iteraciones"],"estado":z["estado"],"porcentaje":porcent,"residuo":z["residuo"]}
    return r


def iterativos(e,d):
    from modulos.metodos_iterativos import resolver_iterativos
    from modulos.presentacion_iterativos import procedimiento_iteracion

    A,b = algebra.dados(d["M"])
    z = resolver_iterativos({"A":algebra._cadenas(A),"b":list(map(str,b)),"x0":d["x0"].split(),
                             "tolerancia":d["tolerancia"],"maximo":d["maximo"],"criterio":"porcentual"})
    p = z["presentacion"]
    r = resultado(ficha("Sistema original",p["ecuaciones"],p["matriz_original"]))
    if e.get("contexto")=="reactores":
        r["resumen"].append(ficha("Interpretación de las incógnitas", nota="x₁, x₂ y x₃ representan las concentraciones c₁, c₂ y c₃ de los tres reactores."))
    r["procedimiento"].append(ficha("Dominancia diagonal y despejes",*(p["pruebas"]+p["despejes"])))
    r["procedimiento"].append(ficha("Parada por componente",
        r"\varepsilon_{a,j}=100\left|\frac{x_j^{(k)}-x_j^{(k-1)}}{x_j^{(k)}}\right|,\quad"
        r"\varepsilon_{a,j}<"+str(z["tolerancia"])+r"\%\quad\text{para todo }j",
        nota="Una componente nueva de cero deja su porcentaje sin definir. El residuo se registra aparte."))
    r["metodos"] = {}
    r["seleccion"] = e["seleccion"]
    r["verificacion"] = {}
    for metodo,valor in z["resultados"].items():
        f = next(f["latex"] for f in p["formulas"] if f["titulo"]==metodo)
        ultimo = valor["tabla"][-1]
        resumen = ficha("Aproximación de "+metodo,
                         r"x\simeq("+", ".join(map(seis,valor["x"]))+")",
                         r"\|Ax-b\|_\infty\simeq "+seis(valor["residuo"]),
                         nota=f"Última iteración: {valor['iteraciones']}. "+("Todos los porcentajes cumplen el umbral." if ultimo["cumple_porcentaje"] else "El criterio porcentual no se alcanzó."))
        n = len(ultimo["x"])
        encabezado = ["k",*[f"x{j}" for j in range(1,n+1)],*[f"εₐ,{j} (%)" for j in range(1,n+1)],"Residuo"]
        filas = [[q["k"],*map(seis,q["x"]),*(_rel(v) if q["k"] else "—" for v in q["porcentajes"]),seis(q["residuo"])]
                 for q in valor["tabla"]]
        detalles = []
        for k in sorted({0,min(1,valor["iteraciones"]),valor["iteraciones"]}):
            it = procedimiento_iteracion(z,metodo,k)
            detalles.append(ficha(f"Sustituciones de la iteración {k}",*(it["variables"]+it["normas"]+it["residuos"])))
        r["metodos"][metodo] = [resumen,ficha("Fórmula de "+metodo,f),tabla("Tabla de iteraciones",encabezado,filas),*detalles]
        r["verificacion"][metodo] = {"k":ultimo["k"],"x":ultimo["x"],"porcentajes":ultimo["porcentajes"],
                                      "residuo":ultimo["residuo"],"cumple":ultimo["cumple_porcentaje"],
                                      "primera":valor["tabla"][1]["x"] if len(valor["tabla"])>1 else None}
    if z["referencia"]:
        r["comprobacion"].append(ficha("Solución exacta de referencia", "x="+algebra.vec(z["referencia"]),nota="Por Gauss-Jordan."))
    return r


_OPERACIONES = {
    "sistema":algebra.sistema,"formas":algebra.formas,"pivotes":algebra.pivotes,
    "producto_vector":algebra.producto_vector,"distributiva":algebra.distributiva,"sumas":algebra.sumas,
    "parametro":algebra.parametro,"independencia":algebra.independencia,"polinomios":algebra.polinomios,
    "balance":algebra.balance,"flujos":algebra.flujos,"economia":algebra.economia,"expresiones":algebra.expresiones,
    "determinante":algebra.det_guia,"det_producto":algebra.det_producto,"lu":algebra.lu,
    "posicional":posicional,"propagacion":errores,"comparacion":errores,"maclaurin":errores,
    "raices":raices,"iterativos":iterativos,
}


def formar_sistema(datos):
    """Recupera los datos editados de un modelo en historiales anteriores."""
    modelos = {"balance": algebra.modelo_balance, "flujos": algebra.modelo_flujos,
               "economia": algebra.modelo_economia}
    ejercicio, campos = _leer_entrada(datos)
    preparar = modelos.get(ejercicio["operacion"])
    if preparar is None:
        raise ValueError("No hay un modelo de sistema para esta entrada.")
    A, b, *_ = preparar(campos)
    return {"textos_A": algebra._cadenas(A), "textos_b": list(map(str, b))}


def ejecutar_banco(datos):
    ejercicio, campos = _leer_entrada(datos)
    return _OPERACIONES[ejercicio["operacion"]](ejercicio, campos)


def _leer_entrada(datos):
    numero = datos.get("numero")
    e = catalogo().get(numero) if type(numero) is int else None
    if e is None:
        raise ValueError("Elegí un ejercicio del 1 al 131.")
    valores = datos.get("campos", {})
    permitidos = {f["id"]:f["valor"] for f in e["campos"]}
    if not isinstance(valores,dict) or not valores.keys() <= permitidos.keys() or any(
        not isinstance(v,str) or len(v)>1800 for v in valores.values()
    ):
        raise ValueError("Revisa los campos editables del ejercicio.")
    return e, {**permitidos, **valores}
