const ICONOS_MODULOS = {
  sistemas:'M3 3h6v6H3z M15 3h6v6h-6z M9 15h6v6H9z M9 6h6 M6 9v3h12V9 M12 12v3',
  vectores:'M4 20 19 5 M12 5h7v7 M4 12v8h8',
  matrices:'M8 3H4v18h4 M16 3h4v18h-4 M9 8h1m4 0h1m-6 5h1m4 0h1m-6 4h1m4 0h1',
  transformaciones:'M3 18 8 5l4 14z M13 17l4-12 4 14z',
  calculadora:'M5 2h14v20H5z M8 6h8 M8 10h1m3 0h1m3 0h.2m-8 4h1m3 0h1m3 0h.2m-8 4h1m3 0h1',
  numericos:'M3 3v17h19 M5 15l5-7 4 4 6-9'
};
function crearIconoNexo(path) {
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 24 24');
  svg.setAttribute('aria-hidden','true');
  const line=document.createElementNS(svg.namespaceURI,'path');
  for(const [attribute,value] of Object.entries({d:path,fill:'none',stroke:'currentColor','stroke-width':1.65,'stroke-linejoin':'round','stroke-linecap':'round'})){
    line.setAttribute(attribute,value);
  }
  svg.append(line);
  return svg;
}
// Los campos se comparten; cada método declara únicamente los que necesita.
const MODULOS = {
  sistemas: {nombre:'Sistemas lineales', resumen:'Gauss, Gauss-Jordan, LU y Cramer.', icono:'sistemas', opciones:[
    ['gauss','Eliminación de Gauss','aug'],['jordan','Gauss-Jordan','aug'],
    ['lu','Factorización LU','aug'],['cramer','Regla de Cramer','aug']]},
  vectores: {nombre:'Vectores en el espacio', resumen:'Productos, ángulos, proyecciones y bases.', icono:'vectores', opciones:[
    ['punto','Producto escalar','u v'],['angulo','Ángulo entre vectores','u v'],['cruz','Producto vectorial','u v'],
    ['proyeccion','Proyección ortogonal','u v'],['suma','Suma de vectores','u v'],['norma','Norma y vector unitario','u'],
    ['base','Bases y espacio generado','vectores']]},
  matrices: {nombre:'Matrices', resumen:'Determinantes, inversas y operaciones.', icono:'matrices', opciones:[
    ['determinante','Determinante','A det'],['inversa','Matriz inversa','A inv'],['reduccion','Reducción por filas','A'],
    ['suma','Suma de matrices','A B'],['producto','Producto matricial','A B'],['transpuesta','Transpuesta','A']]},
  transformaciones: {nombre:'Transformaciones lineales', resumen:'Imagen, núcleo y cambio de base.', icono:'transformaciones', opciones:[
    ['estandar','Matriz estándar','imagenes'],['evaluar','Imagen de un vector','A vt'],
    ['nucleo','Núcleo e imagen','A'],['cambio','Cambio de base','base_b base_c coordenadas_b']]},
  calculadora: {nombre:'Calculadora', resumen:'Aritmética, derivadas, integrales y gráficas.', icono:'calculadora', opciones:[
    ['aritmetica','Aritmética','funcion'],['derivada','Derivada','funcion punto'],['integral','Integral indefinida','funcion'],
    ['definida','Integral definida','funcion inferior superior'],['parcial','Derivadas parciales'],['integral2','Integral doble'],['integral3','Integral triple'],['edo','EDO analítica'],['edo_numerica','EDO numérica'],['grafica','Graficadora','funcion a b']]},
  numericos: {nombre:'Métodos numéricos', resumen:'Raíces y sistemas iterativos.', icono:'numericos', opciones:[
    ['biseccion','Bisección','funcion a b tolerancia max_iter'],['secante','Secante','funcion xant xact tolerancia max_iter'],
    ['newton','Newton-Raphson','funcion inicial derivacion h tolerancia max_iter'],
    ['jacobi','Jacobi','aug x0 tolerancia max_iter orden'],['seidel','Gauss-Seidel','aug x0 tolerancia max_iter orden'],
    ['sor','Relajación sucesiva (SOR)','aug x0 omega tolerancia max_iter orden']]}
};
