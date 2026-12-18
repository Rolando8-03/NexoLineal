# NexoLineal · Programa 8 · Grupo 4

Calculadora integrada de Álgebra Lineal y Métodos Numéricos. El Programa 8 integra **Jacobi y Gauss-Seidel** en Sistemas lineales. También incluye **Errores** (Bisección, Graficador, Notación posicional y Errores numéricos) y LU con reordenamiento automático de filas.

Autor: Rolando Enrique Mayorga Mena.
Ingeniería de Sistemas · MTM0120 Álgebra Lineal · Grupo 4.
Docente: MSc. José Andrés Munguía Cortez.

## GitHub Pages

[Abrir NexoLineal](https://rolando8-03.github.io/NexoLineal/)

La página abre `index.html` y ejecuta los cálculos y la exportación a PDF en el
navegador con el mismo motor Python que usa la versión local. No requiere
instalar Python. Se necesita conexión para descargar Pyodide y sus bibliotecas.
Las bibliotecas de Métodos Numéricos y del PDF se descargan al usar esas funciones.

Para probar la misma versión estática, ejecuta `python -m http.server 8000`
en la raíz y abre `http://localhost:8000/index.html`. GitHub Pages publica la
versión de la rama `master` mediante el flujo existente de GitHub Actions.

## Inicio con Python local

Requiere Python 3.10 o posterior. Abre una terminal en la carpeta del proyecto:

```bash
python -m pip install -r requirements.txt
python Programa8_Grupo4.py
```

En Windows: `Instalar_dependencias.bat` una vez y luego `Abrir_ventana.bat`.
En Linux/macOS, usa `python3` si `python` no está disponible.
El programa abre el navegador y ejecuta los cálculos en Python local. Mantén la terminal abierta; Ctrl+C termina el servidor. Si el puerto 8765 está ocupado se elige otro y se imprime la dirección correcta.
Después de instalar las dependencias, el modo local funciona sin conexión. Las bibliotecas de interfaz están incluidas.

## Consola

```bash
python Programa8_Grupo4.py --consola
```

Elige **1. Sistemas → 2. Comparar Jacobi y Gauss-Seidel** para el Programa 8, o **6. Errores** para el Programa 7. También se conserva `python main.py` para consola y `python main.py --gui` para interfaz.

## Errores (Programa 7)

- **Bisección:** escribe f, a, b; la precisión predeterminada es 0.0001 y el máximo 100. Ambos se pueden cambiar en “Precisión e iteraciones”. Algoritmo propio con tabla completa, cota Eb, errores entre aproximaciones y comparación independiente con SciPy. Los ejemplos cargan datos y calculan automáticamente. Botones para transferir la función y raíz al graficador, analizar la precisión y exportar CSV.
- **Graficador:** 1601 puntos, control del dominio, separación de tramos, título, ejes, cuadrícula y leyenda. No busca raíces por sí solo.
- **Notación posicional:** número entero y base 10/2; equivalencia, potencias y divisiones automáticas. Negativos como signo y magnitud, no complemento a dos.
- **Errores numéricos:** dos valores para Ea/Er/porcentaje; x y Δx para propagación con derivada automática; experimentos de punto flotante y seis tipos de error sin entradas adicionales.

Funciones autorizadas: sin/sen, cos, tan, exp, log/ln (natural), log10, sqrt, abs, asin, acos, atan, sinh, cosh y tanh. Constantes pi y e. Multiplica con *, eleva con ** (la interfaz también normaliza ^). Ejemplo: `sin(x) + x**2`.

## Álgebra lineal en la web

- **Vectores en el espacio** reúne operaciones vectoriales, rectas y planos, combinación, independencia, bases y Gram–Schmidt.
- **Matrices** reúne operaciones, verificación de propiedades, reducción, espacios asociados, determinante, inversa y operaciones por bloques.
- **Transformaciones lineales** trabaja con matrices estándar, fórmulas polinómicas e imágenes de una base. Incluye núcleo, imagen, preimágenes, coordenadas, cambio de base y composición.

La portada da acceso a seis módulos y permite alternar entre los temas claro y oscuro. El buscador se abre con Ctrl o ⌘ + K. Desde allí también se puede abrir Conjuntos. La graficadora está en Calculadora. Raíces, Errores y Sistemas iterativos están en Métodos numéricos. Los ejercicios resueltos se pueden recuperar desde el historial de ese navegador.

En Sistemas lineales, **Factorización LU** acepta la matriz aumentada o los factores L y U junto con b. **Regla de Cramer** muestra la sustitución de columnas en sistemas invertibles. Las opciones de igualación, sustitución y reducción comparten por ahora la solución general por eliminación.

## Jacobi y Gauss-Seidel

En **Sistemas lineales → Gauss-Seidel y Jacobi**, cargá un ejemplo o ingresá un sistema cuadrado. Ambos métodos usan los mismos parámetros. Se muestran el diagnóstico de la diagonal, la tabla de cada método, la gráfica y la referencia exacta por Gauss. Los resultados se organizan en cuatro pestañas. El botón Exportar a PDF junto a las pestañas incluye las tablas completas y todos los procedimientos.

La [guía del Programa 8](GUIA_PROGRAMA8.md) explica el código y contiene un ejemplo para la defensa. La carpeta `evidencias/` reúne las ejecuciones de los tres casos obligatorios.

## Verificación

```bash
python -m unittest pruebas pruebas_programa7 pruebas_programa8 -v
```

Las 56 pruebas incluyen la primera iteración de cada método, la referencia exacta, el reordenamiento, entradas inválidas, crecimiento del error y valores no finitos. También cubren los módulos anteriores.

Las capturas de `evidencias/` proceden de la calculadora ejecutada, sin recreaciones. La explicación del algoritmo para la defensa está en `GUIA_PROGRAMA8.md`.

## Organización

`Programa8_Grupo4.py`: inicio y servidor local.
`modulos/operaciones_web.py`: selecciona las operaciones Python para la web y el servidor local.
`js/motor-python-worker.js`: ejecuta Python en segundo plano en la versión estática.
`modulos/metodos_iterativos.py`: validación, reordenamiento, Jacobi y Gauss-Seidel.
`modulos/presentacion_iterativos.py`: expresiones LaTeX compartidas.
`modulos/exportar_iterativos.py`: PDF con tablas y procedimientos.
`js/programa8.js`: formulario, alertas, pestañas, gráfica y exportación.
`modulos/metodos_numericos.py`: algoritmos y gráficas del Programa 7.
`modulos/expresiones_seguras.py`: lista blanca AST y dominio simbólico.
`modulos/factorizacion.py`, `modulos/modulo_lu.py`: LU exacta con permutaciones.
`js/programa7.js`: experiencia de usuario del apartado Errores.
`python/`, `modulos/`, `teoremas/`: módulos anteriores integrados.
`assets/vendor/`: dependencias locales de interfaz.

Límites prácticos: expresiones de hasta 300 caracteres; máximas iteraciones entre 1 y 2000; enteros posicionales de hasta 256 dígitos. Bisección rechaza intervalos cuya continuidad no pueda certificar simbólicamente.
