"""Programa 7: Bisección propia, gráficas, bases y errores numéricos.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""
import base64
import io
import math
import re
import warnings
from threading import RLock
import numpy as np
import sympy as sp
from modulos.expresiones_seguras import ExpresionSegura, numero_real, X

_CANDADO_GRAFICA = RLock()


def entero_positivo(valor, nombre='Iteraciones máximas', maximo=2000):
    """Valida un entero acotado sin truncar entradas decimales."""
    if not re.fullmatch(r'\d+', str(valor).strip()):
        raise ValueError(f'{nombre}: escribe un entero entre 1 y {maximo}.')
    n = int(str(valor).strip())
    if not 1 <= n <= maximo:
        raise ValueError(f'{nombre}: escribe un entero entre 1 y {maximo}.')
    return n


def intervalo_valido(a, b):
    """Valida extremos y anchura finitos, sin pedir otros datos al usuario."""
    a, b = numero_real(a, 'Límite inferior'), numero_real(b, 'Límite superior')
    if a >= b: raise ValueError('El límite inferior debe ser menor que el superior.')
    if not math.isfinite(b-a): raise ValueError('El intervalo es demasiado amplio para float; reduce sus extremos.')
    return a, b



def evaluar_para_raiz(f, x):
    """Contrasta un cero aparente de la máquina con la expresión original."""
    valor = f.evaluar(x)
    if valor:
        return valor
    exacto = f.simbolica.subs(X, sp.Rational(str(x)))
    if exacto.is_zero is True:
        return 0.0
    valor = float(exacto.evalf(80))
    if not valor or not math.isfinite(valor):
        raise ValueError("La precisión disponible no permite verificar el signo de la función en este punto.")
    return valor

def _evaluar_dato_raiz(f, texto, x):
    exacto = sp.simplify(ExpresionSegura(texto, False).simbolica)
    punto = sp.FiniteSet(exacto)
    dominio = f.dominio_real(punto)
    if dominio is not None and dominio.contains(exacto) == sp.S.false:
        raise ValueError(f'La función no está definida en el dato inicial x = {x:.12g}. Revisa el dominio.')
    if dominio == punto and f.simbolica.subs(X, exacto).is_zero is True:
        return 0.0
    return evaluar_para_raiz(f, x)


def _criterio(d, defecto):
    criterio = d.get('criterio', defecto)
    if criterio not in ('absoluto', 'porcentual', 'fijo'):
        raise ValueError('Selecciona un criterio de parada válido.')
    tol = None
    if criterio != 'fijo' or str(d.get('tolerancia', '')).strip():
        tol = numero_real(d.get('tolerancia', '0.0001'), 'Tolerancia')
        if tol <= 0:
            raise ValueError('La tolerancia debe ser positiva.')
    return criterio, tol, entero_positivo(d.get('max_iter', 100))


def _errores_iteracion(nuevo, anterior):
    if anterior is None:
        return dict(ea=None, er=None, porcentaje=None, er_estado='—')
    cambio = abs(nuevo-anterior)
    relativo = cambio/abs(nuevo) if nuevo else None
    if not math.isfinite(cambio):
        raise ValueError('El cambio supera el rango de la precisión disponible.')
    if relativo is None or not math.isfinite(100*relativo):
        return dict(ea=cambio, er=None, porcentaje=None, er_estado='No definido' if not nuevo else 'Fuera de rango')
    return dict(ea=cambio, er=relativo, porcentaje=100*relativo, er_estado='definido')


def _intervalo_siguiente(a, b, xr, fa, fr):
    signo = 0 if not fr else (1 if (fa < 0) == (fr < 0) else -1)
    return signo, [xr, xr] if signo == 0 else [a, xr] if signo < 0 else [xr, b]


def _cumple_porcentaje(fila, tol):
    return tol is not None and fila['porcentaje'] is not None and fila['porcentaje'] < tol


def biseccion(funcion, a, b, tolerancia='0.0001', max_iter=100, comparar=True, criterio='absoluto'):
    """Implementa Bisección desde cero y registra el intervalo ANTES de actualizarlo."""
    f = ExpresionSegura(funcion)
    textos = a, b
    a, b = intervalo_valido(a, b)
    criterio, E, limite = _criterio(dict(criterio=criterio, tolerancia=tolerancia, max_iter=max_iter), 'absoluto')
    inicial = [a, b]
    fa, fb = (_evaluar_dato_raiz(f, texto, x) for texto, x in zip(textos, inicial))
    n_teorico = max(1, math.ceil(math.log2(b-a) - math.log2(E))) if criterio == 'absoluto' else None
    tabla, anterior = [], None
    estado, mensaje = 'limite', 'Se alcanzó el máximo de iteraciones sin garantizar la tolerancia solicitada.'
    if fa == 0 or fb == 0:
        xr = a if fa == 0 else b
        fr, cota, estado = 0.0, 0.0, 'extremo'
        mensaje = 'Raíz verificada en un extremo. No se requieren iteraciones.'
    else:
        # Los signos opuestos no garantizan continuidad: 1/x no tiene raíz en [-1,1].
        f.exigir_continuidad(a, b)
        if (fa < 0) == (fb < 0):
            raise ValueError('El intervalo no cumple la condición de cambio de signo. Esto no significa que la función no tenga raíces en otros intervalos.')
        for k in range(1, limite + 1):
            xr, cota = a/2 + b/2, (b-a)/2
            fr = evaluar_para_raiz(f, xr)
            signo, siguiente = _intervalo_siguiente(a, b, xr, fa, fr)
            fila = dict(k=k, a=a, b=b, xr=xr, fa=fa, fb=fb, fr=fr, cota=cota,
                        signo=signo, siguiente=siguiente, **_errores_iteracion(xr, anterior))
            tabla.append(fila)
            if fr == 0:
                estado, mensaje = 'exacta', 'Se verificó un cero de la función en esta aproximación.'
                break
            if criterio == 'absoluto' and cota <= E:
                estado, mensaje = 'tolerancia', 'La cota absoluta cumple la tolerancia.'
                break
            if criterio == 'porcentual' and _cumple_porcentaje(fila, E):
                estado, mensaje = 'tolerancia', 'El error porcentual aproximado es estrictamente menor que la tolerancia.'
                break
            if xr == a or xr == b:
                estado, mensaje = 'precision', 'Se alcanzó el límite de precisión de float; no se puede reducir más el intervalo ni garantizar esta tolerancia.'
                break
            # No multiplicar fa*fr evita desbordamientos innecesarios al comparar signos.
            if signo < 0: b, fb = xr, fr
            else: a, fa = xr, fr
            anterior = xr
        if estado == 'limite' and criterio == 'fijo':
            estado, mensaje = 'fijo', 'Se completó la cantidad fija de iteraciones.'
            if E is not None:
                mensaje += (' El error porcentual final cumple la tolerancia estricta.'
                            if _cumple_porcentaje(tabla[-1], E) else
                            ' El error porcentual final no permite dar por cumplida la tolerancia.')
    referencia = {'disponible': False, 'mensaje': 'Comparación externa desactivada.'}
    if comparar:
        try:
            f.exigir_continuidad(*inicial)
            from scipy.optimize import bisect
            # SciPy contrasta el resultado; no interviene en ninguna iteración propia.
            ref = bisect(f.evaluar, *inicial, xtol=1e-12, maxiter=1200)
            referencia = {'disponible': True, 'raiz': ref, 'diferencia': abs(xr-ref),
                          'mensaje': 'Referencia independiente con scipy.optimize.bisect.'}
        except ImportError:
            referencia['mensaje'] = 'Instala SciPy para habilitar el contraste externo.'
        except (ValueError, RuntimeError) as error:
            referencia['mensaje'] = 'No se realizó el contraste externo: ' + str(error)
    return {'tipo': 'biseccion', 'funcion': f.texto, 'latex': sp.latex(f.simbolica),
            'inicial': inicial, 'final': tabla[-1]['siguiente'] if tabla else [xr, xr],
            'tolerancia': E, 'max_iter': limite, 'criterio': criterio,
            'porcentaje': tabla[-1]['porcentaje'] if tabla else None,
            'cambio': tabla[-1]['ea'] if tabla else None,
            'verifica_tolerancia': estado in ('exacta', 'extremo', 'tolerancia') or
                (criterio == 'fijo' and bool(tabla) and _cumple_porcentaje(tabla[-1], E)),
            'teoricas': n_teorico, 'iteraciones': len(tabla), 'raiz': xr, 'residuo': fr,
            'cota': cota, 'estado': estado, 'convergio': estado in ('extremo','exacta','tolerancia'),
            'mensaje': mensaje, 'tabla': tabla, 'referencia': referencia,
            'advertencia_limite': n_teorico is not None and limite < n_teorico,
            'procedimiento': 'Cada fila guarda a y b antes de actualizarlos. Eb=(b-a)/2 es la cota de esa aproximación; La tabla distingue cota, cambio absoluto, porcentaje y residuo.'}


def _intervalos_dominio(dominio):
    """Extrae componentes conexas para no unir una curva a través de un polo."""
    if isinstance(dominio, sp.Interval): return [dominio]
    if isinstance(dominio, sp.Union):
        return [p for arg in dominio.args for p in _intervalos_dominio(arg)]
    return []


def muestrear_funcion(funcion, inferior, superior, puntos=1601, *, evaluador=None, dominio=None):
    """Evalúa puntos reales y separa tramos discontinuos antes de dibujar."""
    f = funcion if isinstance(funcion, ExpresionSegura) else ExpresionSegura(funcion)
    a, b = intervalo_valido(inferior, superior)
    if dominio is None:
        dominio = f.dominio(a, b)
    evaluar = evaluador or f.evaluar
    intervalos = _intervalos_dominio(dominio) if dominio is not None else []
    if dominio == sp.S.EmptySet:
        raise ValueError('La función no tiene valores reales en este intervalo.')
    valores_aislados = []
    componentes = dominio.args if isinstance(dominio, sp.Union) else [dominio]
    for componente in componentes:
        if isinstance(componente, sp.FiniteSet):
            for punto in componente:
                x = float(punto)
                try:
                    y = evaluar(x)
                except (ArithmeticError, ValueError):
                    continue
                valores_aislados.append([[x, y]])
    xs = np.linspace(a, b, puntos)
    segmentos, actual, excluidos, tramo_anterior = [], [], 0, None
    for x in xs:
        tramo = None
        if intervalos:
            for j, inter in enumerate(intervalos):
                izq, der = float(inter.start), float(inter.end)
                if (x > izq if inter.left_open else x >= izq) and (x < der if inter.right_open else x <= der):
                    tramo = j
                    break
        try:
            if (intervalos or valores_aislados) and tramo is None: raise ValueError
            y = evaluar(float(x))
        except ValueError:
            excluidos += 1
            if actual: segmentos.append(actual); actual = []
            tramo_anterior = None
            continue
        if actual and (tramo != tramo_anterior or (not intervalos and abs(y-actual[-1][1]) > 1e4*(1+abs(actual[-1][1])))):
            segmentos.append(actual); actual = []
        actual.append([float(x), y]); tramo_anterior = tramo
    if actual: segmentos.append(actual)
    if valores_aislados:
        segmentos.extend(tramo for tramo in valores_aislados if tramo not in segmentos)
    if not segmentos: raise ValueError('La función no tiene valores reales finitos en este intervalo. Revisa el dominio o cambia los límites.')
    return f, a, b, segmentos, excluidos, dominio


def _imagen_grafica(segmentos, titulo, raiz=None, intervalo_raiz=None, series=None):
    """Renderiza con Matplotlib los datos reales del programa y devuelve un PNG."""
    with _CANDADO_GRAFICA:
        import matplotlib
        matplotlib.use('Agg')
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        fig = Figure(figsize=(10.5, 4.7), dpi=125, facecolor='#0b1728')
        ax = fig.add_subplot(111, facecolor='#0b1728')
        if series:
            for x, y, nombre, color in series: ax.plot(x, y, label=nombre, color=color, linewidth=2)
        else:
            for j, seg in enumerate(segmentos):
                ax.plot([p[0] for p in seg], [p[1] for p in seg], color='#54b5ff', linewidth=2,
                        label=titulo if j == 0 else None)
        ax.axhline(0, color='#60738d', linewidth=.7)
        ax.axvline(0, color='#60738d', linewidth=.7)
        if raiz is not None:
            ax.scatter([raiz], [0], s=65, color='#ffcf58', label=f'Raíz aproximada: {raiz:.9g}', zorder=5)
        if intervalo_raiz:
            ax.axvspan(*intervalo_raiz, color='#54b5ff', alpha=.12, label='Intervalo inicial de Bisección')
        ax.set_title(titulo, color='#e2e8f0', pad=14, fontsize=13)
        ax.set_xlabel('Iteración' if series else 'x', color='#cbd5e1')
        ax.set_ylabel('Valor' if series else 'f(x)', color='#cbd5e1')
        ax.tick_params(colors='#94a3b8'); ax.grid(alpha=.16, color='#94a3b8')
        for spine in ax.spines.values(): spine.set_color('#334155')
        ax.legend(facecolor='#142944', labelcolor='#e2e8f0', edgecolor='#334155', fontsize=9)
        fig.tight_layout(); buffer = io.BytesIO(); FigureCanvasAgg(fig).print_png(buffer)
        return 'data:image/png;base64,' + base64.b64encode(buffer.getvalue()).decode('ascii')


def graficar(funcion, inferior='-5', superior='5', raiz=None, intervalo_raiz=None, *, interactiva=False):
    """Entrega gráfica, dominio y cantidad de puntos; no calcula raíces por sí solo."""
    f, a, b, segmentos, excluidos, dominio = muestrear_funcion(funcion, inferior, superior)
    if raiz is not None:
        raiz = numero_real(raiz, 'Raíz aproximada')
    resultado = {
        'tipo': 'grafica', 'funcion': f.texto, 'latex': sp.latex(f.simbolica),
        'intervalo': [a, b], 'puntos': 1601, 'validos': 1601 - excluidos,
        'excluidos': excluidos, 'tramos': len(segmentos),
        'dominio': str(dominio) if dominio is not None else 'No determinado simbólicamente; muestreo controlado.',
        'procedimiento': 'Se evaluaron 1601 puntos. Se excluyen valores fuera del dominio y se separan los intervalos continuos para no cruzar asíntotas.',
    }
    if interactiva:
        resultado['grafica'] = [dict(nombre='f(x)', tipo='curva', segmentos=segmentos, ejes=['x', 'f(x)'])]
        if raiz is not None:
            resultado['grafica'].append(dict(nombre='Raíz aproximada', tipo='punto', segmentos=[[[raiz, 0]]]))
        if intervalo_raiz:
            resultado['grafica'][0]['intervalo'] = intervalo_raiz
    else:
        resultado['imagen'] = _imagen_grafica(segmentos, 'f(x) = ' + f.texto, raiz, intervalo_raiz)
    return resultado


def notacion_posicional(numero, base=10):
    """Descompone dígitos por potencias; convierte bases con divisiones sucesivas."""
    if str(base) not in ('2', '10'): raise ValueError('Selecciona base de origen 10 o 2.')
    base = int(base)
    r = convertir_base(numero, base, 2)
    r.update(tipo='posicional', base=base, binario=r['destino'],
             procedimiento='Cada dígito se multiplica por la potencia de su posición. El binario se obtiene por divisiones entre 2 y residuos leídos en orden inverso. Para negativos se conserva el signo.')
    return r


def convertir_base(numero, origen, destino):
    """Descompone el entero en su base y reconstruye por divisiones en la base destino."""
    alfabeto = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    if not (2 <= origen <= 36 and 2 <= destino <= 36):
        raise ValueError('Usa bases enteras entre 2 y 36.')
    texto = str(numero).strip().upper()
    negativo = texto.startswith('-')
    digitos = texto[1:] if texto.startswith(('-', '+')) else texto
    if not 1 <= len(digitos) <= 256 or any(c not in alfabeto[:origen] for c in digitos):
        raise ValueError(f'Escribe un entero de hasta 256 dígitos válidos en base {origen}.')
    filas = []
    for i, c in enumerate(digitos):
        valor, potencia = alfabeto.index(c), len(digitos)-i-1
        filas.append(dict(digito=valor, simbolo=c, potencia=potencia, aporte=str(valor*origen**potencia)))
    total = sum(int(fila['aporte']) for fila in filas)
    divisiones, salida, n = [], [], total
    while n:
        q, resto = divmod(n, destino)
        divisiones.append(dict(dividendo=str(n), cociente=str(q), resto=resto, simbolo=alfabeto[resto]))
        salida.append(alfabeto[resto])
        n = q
    signo = '-' if negativo and total else ''
    return dict(origen=texto, destino=signo+(''.join(reversed(salida)) or '0'), negativo=negativo,
                decimal=signo+str(total), filas=filas, divisiones=divisiones,
                base_origen=origen, base_destino=destino)


def _precision(expr):
    """Obtiene un real de alta precisión para comparar sin restas float prematuras."""
    n = sp.N(expr, 45)
    if n.is_real is not True or n.is_finite is not True:
        raise ValueError('El cálculo no produce un número real finito.')
    return n


def calcular_errores(verdadero, aproximado, decimales=6):
    """Calcula errores absoluto, relativo y porcentual; relativo indefinido si xv=0."""
    v = ExpresionSegura(verdadero, False); a = ExpresionSegura(aproximado, False)
    v.evaluar(); a.evaluar()
    if not re.fullmatch(r'[0-9]{1,2}', str(decimales)) or not 0 <= int(decimales) <= 15:
        raise ValueError('Usa una precisión de 0 a 15 lugares decimales.')
    escala = 10**int(decimales)
    entrada = _precision(a.simbolica)
    absoluto_escalado = sp.Abs(a.simbolica)*escala
    signo = sp.sign(entrada)
    redondeo = signo*sp.floor(absoluto_escalado+sp.Rational(1, 2))/escala
    truncamiento = signo*sp.floor(absoluto_escalado)/escala
    et = _precision(v.simbolica-a.simbolica)
    ea = sp.Abs(et)
    cero = sp.simplify(v.simbolica) == 0
    er = None if cero else _precision(ea/sp.Abs(v.simbolica))
    return {'tipo':'errores','verdadero':str(_precision(v.simbolica)),
            'aproximado':str(entrada), 'absoluto':str(ea), 'signo':str(et),
            'decimales':int(decimales), 'redondeo':str(_precision(redondeo)), 'truncamiento':str(_precision(truncamiento)),
            'error_redondeo':str(_precision(v.simbolica-redondeo)),
            'error_truncamiento':str(_precision(v.simbolica-truncamiento)),
            'relativo':None if cero else str(er), 'porcentual':None if cero else str(_precision(100*er)),
            'procedimiento':'Ea = |xv − xa|; Er = Ea / |xv|; Er(%) = 100·Er. El valor de referencia se toma como verdadero para esta comparación.',
            'mensaje':'El error relativo y su porcentaje no están definidos porque el valor verdadero es cero.' if cero else 'Los tres errores se calcularon a partir de los dos valores ingresados.'}


def comparar_mediciones(d):
    primera = calcular_errores(d['verdadero'], d['aproximado'], d.get('decimales', 6))
    segunda = calcular_errores(d['verdadero2'], d['aproximado2'], d.get('decimales', 6))
    porcentajes = [medicion['porcentual'] for medicion in (primera, segunda)]
    if None in porcentajes:
        mensaje = 'La comparación relativa requiere valores verdaderos distintos de cero.'
    else:
        p, q = map(sp.Float, porcentajes)
        mensaje = ('Ambas mediciones tienen el mismo error relativo porcentual.' if p == q else
                   f'El error relativo porcentual es más grave en la {("primera" if p > q else "segunda")} medición.')
    return dict(tipo='comparacion', mediciones=[primera, segunda], mensaje=mensaje)


def maclaurin_exp(d):
    """Suma los términos de exp(x) y para por el error aproximado porcentual."""
    x = ExpresionSegura(d.get('x', '0.5'), False).simbolica
    referencia = ExpresionSegura(d.get('verdadero', '1.648721'), False).simbolica
    tol = _precision(ExpresionSegura(d.get('tolerancia', '0.05'), False).simbolica)
    if abs(_precision(x)) > 10 or tol <= 0:
        raise ValueError('Usa |x| ≤ 10 y una tolerancia porcentual positiva.')
    x, referencia = _precision(x), _precision(referencia)
    suma, termino, filas, primera = sp.S.Zero, sp.S.One, [], None
    for k in range(101):
        if k:
            termino = termino*x/k
        anterior, suma = suma, suma+termino
        et = abs((referencia-suma)/referencia)*100 if referencia else None
        ea = abs((suma-anterior)/suma)*100 if k and suma else None
        filas.append(dict(k=k, termino=str(termino), suma=str(suma),
                          verdadero=str(et) if et is not None else None,
                          aproximado=str(ea) if ea is not None else None))
        if ea is not None and ea < tol:
            primera = k
            break
    return dict(tipo='maclaurin', x=str(x), referencia=str(referencia), tolerancia=str(tol),
                primera=primera, filas=filas)


def propagacion(x, dx, funcion='sin(x) + x**2'):
    """Compara el cambio lineal de primer orden con el cambio real de f."""
    f = ExpresionSegura(funcion)
    xp, dp = ExpresionSegura(x,False), ExpresionSegura(dx,False)
    x0, delta = xp.evaluar(), dp.evaluar()
    f.evaluar(x0); f.evaluar(x0+delta)
    if delta: f.exigir_continuidad(min(x0,x0+delta), max(x0,x0+delta))
    derivada = sp.diff(f.simbolica, X)
    exact_x, exact_d = xp.simbolica, dp.simbolica
    if f.simbolica.has(sp.Abs):
        izquierda = sp.limit(derivada, X, exact_x, dir='-')
        derecha = sp.limit(derivada, X, exact_x, dir='+')
        if izquierda != derecha:
            raise ValueError('La función no es derivable en este valor de x. Elige un punto donde exista la derivada para aplicar propagación de primer orden.')
    pendiente = _precision(derivada.subs(X,exact_x))
    dy = _precision(pendiente*exact_d)
    real = _precision(f.simbolica.subs(X,exact_x+exact_d) - f.simbolica.subs(X,exact_x))
    diferencia = _precision(sp.Abs(real-dy))
    return {'tipo':'propagacion','funcion':f.texto,'latex':sp.latex(f.simbolica),
            'derivada':sp.latex(derivada),'x':x0,'dx':delta,'pendiente':str(pendiente),
            'aproximado':str(dy),'real':str(real),'diferencia':str(diferencia),
            'porcentual':str(_precision(100*diferencia/sp.Abs(real))) if real else None,
            'procedimiento':'Se deriva automáticamente la función. Δy aproximado = f′(x)·Δx; Δy real = f(x+Δx)−f(x). Es una aproximación de primer orden: El error de linealización se obtiene comparando ambos cambios.'}


TIPOS_ERROR = [
    {'nombre':'Error inherente','definicion':'Proviene de la incertidumbre de los datos de entrada.', 'ejemplo':'Una longitud medida como 2.30 m con resolución de 0.01 m ya contiene incertidumbre antes de calcular.'},
    {'nombre':'Error de redondeo','definicion':'Aparece al representar o guardar un valor con un número finito de dígitos.', 'ejemplo':'Redondear 1/3 a 0.3333 introduce un error absoluto de aproximadamente 0.0000333333.'},
    {'nombre':'Error de truncamiento numérico','definicion':'Se produce al sustituir un proceso infinito o continuo por un procedimiento finito.', 'ejemplo':'Aproximar sin(1) por 1 − 1/6 omite términos de la serie de Taylor; el error es aproximadamente 0.00813765.'},
    {'nombre':'Overflow','definicion':'El resultado excede el mayor número representable por el tipo numérico.', 'ejemplo':'Multiplicar el máximo float64 por 2 puede devolver inf y una advertencia; el comportamiento se observa en la demostración.'},
    {'nombre':'Underflow','definicion':'Un resultado demasiado pequeño pierde precisión y puede terminar en cero.', 'ejemplo':'Dividir el menor subnormal positivo float64 entre 2 puede producir 0.0. Los subnormales permiten una pérdida gradual de precisión.'},
    {'nombre':'Error del modelo matemático','definicion':'Surge porque las ecuaciones elegidas simplifican el fenómeno real.', 'ejemplo':'Un modelo de caída libre sin resistencia del aire puede diferir de la trayectoria medida aun si sus ecuaciones se resuelven exactamente.'},
]


def punto_flotante():
    """Ejecuta demostraciones observadas y captura advertencias NumPy de rango."""
    info = np.finfo(float)
    demos = []
    for nombre, operacion in [('Overflow',lambda:np.float64(info.max)*np.float64(2)),
                              ('Underflow',lambda:np.nextafter(np.float64(0),np.float64(1))/np.float64(2))]:
        with warnings.catch_warnings(record=True) as capturadas:
            warnings.simplefilter('always')
            with np.errstate(over='warn',under='warn',invalid='warn',divide='warn'):
                resultado = operacion()
        demos.append({'nombre':nombre,'resultado':str(resultado),
                      'advertencias':[str(w.message) for w in capturadas],
                      'finito':bool(np.isfinite(resultado))})
    return {'tipo':'flotante','suma':repr(0.1+0.2),'referencia':repr(0.3),
            'iguales':0.1+0.2==0.3,'diferencia':repr(abs((0.1+0.2)-0.3)),
            'epsilon':str(info.eps),'siguiente_uno':repr(float(np.nextafter(1.,2.))),
            'maximo':str(info.max),'minimo_normal':str(info.tiny),
            'minimo_subnormal':str(np.nextafter(np.float64(0),np.float64(1))),
            'demos':demos,'tipos':TIPOS_ERROR,
            'inestabilidad':{'directo':str((1e16+1)-1e16),'reordenado':str((1e16-1e16)+1)},
            'procedimiento':'0.1 y 0.2 no tienen expansión binaria finita. La suma se redondea a 0.30000000000000004. El épsilon de máquina (numpy.finfo(float).eps) es la distancia entre 1.0 y el siguiente float mayor. Los ejemplos muestran lo observado con float64 y NumPy en esta ejecución; no son resultados universales para cualquier tipo u operación.'}


def resolver_raiz(d):
    metodo = d.get("metodo", "biseccion")
    if metodo == "biseccion":
        r = biseccion(d["funcion"], d["a"], d["b"], d["tolerancia"], d["max_iter"],
                      comparar=d.get("criterio", "absoluto") == "absoluto",
                      criterio=d.get("criterio", "absoluto"))
        r["metodo"] = metodo
    else:
        r = iterar_raiz(d, metodo)
    posiciones = list(r["inicial"]) + [f["xr"] for f in r["tabla"]]
    a, b = min(posiciones), max(posiciones)
    margen = (b-a)*0.15 or max(0.1, abs(a)*0.05)
    try:
        r["curva"] = muestrear_funcion(d["funcion"], a-margen, b+margen, puntos=201)[3]
    except (ArithmeticError, ValueError):
        r["curva"] = []
    return r


def iterar_raiz(d, metodo):
    if metodo not in ("falsa", "newton", "secante"):
        raise ValueError("Método de raíces desconocido.")
    f = ExpresionSegura(d["funcion"])
    criterio, tol, limite = _criterio(d, "absoluto")
    h = None
    if metodo == "newton":
        b = numero_real(d["a"], "Aproximación inicial")
        a = b
        derivada = sp.diff(f.simbolica, X)
        if d.get("derivacion") == "numerica":
            h = numero_real(d.get("h"), "Paso h")
            if h <= 0:
                raise ValueError("El paso h debe ser positivo.")
    elif metodo == "falsa":
        a, b = intervalo_valido(d["a"], d["b"])
    else:
        a, b = [numero_real(d[k], "Aproximación") for k in ("a", "b")]
    inicial = [a, b]
    fa = _evaluar_dato_raiz(f, d["a"], a)
    fb = fa if metodo == "newton" else _evaluar_dato_raiz(f, d["b"], b)
    tabla, visitados = [], set()
    xr, fr = b, fb
    estado, mensaje, convergio = "limite", "Máximo de iteraciones alcanzado.", False
    if fa == 0 or fb == 0:
        xr, fr = (a, fa) if fa == 0 else (b, fb)
        estado, mensaje, convergio = "extremo", "Raíz verificada en un dato inicial.", True
    else:
        if metodo == "falsa":
            f.exigir_continuidad(a, b)
            if (fa < 0) == (fb < 0):
                raise ValueError("Falsa posición requiere extremos con signos opuestos.")
        anterior = None if metodo == "falsa" else b
        for k in range(1, limite+1):
            evaluaciones = {}
            try:
                if metodo == "newton":
                    if h:
                        if b-h == b or b+h == b:
                            raise ValueError("El paso h no se distingue de cero con la precisión disponible.")
                        fm, fp = f.evaluar(b-h), f.evaluar(b+h)
                        pendiente = (fp-fm)/(2*h)
                        evaluaciones = dict(x_menos=b-h, x_mas=b+h, f_menos=fm, f_mas=fp)
                    else:
                        punto = sp.Rational(str(b))
                        if derivada.has(sp.sign, sp.Piecewise, sp.Derivative):
                            # En una esquina, sustituir directamente puede dar una pendiente falsa.
                            cociente = (f.simbolica- f.simbolica.subs(X, punto))/(X-punto)
                            izq, der = (sp.limit(cociente, X, punto, dir=lado) for lado in ("-", "+"))
                            if izq != der or izq.is_finite is not True:
                                raise ValueError("La función no es derivable en la aproximación actual.")
                        pendiente = float(derivada.subs(X, punto))
                    if not math.isfinite(pendiente) or abs(pendiente) <= 1e-12*abs(fb):
                        estado, mensaje = "pendiente", "Derivada nula, casi nula o no finita. No se puede calcular el siguiente corte."
                        break
                else:
                    if a == b or fa == fb:
                        estado, mensaje = "denominador", "Denominador cero: los dos datos tienen la misma abscisa o evaluación."
                        break
                    pendiente = (fb-fa)/(b-a)
                    if not pendiente or not math.isfinite(pendiente):
                        estado, mensaje = "denominador", "La pendiente de la secante queda fuera de la precisión disponible."
                        break
                nuevo = b-fb/pendiente
                if not math.isfinite(nuevo):
                    estado, mensaje = "divergencia", "La iteración produjo una aproximación fuera del rango finito."
                    break
                if metodo == "falsa" and not a <= nuevo <= b:
                    estado, mensaje = "precision", "La precisión disponible no conserva la interpolación dentro del intervalo."
                    break
                valor = evaluar_para_raiz(f, nuevo)
                errores = _errores_iteracion(nuevo, anterior)
            except (ValueError, ArithmeticError, TypeError, NotImplementedError) as error:
                estado = "evaluacion"
                mensaje = "No se pudo continuar en esta iteración. " + str(error)
                break
            xr, fr = nuevo, valor
            fila = dict(k=k, a=a, b=b, fa=fa, fb=fb, xr=xr, fr=fr, pendiente=pendiente, **errores, **evaluaciones)
            if metodo == "falsa":
                fila["signo"], fila["siguiente"] = _intervalo_siguiente(a, b, xr, fa, fr)
            tabla.append(fila)
            if fr == 0:
                estado, mensaje, convergio = "exacta", "Raíz verificada.", True
                break
            cumple = (criterio == "absoluto" and abs(xr-(b if anterior is None else anterior)) <= tol and abs(fr) <= tol
                      or criterio == "porcentual" and _cumple_porcentaje(fila, tol))
            if cumple:
                estado, convergio = "tolerancia", True
                mensaje = ("Cambio y residuo dentro de la tolerancia." if criterio == "absoluto"
                           else "El error porcentual aproximado es estrictamente menor que la tolerancia.")
                mensaje += (" El intervalo conserva una raíz." if metodo == "falsa" else
                            " La existencia de una raíz queda sin certificar por este criterio.")
                break
            if xr in visitados or xr == anterior or (metodo == "falsa" and xr in (a, b)):
                estado = "estancamiento"
                mensaje = "Se repitió una aproximación sin verificar una raíz ni satisfacer el criterio."
                break
            visitados.add(xr)
            anterior = xr
            if metodo == "falsa":
                if fila["signo"] < 0:
                    b, fb = xr, fr
                else:
                    a, fa = xr, fr
            else:
                a, fa, b, fb = b, fb, xr, fr
        if estado == "limite" and criterio == "fijo":
            estado, mensaje = "fijo", "Se completó la cantidad fija de iteraciones."
            if tol is not None:
                mensaje += (" El error porcentual final cumple la tolerancia estricta."
                            if _cumple_porcentaje(tabla[-1], tol) else
                            " El error porcentual final no permite dar por cumplida la tolerancia.")
    return dict(tipo="raiz", metodo=metodo, funcion=f.texto, latex=sp.latex(f.simbolica),
                inicial=inicial, tabla=tabla, raiz=xr, residuo=fr, mensaje=mensaje, estado=estado,
                tolerancia=tol, max_iter=limite, criterio=criterio, iteraciones=len(tabla), convergio=convergio,
                porcentaje=tabla[-1]["porcentaje"] if tabla else None,
                cambio=tabla[-1]["ea"] if tabla else None,
                verifica_tolerancia=convergio or (criterio == "fijo" and bool(tabla) and _cumple_porcentaje(tabla[-1], tol)),
                derivada=sp.latex(derivada) if metodo == "newton" and h is None else None, paso=h)


def ejecutar_numericos(datos):
    """Despacha las cuatro opciones sin mezclar entrada/salida con los algoritmos."""
    op = datos.get('opcion','biseccion')
    if op == 'biseccion' and 'metodo' in datos: return resolver_raiz(datos)
    if op == 'biseccion': return biseccion(datos.get('funcion',''),datos.get('a',''),datos.get('b',''),datos.get('tolerancia','0.0001'),datos.get('max_iter',100))
    if op == 'graficador': return graficar(datos.get('funcion',''),datos.get('a','-5'),datos.get('b','5'),datos.get('raiz'),datos.get('intervalo_raiz'), interactiva=datos.get('interactiva', False))
    if op == 'posicional': return notacion_posicional(datos.get('numero',''),datos.get('base',10))
    if op == 'errores': return calcular_errores(datos.get('verdadero',''),datos.get('aproximado',''),datos.get('decimales',6))
    if op == 'comparacion': return comparar_mediciones(datos)
    if op == 'maclaurin': return maclaurin_exp(datos)
    if op == 'propagacion': return propagacion(datos.get('x',''),datos.get('dx',''),datos.get('funcion','sin(x) + x**2'))
    if op == 'flotante': return punto_flotante()
    raise ValueError('Selecciona una de las opciones de Métodos Numéricos.')
