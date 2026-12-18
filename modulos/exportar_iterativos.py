"""Exporta tablas y procedimientos con fórmulas LaTeX y tipografía matemática.

Matplotlib interpreta las expresiones LaTeX y entrega trazados de los glifos.
ReportLab coloca esos trazados como vectores en el PDF: el archivo se mantiene
nítido al ampliar y el usuario puede exportarlo sin instalar una distribución TeX.
"""
from io import BytesIO
from threading import Lock

from matplotlib.mathtext import MathTextParser
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as Trazado
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    Flowable, KeepTogether, LongTable, PageBreak, Paragraph,
    SimpleDocTemplate, Spacer, TableStyle,
)

from entrada_datos import convertir_numero
from formato_latex import ecuacion_latex
from modulos.metodos_iterativos import resolver_iterativos
from modulos.presentacion_iterativos import numero, vector, procedimiento_iteracion

BLOQUEO_PDF = Lock()
AZUL = colors.HexColor("#173D66")
TINTA = colors.HexColor("#15283F")
GRIS = colors.HexColor("#63758A")
FONDO = colors.HexColor("#EDF3F9")


class Formula(Flowable):
    """Dibuja una fórmula en vectores, con subíndices y fracciones reales."""

    def __init__(self, latex, tamano=12):
        super().__init__()
        self.expresion = MathTextParser("path").parse(
            "$" + latex + "$", dpi=72, prop=FontProperties(size=tamano)
        )
        self.ancho = float(self.expresion.width) + 2
        self.alto = float(self.expresion.height) + 9
        self.escala = 1

    def wrap(self, disponible, altura):
        self.escala = min(1, disponible / self.ancho)
        self.width = self.ancho * self.escala
        self.height = self.alto * self.escala
        return self.width, self.height

    def draw(self):
        lienzo = self.canv
        lienzo.saveState()
        lienzo.scale(self.escala, self.escala)
        lienzo.setFillColor(TINTA)
        base = float(self.expresion.depth) + 4
        for glifo in self.expresion.glyphs:
            # Matplotlib 3.11 agrega el índice del glifo como cuarto dato.
            # Las versiones anteriores entregan cinco datos y usan el carácter.
            fuente, tamano = glifo[:2]
            ox, oy = glifo[-2:]
            fuente.set_size(tamano, 72)
            if len(glifo) == 6:
                fuente.load_glyph(glifo[3])
            else:
                fuente.load_char(glifo[2])
            vertices, codigos = fuente.get_path()
            ruta = lienzo.beginPath()
            actual = (0, 0)
            for valores, codigo in Trazado(vertices, codigos).iter_segments(curves=True):
                if codigo == Trazado.MOVETO:
                    actual = tuple(valores)
                    ruta.moveTo(ox + actual[0], base + oy + actual[1])
                elif codigo == Trazado.LINETO:
                    actual = tuple(valores)
                    ruta.lineTo(ox + actual[0], base + oy + actual[1])
                elif codigo == Trazado.CURVE3:
                    cx, cy, x, y = valores
                    x0, y0 = actual
                    ruta.curveTo(
                        ox + x0 + 2*(cx-x0)/3, base+oy+y0+2*(cy-y0)/3,
                        ox + x + 2*(cx-x)/3, base+oy+y+2*(cy-y)/3,
                        ox+x, base+oy+y,
                    )
                    actual = (x, y)
                elif codigo == Trazado.CURVE4:
                    x1, y1, x2, y2, x, y = valores
                    ruta.curveTo(ox+x1, base+oy+y1, ox+x2, base+oy+y2, ox+x, base+oy+y)
                    actual = (x, y)
                elif codigo == Trazado.CLOSEPOLY:
                    ruta.close()
            lienzo.drawPath(ruta, fill=1, stroke=0)
        for x, y, ancho, alto in self.expresion.rects:
            lienzo.rect(x, base+y, ancho, alto, fill=1, stroke=0)
        lienzo.restoreState()


