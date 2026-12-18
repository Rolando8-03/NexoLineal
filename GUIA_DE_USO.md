# Guía rápida de la calculadora

1. Instala dependencias y ejecuta Programa8_Grupo4.py como indica README.md.
2. En **Calculadora**, escribe el ejercicio y pulsa **Resolver**. El operador indica qué calcular.
3. En **Métodos numéricos**, alterna entre **Aproximación de raíces** y **Análisis de error** debajo de la primera fila del formulario.

## Cargar ejercicios por número

Abrí la lupa o pulsá **Ctrl+K**, escribí un número del **1 al 131** y pulsá **Enter**. El formulario de su módulo queda abierto con los datos y la configuración editables. Pulsá **Resolver** para calcular.

Por ejemplo, el **1** abre Gauss-Jordan en **Sistemas lineales**, y el **97** abre la factorización LU con los factores. Los problemas cargan su matriz aumentada y se resuelven como cualquier sistema. El **130** y el **131** cargan los mismos datos iniciales y seleccionan Gauss-Seidel o Jacobi en **Método**. [Verificación de los 131 ejercicios](docs/PASO_06.md)

## Calculadora

| Ejercicio | Entrada de teclado |
|---|---|
| Función y dominio | `(x-1)/(x-1)` |
| Derivada y tangente en un punto | `d/dx(x^2+1) @ 3` |
| Primitiva | `∫ 2x dx` |
| Integral definida | `integral(x, 0, 2)` |
| Límite lateral | `lim(x->0+, 1/x)` |
| Logaritmo en base 2 | `log(8,2)` |
| Conversión de un entero entre bases | `base(1011,2,10)` |
| Coordenadas de un vector en otra base | `basevec([2,3],[[1,0],[0,1]],[[1,1],[1,-1]])` |

Se admite LaTeX. Para un límite bilateral omite el signo luego del punto. Las bases vectoriales se escriben como listas de vectores, que se ponen por columnas al construir las matrices. Los ángulos del cálculo simbólico y numérico de raíces están en radianes. Para operaciones trigonométricas numéricas de la Calculadora puedes activar grados. El hexágono de **Identidades trigonométricas** permite seleccionar vértices opuestos o vecinos y consultar las restricciones de cada igualdad. [Referencia del hexágono](https://www.jmap.org/SupportFiles/JMAP_EXTRAS/Handouts/TrigIdentityHexagon.pdf)

## Métodos numéricos

- **Aproximación de raíces.** Elige Bisección, Regula falsi, Newton-Raphson o Secante. Para los cerrados escribe ambos extremos. Para Newton escribe x₀ y selecciona derivada analítica o central con h. Para Secante escribe x₀ y x₁. El formulario queda disponible sobre Resumen, Procedimiento y Gráfica. La gráfica permite seleccionar una fila y ver su intervalo, tangente o secante. Exporta el resultado completo con **Exportar a PDF**.
- **Criterio de parada.** Para el examen, elige **Porcentual estricto** e introduce la tolerancia en porcentaje. Por ejemplo, escribe `0.01` para 0.01 %. Usa **Cantidad fija** para los numerales 113 y 122. La tolerancia opcional en ese modo compara el porcentaje de la última fila. El residuo se muestra de forma independiente. El formato de seis decimales se aplica a la tabla, con cálculo interno a doble precisión.
- **Ejemplo del Programa 7.** Para reproducir la bisección de `x^3-2x-5` en [2,3], elige **Cota absoluta** y escribe `0.0001`. Se obtienen 14 iteraciones y una cota de 0.00006103515625. Con **Porcentual estricto** y `0.01` %, el numeral 109 termina en la fila 13.
- **Análisis de error.** Medición muestra errores con signo, absoluto, relativo y porcentual, además de redondeo y truncamiento. Propagación compara la aproximación diferencial con el cambio exacto. Los ejemplos precargados de Comparar mediciones y Serie de Maclaurin corresponden a los numerales 107 y 108. Punto flotante y Tipos de error incluyen las demostraciones de la sesión 18.
- **Graficadora y Notación posicional.** En Calculadora puedes elegir la escala de la gráfica de una función y descomponer enteros en base 2 o 10. El editor libre admite bases de 2 a 36.

## Los otros apartados

**Sistemas lineales:** elige ecuaciones/variables, llena [A|b] o carga el ejemplo y pulsa Resolver. Las pestañas muestran resumen, Gauss, Gauss-Jordan, comprobación y ecuación matricial. Para el ejemplo de 3×3 se obtiene (7/5,9/5,2).

**Vectores en el espacio:** para combinación, independencia y base, ingresa un vector por línea y separa las componentes con espacios. Agrega el vector objetivo para calcular la combinación. También puedes estudiar rectas, planos, proyecciones y bases ortonormales.

**Matrices:** escribe una fila por línea. A, B y C se conservan al cambiar de operación. En **Reducción y espacios de la matriz** se pueden pedir las bases de los espacios fila, columna y nulo. En **Matrices por bloques**, indica los tamaños de cada bloque en orden.

**Transformaciones lineales:** ingresa la matriz estándar, las componentes de una fórmula o las imágenes de una base. Con los mismos datos puedes evaluar \(T\), estudiar núcleo e imagen o encontrar preimágenes. En **Bases y coordenadas**, escribe un vector de la base por línea y conserva el orden de los vectores.

En las tres páginas, **Cargar ejemplo** rellena los campos del cálculo elegido. **Solución** reúne el resultado y su comprobación. Puedes exportar las pestañas disponibles a PDF.

## Si aparece un mensaje

Corrige el dato en su campo y vuelve a calcular. Un intervalo sin cambio de signo no demuestra que no haya raíces fuera de él. Si se agotan iteraciones, aumenta el máximo o revisa la tolerancia. Si el navegador no abre, copia la URL que imprime la terminal. Si falta una librería, ejecuta la instalación de requirements.txt.

## Métodos iterativos

En **Sistemas lineales**, elegí **Gauss-Seidel y Jacobi** para compararlos, o seleccioná uno por separado. Consultá la [guía del Programa 8](GUIA_PROGRAMA8.md) para seguir el código y reproducir las pruebas.
