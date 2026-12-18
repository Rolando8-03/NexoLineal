# Guía para explicar Jacobi y Gauss-Seidel

## Cómo usar la calculadora

1. Extraé el ZIP, instalá las dependencias según el README y ejecutá `python Programa8_Grupo4.py`.
2. Entrá en **Sistemas lineales → Jacobi y Gauss-Seidel**. Ingresá la matriz aumentada $[A\mid b]$ o presioná **Cargar ejemplo**. Las configuraciones están al lado de la matriz.
3. El formulario propone $x^{(0)}=0$, tolerancia $0.0001$ y máximo $100$. Si hay un cero diagonal, aparece una alerta y se habilita **Ordenar Matriz**. Activá la casilla y volvé a resolver. Al editar A o cambiar su orden, la casilla vuelve a desactivarse hasta una nueva alerta.
4. Presioná **Resolver sistema**. Una alerta muestra el progreso y se cierra automáticamente. Revisá **Resumen**, **Gauss-Seidel**, **Jacobi** y **Comparación**. En esta última pestaña podés exportar las tablas y todos los procedimientos a PDF.

En la terminal, ejecutá `python Programa8_Grupo4.py --consola` y elegí **Sistemas lineales → Jacobi y Gauss-Seidel**. La gráfica y la exportación PDF están en la versión de navegador local.

## Qué cambia entre los dos métodos

En la fila $i$ despejamos $x_i$ calculando $(b_i-\sum_{j\ne i}a_{ij}x_j)/a_{ii}$.

| Jacobi | Gauss-Seidel |
| --- | --- |
| Recorre todas las filas leyendo `anterior`. | Copia `anterior` en `nuevo` y actualiza `nuevo` en orden. |
| Escribe los resultados en una lista aparte. | Los componentes ya calculados se reutilizan en la misma iteración. |

En el ejemplo de clase, desde $(0,0,0)$, ambos obtienen $x_1^{(1)}=14/10=1.4$. En la segunda ecuación, Jacobi usa $x_1^{(0)}=0$ y obtiene $x_2^{(1)}=0.5$. Gauss-Seidel ya tiene $x_1^{(1)}=1.4$ y obtiene $x_2^{(1)}=(-5-5(1.4))/(-10)=1.2$. La primera iteración completa da $(1.4,0.5,1.4)$ y $(1.4,1.2,0.9)$, respectivamente.

## Cómo seguir el código

Todo el algoritmo está en [modulos/metodos_iterativos.py](modulos/metodos_iterativos.py).

| Función | Explicación para la defensa |
| --- | --- |
| `validar_datos` | Comprueba que $A$ sea cuadrada, que $b$ y $x^{(0)}$ tengan $n$ componentes y que la tolerancia y el máximo sean válidos. |
| `diagnosticar_diagonal` | Compara $\lvert a_{ii}\rvert$ con $\sum_{j\ne i}\lvert a_{ij}\rvert$ en cada fila. Si gana la diagonal en todas, se cumple una condición suficiente de convergencia. |
| `_buscar_orden` | Prueba los órdenes posibles de las ecuaciones con `permutations`. Cada orden usa todas las filas una vez. Primero se busca dominancia y, si la diagonal original tiene ceros, se intenta también encontrar un orden sin ceros. |
| `paso_jacobi` y `paso_gauss_seidel` | Ejecutan una sola iteración con la ecuación despejada. Compará la lista que lee cada función. |
| `iterar` | Calcula un paso, mide el cambio y el residuo, guarda la fila y decide si continúa. Ambos métodos pasan por el mismo ciclo. |
| `resolver_iterativos` | Prepara las entradas, aplica el mismo orden a $A$ y $b$, corre ambos métodos y contrasta las aproximaciones con Gauss y prepara la comparación. |

El navegador ejecuta [js/programa8.js](js/programa8.js), que toma los datos, llama al servidor y presenta las filas que calcula Python. El servidor local está en [Programa8_Grupo4.py](Programa8_Grupo4.py).

## Cómo interpretar el resultado

- **Error entre iteraciones.** $\lVert x^{(k)}-x^{(k-1)}\rVert_\infty$ es el mayor cambio entre componentes. Se alcanza la tolerancia cuando este valor es menor o igual que $\varepsilon$. En $k=0$ el cambio aún no existe. Si $x^{(0)}$ ya arroja residuo cero en el cálculo, se devuelve sin pasos.
- **Residuo.** $\lVert Ax^{(k)}-b\rVert_\infty$ mide cuánto falla la peor ecuación original. Puede superar la tolerancia aun cuando el cambio ya sea pequeño, como en Jacobi en el caso 1.
- **Referencia.** Tras iterar, Gauss con sustitución regresiva calcula la solución de referencia cuando el sistema tiene solución única. Se informa la diferencia máxima por componente para cada método que alcanza la tolerancia.
- **Reordenamiento.** Se cambia la posición de las ecuaciones en $A$ y $b$. Las incógnitas siguen en el mismo orden. Si no hay una diagonal sin ceros, el programa pide corregir la entrada. Si hay una diagonal válida sin dominancia estricta, puede iterar y muestra el diagnóstico.
- **Advertencias.** El programa avisa si el error crece en cinco comparaciones consecutivas. Si se agota el máximo, reporta el último vector como aproximación de la corrida. Si aparecen valores no finitos, se queda con la última fila registrada.

| Caso | Qué demostrar | Jacobi | Gauss-Seidel |
| --- | --- | ---: | ---: |
| Sesión 21, ejemplo 1 | Ambos alcanzan la tolerancia con dominancia estricta. | 16 | 5 |
| Diagonal cero | Reordenar a $F_2,F_1,F_3$ permite resolver. | 8 | 6 |
| Errores crecientes | Los dos llegan al máximo y muestran una advertencia. | 12 | 12 |
| Sin dominancia estricta | Un sistema sin esta condición suficiente puede converger. | 31 | 16 |

Para la defensa, cargá el primer ejemplo, señalá qué valor reutiliza Gauss-Seidel, explicá qué indica el residuo y luego ejecutá el caso de diagonal cero con el reordenamiento desactivado y activado.

## Normas, diferencias y procedimientos

La columna de norma euclidiana usa $\sqrt{\sum_i(\Delta x_i)^2}$. El criterio de parada sigue siendo la norma infinito.

Cada iteración tiene un desplegable que muestra las sustituciones por incógnita, las diferencias por componente, ambas normas y el residuo del sistema original. Las fórmulas están en modulos/presentacion_iterativos.py y se comparten con el PDF.

En Comparación se muestra la resta vectorial $x_{método}-x_G$ y el porcentaje $\|x_{método}-x_G\|_\infty/\|x_G\|_\infty\times100$. Si la referencia es nula, el porcentaje se muestra como indefinido. Si el sistema no tiene solución única, se informa que no existe una referencia única.

modulos/exportar_iterativos.py crea un PDF con fórmulas matemáticas vectoriales. Instalá las dependencias de requirements.txt para habilitar la exportación.
