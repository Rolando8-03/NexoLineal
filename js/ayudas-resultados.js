// Comparte las explicaciones de resultados sin modificar el diseño de las fichas.
const reglasAyudaResultado = [
  [/regla de la suma|regla de la resta/, "Deriva cada término por separado y conserva su signo: (u+v)′=u′+v′ y (u−v)′=u′−v′."],
  [/regla de la potencia/, "Para un exponente constante n, multiplica por n, reduce el exponente en 1 y deriva la función interior: (uⁿ)′=n·uⁿ⁻¹·u′, en los puntos donde la potencia sea derivable."],
  [/integrar el producto/, "Tras multiplicar por el factor integrante, integra (μy)′=μq para obtener μy=∫μq dx+C. Después divide entre μ para despejar y."],
  [/regla del producto/, "Para u(x)v(x), deriva como u′v+uv′: deriva un factor cada vez y suma ambos términos."],
  [/regla del cociente/, "Para u(x)/v(x), calcula (u′v−uv′)/v², con v distinto de cero."],
  [/cambio de base numerica/, "Convierte el número a un entero sumando dígito por base elevada a posición. Después divide sucesivamente entre la base destino y lee los residuos en orden inverso."],
  [/aislar la derivada/, "Despeja la derivada de mayor orden pasando los demás términos al otro miembro y dividiendo por su coeficiente. Ese coeficiente debe ser distinto de cero en el dominio considerado."],
  [/ecuacion lineal/, "Para una ecuación lineal de primer orden escribe y′+p(x)y=q(x). Comprueba que el coeficiente de y′ permita dividir antes de aplicar el factor integrante."],
  [/cambio de base del logaritmo/, "Usa log_b(u)=ln(u)/ln(b), con u>0, b>0 y b≠1. Sustituye el argumento y la base indicados antes de simplificar el cociente."],
  [/dominio y codominio/, "Cuenta las coordenadas del vector de entrada y las de su imagen. Si la matriz estándar tiene m filas y n columnas, la transformación va de Rⁿ a Rᵐ."],
  [/conjunto en el dominio/, "Escribe la familia de entrada como un punto más combinaciones de los vectores directores. Los parámetros libres recorren el conjunto al que se aplicará la transformación."],
  [/producto descendente|producto ascendente/, "Multiplica las tres entradas de la diagonal indicada en el arreglo de Sarrus. Los productos descendentes se suman y los ascendentes se restan para obtener el determinante."],
  [/cambio absoluto/, "Resta la aproximación anterior a la actual y toma el valor absoluto: |x nuevo − x anterior|."],
  [/cota absoluta/, "En bisección la distancia del punto medio a cualquiera de los extremos es (b−a)/2. Esa distancia acota el error si el intervalo conserva la raíz."],
  [/δy aproximado/, "Calcula la derivada en x y multiplícala por la perturbación: Δy aproximado = f′(x)·Δx."],
  [/δy real/, "Evalúa la función en el punto perturbado y resta su valor original: Δy real = f(x+Δx)−f(x)."],
  [/^base (10|2)$/, "La representación decimal suma cada dígito por la potencia de su base. Para obtener la representación binaria divide sucesivamente entre 2 y lee los residuos en orden inverso."],
  [/intercambio/, "Intercambia las dos filas indicadas, incluidos los términos independientes. Solo cambia el orden de las ecuaciones, conservando sus soluciones."],
  [/interseccion/, "Impone simultáneamente las condiciones de los conjuntos o iguala sus parametrizaciones. Resuelve el sistema para hallar sus elementos comunes."],
  [/tabla de pasos/, "Parte de la condición inicial y avanza con el paso indicado. Euler usa la pendiente al inicio; Runge-Kutta 4 combina cuatro pendientes con pesos 1,2,2,1 divididos entre 6."],
  [/grafica|representacion geometrica|curva de la regla/, "Representa los datos del ejercicio sobre los ejes indicados. Las funciones se evalúan en puntos de su dominio; los tramos separados evitan unir discontinuidades. En vectores y transformaciones se dibujan las componentes e imágenes calculadas."],
  [/resultado$|evaluar y simplificar/, "Sustituye los valores indicados, resuelve primero paréntesis y funciones, después potencias, productos y cocientes, y finalmente sumas y restas. Conserva las restricciones de los denominadores y de cada función."],
  [/valor verdadero|valor aproximado|referencia|datos de entrada/, "El valor verdadero o de referencia permite comparar la aproximación del ejercicio. El valor aproximado es el dato ingresado o el producido por el método indicado."],
  [/unica entrada|diagonal triangular/, "En una matriz 1×1, el determinante es su única entrada. En una matriz triangular, es el producto de las entradas diagonales."],
  [/particion de/, "Divide la matriz en los bloques indicados conservando el orden de filas y columnas. Cada bloque se opera respetando sus dimensiones."],
  [/desarrollo termino por termino/, "Distribuye los productos sobre las sumas y calcula cada componente por separado. Agrupa los términos de la misma posición para obtener la expresión final."],
  [/llevar h|valor admisible|todo h/, "Trata h como una incógnita, reúne sus términos en el primer miembro y resuelve el sistema aumentado. La compatibilidad determina si h es único, libre o no admite valores."],
  [/bases elegidas/, "Coloca los vectores de cada base como columnas en el orden indicado. Comprueba su independencia antes de usarlos para convertir coordenadas."],
  [/forma matricial|sistema aumentado|sistema de ecuaciones|sistema matricial|sistema original|sistema que define/, "Coloca los coeficientes de cada ecuación en una fila de A, las incógnitas en x y los términos independientes en b. Así se obtiene Ax=b y su matriz aumentada [A|b]."],
  [/solucion unica|solucion general/, "Despeja las variables con pivote y expresa las variables libres con parámetros. Sin variables libres, una solución compatible es única; con ellas se obtiene una familia de soluciones."],
  [/resultado escalar/, "Evalúa las operaciones de la expresión en el orden indicado. Un determinante, una norma o un producto punto producen un número; las operaciones posteriores se realizan con ese escalar."],
  [/reconstruccion/, "Multiplica cada vector de la base o del conjunto generador por su coeficiente y suma los resultados. Compara esa suma con el vector que se desea reconstruir."],
  [/evaluacion sucesiva/, "Evalúa la primera transformación en el vector dado y usa su imagen como entrada de la segunda. Compara el resultado con la regla de composición."],
  [/newton|tangente y derivada/, "Newton-Raphson usa x siguiente = x − f(x)/f′(x). La derivada es analítica o central, según la opción elegida; la tangente corta el eje en la nueva aproximación."],
  [/biseccion|punto medio y cota/, "Calcula el punto medio (a+b)/2 y conserva el subintervalo con cambio de signo. La mitad de la anchura del intervalo acota el error cuando se cumplen las hipótesis del método."],
  [/regula falsi/, "La recta entre (a,f(a)) y (b,f(b)) corta el eje en la nueva aproximación. Se conserva el extremo que mantiene el cambio de signo."],
  [/secante/, "Calcula la pendiente entre las dos aproximaciones anteriores y usa el corte de esa secante con el eje como aproximación siguiente."],
  [/error con signo/, "Resta el valor aproximado al valor verdadero: E = verdadero − aproximado. El signo indica el sentido del error."],
  [/error absoluto|diferencia absoluta/, "Toma el valor absoluto de la diferencia entre los dos valores comparados."],
  [/error relativo|comparacion relativa/, "Divide el error absoluto entre el valor absoluto de referencia. Si la referencia es cero, el error relativo no está definido."],
  [/porcentual|porcentaje|error verdadero|error aproximado/, "El error relativo se multiplica por 100. El verdadero usa la referencia; el aproximado compara dos aproximaciones sucesivas y divide entre la actual. Un denominador cero deja el porcentaje indefinido."],
  [/medicion|datos y errores|calculo de los errores|sustituciones/, "Calcula E = verdadero − aproximado, su valor absoluto y, si la referencia no es cero, |E/verdadero| y 100|E/verdadero|."],
  [/redondeo|truncamiento/, "El redondeo conserva el valor más próximo con las cifras indicadas; el truncamiento descarta las cifras restantes. Después se resta cada aproximación a la referencia."],
  [/propagacion|diferencial|cambio exacto|comparar los dos cambios/, "Aproxima el cambio mediante f′(x)·Δx y calcula el cambio real f(x+Δx)−f(x). La diferencia entre ambos mide la aproximación diferencial."],
  [/maclaurin|sumar termino|suma acumulada/, "Para e^x suma x^k/k! desde k=0. Compara la suma actual con la anterior y con la referencia para calcular los errores."],
  [/equivalencia entre bases|cada posicion|descomponer segun la posicion/, "Multiplica cada dígito por la base elevada a su posición, empezando en cero por la derecha, y suma los aportes."],
  [/dividir por la base|leer los residuos/, "Divide sucesivamente el entero entre la base destino. Los residuos, leídos desde el último hasta el primero, forman el número convertido."],
  [/float|epsilon|0.1 \+ 0.2|orden de las operaciones|overflow|underflow/, "Los números en coma flotante se almacenan con precisión binaria finita. Cada operación puede redondearse; el orden y los límites de representación explican las diferencias mostradas."],
  [/coeficiente diagonal|dominancia diagonal/, "Compara |aᵢᵢ| con la suma de |aᵢⱼ| fuera de la diagonal de su fila. La dominancia estricta en todas las filas garantiza la convergencia de Jacobi y Gauss-Seidel."],
  [/jacobi/, "Despeja cada incógnita y usa únicamente los valores de la iteración anterior. En la comparación, resta la referencia de Gauss-Jordan; el porcentaje divide la norma de esa diferencia entre la norma de la referencia."],
  [/gauss-seidel/, "Despeja cada incógnita y usa los valores recién calculados de esa misma iteración. En la comparación, resta la referencia de Gauss-Jordan y normaliza su norma para obtener el porcentaje."],
  [/sor|relajacion/, "Combina el valor anterior con la actualización de Gauss-Seidel: x nuevo = (1−ω)x anterior + ωx de Gauss-Seidel."],
  [/normas del cambio|tabla de pasos|tabla de .*|iteracion|aproximacion/, "Cada fila parte de la aproximación anterior y aplica la fórmula del método elegido. El cambio se calcula entre filas consecutivas; el residuo evalúa las ecuaciones originales con la aproximación obtenida."],
  [/parada|criterio y error/, "Compara el error calculado con la tolerancia y el límite de iteraciones configurados. Los criterios absolutos también comprueban el residuo cuando el método lo requiere."],
  [/residuo|comproba.*ax|comprobar ax|sustitucion en ax/, "Sustituye la solución en el sistema original y calcula Ax−b. Un residuo cero comprueba la igualdad exacta; en aproximaciones se informa su tamaño."],
  [/gauss-jordan|forma.*reducida/, "Aplica operaciones elementales por filas hasta obtener pivotes iguales a 1 y ceros encima y debajo de cada pivote."],
  [/escalon|reduccion|pivotes/, "Usa intercambios, múltiplos y sumas de filas para eliminar entradas bajo los pivotes. Las columnas con pivote identifican las variables principales."],
  [/sistema homogeneo|solucion de ax=0|nucleo|base.*nul|vectores.*nul/, "Resuelve Ax=0, asigna parámetros a las variables libres y separa sus coeficientes. Esos vectores generan el núcleo; su cantidad es la nulidad."],
  [/rango.*nulidad/, "El rango cuenta los pivotes y la nulidad cuenta las variables libres. Para n columnas se cumple rango(A)+nulidad(A)=n."],
  [/independen|relacion de dependencia|relacion entre los polinomios/, "Coloca los vectores, o sus coeficientes, como columnas y resuelve Ac=0. Solo la solución trivial implica independencia; una solución no nula da una relación de dependencia."],
  [/base.*columna|espacio generado|subespacio generado|columnas pivote/, "Reduce la matriz de generadores y toma las columnas de la matriz original que corresponden a pivotes. Estas columnas forman una base del espacio generado."],
  [/base.*fila/, "Escalona la matriz y toma sus filas no nulas, que conservan el espacio fila y son linealmente independientes."],
  [/ortonormal|normas unitarias/, "Obtén primero vectores ortogonales y divide cada vector no nulo entre su norma para que todos tengan longitud 1."],
  [/base ortogonal/, "Aplica Gram-Schmidt: resta a cada vector sus proyecciones sobre los vectores ortogonales ya obtenidos."],
  [/criterio del vector cero|elemento cero/, "Sustituye el vector cero en las condiciones del conjunto. Si no pertenece, el conjunto no puede ser un subespacio vectorial."],
  [/cierre bajo suma/, "Suma dos elementos genéricos del conjunto y comprueba que el resultado satisface sus condiciones de pertenencia."],
  [/cierre bajo escalares|homogeneidad/, "Multiplica un vector por un escalar y comprueba que T(cu)=cT(u), o que cu sigue en el conjunto si se estudia un subespacio."],
  [/aditividad|comparar la suma/, "Calcula T(u+v) y T(u)+T(v) por separado y simplifica su diferencia. La igualdad debe cumplirse para todos los vectores del dominio."],
  [/linealidad|transformacion lineal/, "Comprueba aditividad y homogeneidad. Ambas deben cumplirse para todos los vectores y escalares; un contraejemplo basta para descartar la linealidad."],
  [/subespacio|conjunto vacio|contraejemplo/, "Comprueba que el conjunto contiene el cero y es cerrado bajo suma y multiplicación por escalares. Una condición que falla descarta el subespacio."],
  [/preimagen/, "Iguala la regla de transformación al vector objetivo y resuelve Ax=b. La solución es vacía, única o una familia parametrizada según la compatibilidad y las variables libres."],
  [/imagen del origen/, "Evalúa la regla en el vector cero. Toda transformación lineal debe enviar el origen al origen."],
  [/imagenes.*base|imagenes.*canonicos|imagenes como columnas|matriz estandar/, "Evalúa T en cada vector de la base del dominio y coloca las coordenadas de sus imágenes como columnas, respetando el orden de las bases."],
  [/imagen|columnas de la imagen/, "Aplica la matriz o la regla al vector o familia indicados. Para una base de la imagen, selecciona las columnas originales correspondientes a los pivotes."],
  [/cambio.*base|cambio de b a c|matriz en las bases|coordenadas|base de origen|base de destino|mismo vector/, "Forma las matrices con las bases como columnas. Reconstruye el vector con la base de origen y resuelve el sistema en la base destino para obtener sus nuevas coordenadas."],
  [/pertenencia|combinacion lineal|coeficientes de combinacion|reconstrui|combinacion de columnas/, "Forma Ac=b con los generadores como columnas y el vector objetivo como b. Resuelve los coeficientes y comprueba que su combinación reconstruye el objetivo."],
  [/composicion|primero t|despues s/, "Aplica primero la transformación interior y después la exterior. En matrices, el producto se escribe en el mismo orden funcional: matriz exterior por matriz interior."],
  [/biyectividad/, "Comprueba que el núcleo solo contiene el cero y que la imagen coincide con el codominio. Ambas condiciones hacen la transformación biyectiva."],
  [/cramer|cociente de determinantes/, "Si det(A) es distinto de cero, reemplaza la columna de cada incógnita por b y divide el determinante obtenido entre det(A)."],
  [/sarrus|suma de diagonales/, "En una matriz 3×3 suma los tres productos diagonales descendentes y resta los tres ascendentes. Sarrus no se aplica a otros tamaños."],
  [/cofactor|adjunta/, "Calcula cada menor al retirar su fila y columna, aplica el signo (−1)^(i+j) y transpón la matriz de cofactores para obtener la adjunta."],
  [/determinante/, "Expande por cofactores, aplica Sarrus en 3×3 o reduce a forma triangular, según el método seleccionado. Al triangular, multiplica la diagonal y corrige los intercambios y escalados de filas."],
  [/inversa/, "Comprueba que la matriz sea cuadrada y no singular. Reduce [A|I] a [I|A⁻¹] o divide la adjunta entre det(A), según el método elegido; verifica multiplicando por A."],
  [/transpuest|transposicion/, "Intercambia filas y columnas: la entrada (i,j) pasa a (j,i). La transpuesta de un producto invierte el orden de sus factores."],
  [/producto cruz|vector normal|area del paralelogramo/, "Calcula el producto cruz en tres dimensiones con sus menores y signos alternados. El resultado es perpendicular a ambos vectores; su norma es el área del paralelogramo."],
  [/producto punto/, "Multiplica las componentes de igual posición y suma todos esos productos para obtener un escalar."],
  [/angulo/, "Usa cos(θ)=(u·v)/(‖u‖‖v‖) y aplica arccos. Si alguno de los vectores es cero, el ángulo no está definido."],
  [/proyeccion/, "Para proyectar u sobre un vector no nulo v calcula [(u·v)/(v·v)]v. La diferencia entre u y su proyección es perpendicular a v."],
  [/ortogonal|residuo perpendicular/, "Calcula el producto punto. Dos vectores son ortogonales cuando ese producto es cero."],
  [/unitario/, "Divide cada componente del vector entre su norma. El vector cero no admite normalización."],
  [/norma|longitudes/, "Suma los cuadrados de las componentes y toma la raíz cuadrada. La norma al cuadrado conserva la suma sin extraer la raíz."],
  [/distancia/, "Resta los vectores y calcula la norma de la diferencia."],
  [/producto por escalar|escalamiento/, "Multiplica cada entrada del vector o matriz por el escalar indicado."],
  [/producto|multiplicar/, "Para matrices, cada entrada del producto es la suma de los productos entre una fila de la izquierda y una columna de la derecha. Las dimensiones interiores deben coincidir."],
  [/potencia/, "Multiplica la matriz cuadrada por sí misma tantas veces como indica el exponente. El exponente cero produce la identidad."],
  [/suma|resta|distributiv|operar componente/, "Suma o resta las entradas que ocupan la misma posición. Para verificar una propiedad, calcula los dos miembros y compara sus entradas."],
  [/direccion|forma vectorial|forma parametrica|parametrizacion|ecuacion vectorial/, "Usa un punto inicial y suma múltiplos de los vectores directores. Para dos puntos, la dirección es punto final menos punto inicial."],
  [/ecuacion cartesiana|puntos en el plano|puntos en la recta/, "Usa las direcciones o un vector normal para escribir las ecuaciones del lugar geométrico. Sustituye los puntos para comprobar que las satisfacen."],
  [/factor integrante/, "Para y′+p(x)y=q(x), calcula μ(x)=exp(∫p(x)dx). Multiplicar por μ convierte el primer miembro en la derivada de μy."],
  [/condicion.*inicial/, "Sustituye el punto y el valor inicial en la solución general y resuelve las constantes. Si hay dos condiciones, determina ambas constantes."],
  [/separar e integrar/, "Reúne los términos de y con dy y los de x con dx e integra ambos miembros. Revisa también las soluciones constantes que pudieran perderse al dividir."],
  [/ecuacion caracteristica/, "Para la ecuación lineal homogénea con coeficientes constantes sustituye y=e^(rx). Las raíces del polinomio resultante determinan la solución general."],
  [/euler|runge/, "Parte de la condición inicial y avanza con el paso indicado. Euler usa la pendiente al inicio; Runge-Kutta 4 combina cuatro pendientes con pesos 1,2,2,1 divididos entre 6."],
  [/orden de integracion/, "Integra primero respecto de la variable interior, tratando las otras como constantes. Sustituye sus límites antes de continuar con la siguiente variable."],
  [/primitiva en los extremos|valor del tramo/, "Obtén una primitiva F y evalúa F(b)−F(a). Para extremos impropios se usan límites y se exige convergencia."],
  [/impropio/, "Separa los puntos singulares o extremos infinitos y calcula cada integral como límite. Todos los límites necesarios deben converger por separado."],
  [/primitiva|integrar|integral|cuadratura|lectura del area/, "Busca una primitiva cuya derivada reproduzca el integrando. En una integral definida evalúa los extremos o usa la cuadratura indicada; el área bajo el eje aporta signo negativo."],
  [/regla de la cadena/, "Deriva la función exterior evaluada en la interior y multiplica por la derivada de la función interior."],
  [/derivada|gradiente|pendiente y recta/, "Aplica las reglas de derivación a la expresión. En derivadas parciales trata las demás variables como constantes; el gradiente reúne esas derivadas. La tangente usa y=f(a)+f′(a)(x−a)."],
  [/dominio|restriccion del logaritmo|derivabilidad/, "Impone las restricciones de la expresión: denominadores distintos de cero, radicandos pares no negativos y argumentos de logaritmos positivos. La derivabilidad puede exigir restricciones adicionales."],
  [/logaritmo/, "Usa log_b(u)=ln(u)/ln(b), con u>0, b>0 y b≠1."],
  [/infinito|limite|sustitucion no aplicable/, "Analiza a qué valor se aproxima la función, usando límites laterales cuando corresponde. La sustitución directa solo basta cuando la expresión es continua en el punto."],
  [/evaluar|sustitucion|simplificacion|regla simplificada/, "Sustituye los valores indicados en la expresión, respeta el orden de las operaciones y simplifica conservando las restricciones del dominio."],
  [/igualdad|ambos miembros|verific|comprob|compatibilidad/, "Calcula los dos miembros con los mismos datos y compara sus valores o entradas. La igualdad se verifica si su diferencia se simplifica a cero."],
  [/balance|conservacion|flujo|equilibrio|precios|produccion|modelo/, "Traduce las condiciones del problema a ecuaciones: entradas igual a salidas o cantidades totales requeridas. Resuelve el sistema y comprueba las restricciones del contexto."],
  [/no negatividad|minimos|no factible/, "Impone que todas las cantidades del modelo sean no negativas y resuelve las desigualdades sobre los parámetros de la solución."],
  [/contradic|incompatible|sin valores/, "Busca una fila equivalente a 0=c con c distinto de cero. Esa contradicción impide que exista una solución."],
  [/matriz|vector|puntos dados|tercer punto|escalares|datos|expresion|conjunto dado|regla ingresada|funcion/, "Organiza los datos indicados en el título respetando su orden y dimensiones. Las filas, columnas o componentes son los operandos que se usan en las operaciones posteriores."],
];

