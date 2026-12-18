// Convierte entradas guardadas por los antiguos selectores de tema.
const filas = texto => texto.trim().split(/\s*\n\s*/).map(f => f.trim().split(/\s+/));
const tupla = valores => "(" + valores.join(",") + ")";

export function actualizarEjercicio(d) {
  if (d.incisos || ["parametro", "polinomios"].includes(d.opcion)) return d;
  if (d.pagina === "vectores") {
    const expresiones = {suma:"v1+v2", resta:"v1-v2", escalar:"c1v1", norma:"norma(v1)",
      distancia:"distancia(v1,v2)", punto:"punto(v1,v2)", angulo:"angulo(v1,v2)",
      proyeccion:"proy(v1,v2)", cruz:"cruz(v1,v2)", todo:"v1+v2",
      recta:"recta(v1,v2)", plano:"plano(v1,v2,v3)", ax:"ax(A,v1,v2,c1)"};
    if (["operaciones","geometria","propiedades"].includes(d.grupo) && expresiones[d.opcion]) {
      const puntos = d.grupo === "geometria" ? [d.p,d.q,d.punto_r] : [d.u,d.v];
      return {...d, grupo:"expresion", opcion:"calcular", expresion:expresiones[d.opcion],
        vectores:puntos.filter(Boolean).map(p => {
          const [v] = filas(p);
          return {dimension:v.length, valor:tupla(v)};
        }), escalares:d.c ? [d.c] : []};
    }
    if (d.grupo === "subespacios" || d.grupo === "generadores") {
      const generadores = d.vectores && filas(d.vectores);
      return {...d, grupo:"espacio", opcion:"auto", ambiente:"rn",
        dimension_espacio:d.dimension || generadores[0].length,
        definicion:d.ecuaciones || generadores.map(tupla).join("\n"), objetivo:d.b ? tupla(filas(d.b)[0]) : ""};
    }
  }
  if (d.pagina === "matrices" && typeof d.A === "string") {
    const operaciones = {suma:"A+B", resta:"A-B", escalar:"c1*A", producto:"A*B",
      transpuesta:"A^T", potencia:"A^" + d.exponente};
    const expr = d.grupo === "reduccion" ? "A" : d.grupo === "operaciones" ? operaciones[d.opcion] :
      d.grupo === "determinante" && ({determinante:"det(A)", inversa:"A^{-1}", ambos:"A^{-1}"})[d.opcion];
    if (expr) return {...d, grupo:"expresion", opcion:"evaluar", expresion:expr,
      matrices:{A:filas(d.A), ...(d.B && {B:filas(d.B)})}, escalares:d.c ? {c1:d.c} : {},
      metodo_determinante:d.opcion === "determinante" ? d.metodo : undefined,
      metodo_inversa:d.opcion === "inversa" || d.opcion === "ambos" ? d.metodo : undefined};
  }
  if (d.pagina === "transformaciones" && ["definir","analisis"].includes(d.grupo)) {
    const modo = d.modo || "matriz";
    const tabla = modo === "matriz" ? filas(d.A) : modo === "imagenes" ? filas(d.imagenes) : null;
    const regla = modo === "matriz" ? d.A : tabla ? tabla.map(tupla).join("\n") : d.formula;
    return {...d, grupo:"estudio", opcion:"completo", modo_transformacion:modo,
      dominio:modo === "matriz" ? tabla[0].length : tabla ? tabla.length : Number(d.dimension),
      codominio:modo === "matriz" ? tabla.length : tabla ? tabla[0].length : regla.trim().split(/\n+/).length,
      definicion:regla, evaluacion:"vectores", conjunto:d.v ? tupla(filas(d.v)[0]) : "",
      ...(d.b && {preimagen:tupla(filas(d.b)[0])}), base_imagenes:d.base_imagenes ? filas(d.base_imagenes).map(tupla).join("\n") : "",
      cambiar_bases:false};
  }
  return d;
}
