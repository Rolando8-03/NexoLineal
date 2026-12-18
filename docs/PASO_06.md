# Banco de ejercicios del examen final

El catálogo usa la numeración de la *Guía de ejercicios · Examen Final III Corte*, Universidad Americana, págs. 3–26. Cada ficha conserva su referencia, datos originales y compartidos, método y campos editables. Los numerales 11, 56 y 57 incluyen las figuras de la guía. En el 106 se aplica la expresión del cambio exacto, \(f(x+\Delta x)-f(x)\), y se distingue de la aproximación diferencial.

En el buscador global, Enter sobre un número del 1 al 131 abre el formulario habitual con los datos y el método. Los enlaces anteriores `#ejercicio-N` siguen abriendo el módulo correspondiente. La solicitud de cálculo se envía al pulsar el botón del formulario.

Los sistemas de problemas aplicados se precargan como matrices aumentadas y se resuelven con las pestañas de Sistemas lineales. Los formularios normales también permiten clasificar formas escalonadas por incisos, calcular combinaciones e independencia de vectores, hallar un parámetro h, comprobar la independencia de polinomios, evaluar una expresión matricial por línea y convertir dos números.

## Verificación reproducible

```sh
python -B -m unittest pruebas pruebas_programa7 pruebas_programa8 pruebas_banco
python -B Programa8_Grupo4.py --sin-abrir --puerto 8123
```

Las pruebas de navegador requieren Playwright, Chromium y PyMuPDF. Con el servidor abierto, ejecutá `python -B -m pruebas_web.banco --pdf muestra --casos --manual`. El recorrido comprueba los 131 destinos y sus controles editables, y verifica que la precarga espere al botón Resolver. Contrasta el cálculo de cada formulario habitual con referencias independientes. La opción `--manual` repite los cálculos rellenando los controles desde una página nueva y compara las salidas. La opción `--pdf muestra` comprueba diez exportaciones en GitHub Actions. Con `--pdf todos` se exporta un informe por ejercicio.

[Consultar la matriz de aceptación de los 131 ejercicios](aceptacion-paso-06.csv).

El 108 alcanza la tolerancia después de seis términos, en \(k=5\). El 130 utiliza Gauss-Seidel y llega a la cuarta iteración. El 131 utiliza Jacobi y llega a la sexta, con la misma matriz y el mismo umbral del 1 %.