function explicacionResultado(item) {
  if (item.ayuda) return item.ayuda;
  if (item.fila) return "Aplica la operación indicada a toda la fila. Las operaciones elementales conservan las soluciones del sistema equivalente.";
  if (item.titulo === "Solución general" && item.formulas?.some(f => f.startsWith("y(x)="))) {
    return "Resuelve la ecuación diferencial con el método indicado y conserva las constantes de integración. Las condiciones iniciales permiten determinar esas constantes.";
  }
  const titulo = String(item.titulo ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const regla = reglasAyudaResultado.find(([patron]) => patron.test(titulo));
  return regla?.[1] || item.nota || "Sigue las igualdades de izquierda a derecha: se parte de los datos del ejercicio y se realizan las operaciones indicadas hasta obtener el resultado. Las condiciones escritas delimitan cuándo es válido.";
}

const instalarAyudasResultado = (() => {
  const selector = "[data-sis-help], .sis-result-card, .sis-step, #num-resultados .num-tarjeta, #basica-resultado .num-tarjeta, .num-metricas > div, .iter-superficie, .iter-aproximacion, .iter-desplegable, .iter-paso-orden, .raiz-sustituciones details, .calc-identidad-ficha";
  let ayuda, activa, temporizador, descripcionAnterior, anclaFoco, anclaPuntero;
  function ocultar() {
    clearTimeout(temporizador);
    if (activa) {
      if (descripcionAnterior === null) activa.removeAttribute("aria-describedby");
      else activa.setAttribute("aria-describedby", descripcionAnterior);
    }
    activa = null;
    anclaFoco = null;
    anclaPuntero = null;
    if (ayuda) ayuda.hidden = true;
  }
  function preparar(ficha) {
    if (!ficha.dataset.sisHelp) {
      const titulo = ficha.querySelector("h3, h4, summary, strong, span")?.textContent ||
        ficha.closest('[role="tabpanel"]')?.querySelector("h2")?.textContent || "";
      const notas = [...ficha.querySelectorAll("p")].filter(p => !p.querySelector(".katex"));
      ficha.dataset.sisHelp = explicacionResultado({titulo, nota: notas.map(p => p.textContent.trim()).join(" ")});
    }
    if (!ficha.hasAttribute("tabindex")) {
      if (ficha.matches("details")) ficha.querySelector("summary")?.setAttribute("aria-description", ficha.dataset.sisHelp);
      else ficha.tabIndex = 0;
    }
  }
  function posicionar(ficha) {
    const caja = ficha.getBoundingClientRect();
    ayuda.style.left = Math.max(8, Math.min(caja.left, innerWidth - ayuda.offsetWidth - 8)) + "px";
    ayuda.style.top = (caja.top > ayuda.offsetHeight + 12 ? caja.top - ayuda.offsetHeight - 8 :
      Math.max(8, Math.min(caja.bottom + 8, innerHeight - ayuda.offsetHeight - 8))) + "px";
  }
  function mostrar(ficha, demora, conFoco = false) {
    ocultar();
    if (conFoco) anclaFoco = ficha;
    else anclaPuntero = ficha;
    preparar(ficha);
    temporizador = setTimeout(() => {
      if (!ficha.isConnected || !ficha.getClientRects().length) return;
      activa = ficha;
      descripcionAnterior = ficha.getAttribute("aria-describedby");
      ficha.setAttribute("aria-describedby", [descripcionAnterior, ayuda.id].filter(Boolean).join(" "));
      ayuda.textContent = ficha.dataset.sisHelp;
      ayuda.hidden = false;
      posicionar(ficha);
    }, demora);
  }
  return base => {
    if (!ayuda) {
      ayuda = document.createElement("div");
      ayuda.id = "nexo-explicacion-resultado";
      ayuda.className = "sis-help";
      ayuda.setAttribute("role", "tooltip");
      ayuda.hidden = true;
      document.body.append(ayuda);
      document.addEventListener("pointerover", e => {
        const ficha = e.target.closest(selector);
        if (anclaFoco && ficha === anclaFoco && anclaFoco.contains(document.activeElement)) return;
        if (e.pointerType === "mouse" && ficha && ficha !== e.relatedTarget?.closest?.(selector)) mostrar(ficha, 550);
      });
      document.addEventListener("pointerout", e => {
        const ficha = e.target.closest(selector);
        if (ficha && ficha !== e.relatedTarget?.closest?.(selector) && !anclaFoco?.contains(document.activeElement)) ocultar();
      });
      document.addEventListener("focusin", e => {
        const ficha = e.target.closest(selector);
        if (ficha) mostrar(ficha, 0, true);
      });
      document.addEventListener("focusout", ocultar);
      document.addEventListener("keydown", e => { if (e.key === "Escape") ocultar(); });
      document.addEventListener("scroll", () => {
        if (anclaFoco?.contains(document.activeElement) || anclaPuntero?.matches(":hover")) {
          if (activa) posicionar(activa);
        } else ocultar();
      }, true);
      document.addEventListener("nexo:vista", ocultar);
      window.addEventListener("resize", ocultar);
    }
    ocultar();
    base.querySelectorAll(selector).forEach(preparar);
  };
})();