def crear_pdf_iterativos(entrada):
    """Recalcula la entrada y exporta los métodos seleccionados."""
    respuesta = resolver_iterativos(entrada)
    seleccion = {"sor": ("SOR",), "gauss-seidel": ("Gauss-Seidel",), "jacobi": ("Jacobi",)}
    metodos = seleccion.get(entrada.get("metodo_salida"), ("Gauss-Seidel", "Jacobi"))
    with BLOQUEO_PDF:
        return pdf_desde_resultado(respuesta, metodos)


def pdf_desde_resultado(respuesta, metodos=("Gauss-Seidel", "Jacobi")):
    """Reutiliza las mismas filas y fórmulas que presenta la calculadora."""
    memoria = BytesIO()
    n = len(respuesta["x0"])
    porcentual = respuesta["porcentual"]
    paginas = landscape(A4) if n >= 5 or porcentual and n >= 4 else A4
    documento = SimpleDocTemplate(
        memoria, pagesize=paginas, rightMargin=32, leftMargin=32,
        topMargin=34, bottomMargin=34, title=" y ".join(metodos),
        author="NexoLineal",
    )
    normal = ParagraphStyle("cuerpo", fontName="Helvetica", fontSize=11, leading=15,
                            textColor=TINTA, spaceAfter=8)
    titulo = ParagraphStyle("titulo", parent=normal, fontName="Helvetica-Bold",
                            fontSize=19, leading=24, textColor=AZUL, spaceAfter=9)
    subtitulo = ParagraphStyle("subtitulo", parent=normal, fontName="Helvetica-Bold",
                              fontSize=12, spaceBefore=10, spaceAfter=5)
    estado_estilo = ParagraphStyle("estado", parent=normal, fontName="Helvetica-Bold")
    historia = []
    estados = {
        "estancamiento": "Estancamiento numérico",
        "convergencia": "Tolerancia alcanzada",
        "maximo": "Máximo de iteraciones alcanzado",
        "no_finito": "Cálculo detenido por un valor no finito",
    }
    if porcentual:
        historia.append(Paragraph("Sistema y criterio de parada", titulo))
        for fila, b in zip(respuesta["A"], respuesta["b"]):
            historia.append(Formula(ecuacion_latex([convertir_numero(v) for v in fila], convertir_numero(b))))
        historia.append(Paragraph(
            "Orden efectivo de las ecuaciones: " + ", ".join(map(str, respuesta["orden"])) + ".", normal))
        historia.append(Paragraph(
            "La matriz " + ("es" if respuesta["diagonal"]["dominante"] else "no es")
            + " estrictamente diagonal dominante en el orden efectivo.", normal))
        historia.append(Formula(r"\varepsilon_{a,i}=100\left|\frac{x_i^{(k)}-x_i^{(k-1)}}{x_i^{(k)}}\right|\%"))
        historia.append(Paragraph(
            "La primera fila donde todos los errores porcentuales son estrictamente menores que la tolerancia "
            "se marca como Cumple. Con denominador cero, el error es indefinido y la fila queda fuera del criterio. "
            "El residuo se informa aparte.", normal))
        if respuesta["referencia"] is not None:
            historia.append(Paragraph("Solución exacta por Gauss-Jordan", subtitulo))
            historia.append(Formula(r"\mathbf{x}=" + vector(respuesta["referencia"])))
    for index, metodo in enumerate(metodos):
        r = respuesta["resultados"][metodo]
        if index:
            historia.append(PageBreak())
        historia.append(Paragraph(metodo, titulo))
        historia.append(Formula(r"\mathbf{x}\simeq " + vector(r["x"]), 12))
        historia.append(Paragraph(
            f'{estados[r["estado"]]} · {r["iteraciones"]} iteraciones', estado_estilo))
        historia.append(Formula(r"\varepsilon=" + numero(respuesta["tolerancia"])))
        for aviso in r["avisos"]:
            historia.append(Paragraph(aviso, normal))
        por_bloque = 5 if porcentual else 10
        for inicio in range(0, n, por_bloque):
            componentes = range(inicio, min(inicio + por_bloque, n))
            encabezado = [Formula("k", 10)] + [Formula(rf"x_{{{i+1}}}", 10) for i in componentes]
            if porcentual:
                encabezado += [Formula(rf"\varepsilon_{{a,{i+1}}}(\%)", 10) for i in componentes]
            encabezado += [Formula(r"\|\Delta\mathbf{x}\|_\infty", 10),
                           Formula(r"\|\Delta\mathbf{x}\|_2", 10),
                           Formula(r"\|A\mathbf{x}-\mathbf{b}\|_\infty", 10)]
            filas = [encabezado]
            marcas = []
            for fila in r["tabla"]:
                indice = str(fila["k"])
                if fila["cumple_porcentaje"]:
                    indice += "<br/>Cumple"
                    marcas.append(len(filas))
                componentes_x = [Formula(numero(fila["x"][i]), 9.2) for i in componentes]
                errores = []
                if porcentual:
                    for i in componentes:
                        error = fila["porcentajes"][i]
                        if error is not None:
                            errores.append(Formula(numero(error), 9.2))
                        else:
                            texto = "—" if not fila["k"] else "Indefinido" if fila["x"][i] == 0 else "Fuera de rango"
                            errores.append(Paragraph(texto, normal))
                metricas = [Formula(r"\mathrm{N/D}" if fila[key] is None else numero(fila[key]), 9.2)
                            for key in ("error", "error2", "residuo")]
                filas.append([Paragraph(indice, normal), *componentes_x, *errores, *metricas])
            ancho = paginas[0]-64
            ancho_k = 54 if porcentual else 28
            ancho_metrica = 65
            columnas = len(componentes) * (2 if porcentual else 1)
            ancho_x = (ancho-ancho_k-3*ancho_metrica)/columnas
            tabla = LongTable(filas, colWidths=[ancho_k]+[ancho_x]*columnas+[ancho_metrica]*3,
                              repeatRows=1, hAlign="LEFT")
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), FONDO),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFD")]),
                ("LINEBELOW", (0, 0), (-1, 0), .8, colors.HexColor("#BBD0E3")),
                ("LINEBELOW", (0, 1), (-1, -1), .25, colors.HexColor("#DBE4ED")),
                ("LEFTPADDING", (0,0), (-1,-1), 4),
                ("RIGHTPADDING", (0,0), (-1,-1), 4),
                ("TOPPADDING", (0,0), (-1,-1), 5),
                ("BOTTOMPADDING", (0,0), (-1,-1), 5),
                ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                *[("BACKGROUND", (0, fila), (-1, fila), colors.HexColor("#D9F1E1")) for fila in marcas],
            ]))
            historia.extend([Spacer(1,9), tabla, Spacer(1,12)])
        historia.append(Paragraph("Procedimiento por iteración", subtitulo))
        historia.append(Paragraph(
            "Se muestran aproximaciones con diez cifras significativas. Los cálculos usan "
            "la precisión completa almacenada. El residuo se comprueba con el sistema original.", normal))
        for fila in r["tabla"]:
            k = fila["k"]
            paso = procedimiento_iteracion(respuesta, metodo, k)
            encabezado_paso = Paragraph(
                "Vector inicial" if k == 0 else f"Iteración {k}", subtitulo)
            if k == 0:
                intro = Formula(r"\mathbf{x}^{(0)}=" + vector(fila["x"]))
            else:
                intro = Formula(paso["variables"][0])
            historia.append(KeepTogether([encabezado_paso, intro]))
            if k == 0:
                historia.append(Paragraph(
                    "En la fila inicial aún no existe un cambio entre iteraciones.", normal))
            for expresion in paso["variables"][1:] + paso["normas"] + paso["residuos"]:
                historia.append(Formula(expresion))
            historia.append(Spacer(1,7))

    def pie(lienzo, doc):
        lienzo.saveState()
        lienzo.setStrokeColor(colors.HexColor("#D8E3ED"))
        lienzo.line(32, 27, paginas[0]-32, 27)
        lienzo.setFont("Helvetica", 9)
        lienzo.setFillColor(GRIS)
        lienzo.drawString(32, 15, "NexoLineal")
        lienzo.drawRightString(paginas[0]-32, 15, str(doc.page))
        lienzo.restoreState()

    documento.build(historia, onFirstPage=pie, onLaterPages=pie)
    return memoria.getvalue()
