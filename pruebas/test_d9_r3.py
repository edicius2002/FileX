"""Controles D9 sobre las estructuras que Pandoc produce desde Markdown."""

from pruebas import test_verificacion_cobertura as documentos


TABLA = """  ---- ---------- ----------
  id   producto   cantidad
  1    FileX      2026
  2    Prueba     15
  ---- ---------- ----------
"""
FILAS = (("id", "producto", "cantidad"), ("1", "FileX", "2026"), ("2", "Prueba", "15"))
DIAPO = "## FileX 2026 {#slide-1}\n\nConfidencial -25,30.\n"
PPT = "ppt/slides/s1.xml"


def presentacion(filas=FILAS):
    paquete = documentos.ooxml("", "pptx")
    rejilla = '<a:gridCol w="10"/>' * len(filas[0])
    tabla = f"<a:tblGrid>{rejilla}</a:tblGrid>"
    for fila in filas:
        tabla += "<a:tr>" + "".join(
            f"<a:tc><a:txBody><a:p><a:r><a:t>{valor}</a:t></a:r></a:p></a:txBody></a:tc>"
            for valor in fila) + "</a:tr>"
    ns = "http://schemas.openxmlformats.org/"
    paquete[PPT] = (
        f'<sld xmlns="{ns}presentationml/2006/main" xmlns:a="{ns}drawingml/2006/main">'
        f'<cSld><spTree><graphicFrame><a:graphic><a:graphicData uri="{ns}drawingml/2006/table">'
        f'<a:tbl>{tabla}</a:tbl></a:graphicData></a:graphic></graphicFrame></spTree></cSld></sld>')
    return paquete


def diapositivas():
    word = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    yield ("docx", documentos.ooxml(""), "word/document.xml", "<body>",
           f'<bookmarkStart xmlns:w="{word}" w:id="9" w:name="slide-1"/>'
           f'<p xmlns:w="{word}"><pPr><pStyle w:val="Heading2"/></pPr>'
           '<r><t>FileX 2026</t></r></p><p><r><t>Confidencial -25,30.</t></r></p>'
           f'<bookmarkEnd xmlns:w="{word}" w:id="9"/>')
    yield ("odt", documentos.odf(""), "content.xml", "<o:text>",
           '<t:h t:outline-level="2"><t:bookmark-start t:name="slide-1"/>FileX 2026'
           '<t:bookmark-end t:name="slide-1"/></t:h><t:p>Confidencial -25,30.</t:p>')
    yield ("epub", documentos.epub(""), "OEBPS/cap.xhtml", "<body>",
           '<section id="section"><h1/><section id="slide-1"><h2>FileX 2026</h2>'
           '<p>Confidencial -25,30.</p></section></section>')


class DocumentosD9(documentos.Cobertura):
    paquete = documentos.Documentos.paquete

    def tabla(self, partes, estado="aviso", md=TABLA):
        self.comprobar(self.guardar("tabla.md", md), self.paquete("pptx", partes),
                       estado, None if estado == "ok" else "D9")

    def test_tabla_completa_con_signos_y_espacios_internos(self):
        self.tabla(presentacion(), "ok")
        md = TABLA.replace("FileX      2026", "Dos kg     -25,30")
        partes = presentacion((FILAS[0], ("1", "Dos kg", "-25,30"), FILAS[2]))
        self.tabla(partes, "ok", md)
        for cambio in (md.replace("-25", "25"),
                       md.replace("Dos kg ", "Doskg  "), md.replace("25,30", "2530")):
            self.tabla(partes, md=cambio)

    def test_concatenar_texto_no_demuestra_orden_ni_dimensiones(self):
        for filas in (FILAS[::-1], tuple(zip(*FILAS)), FILAS[:-1], FILAS + (("", "", ""),),
                      (FILAS[0], ("1", "FileX2", "026"), FILAS[2]),
                      (FILAS[0], ("1", "FileX2026"), FILAS[2]),
                      tuple(fila + ("",) for fila in FILAS)):
            with self.subTest(filas=filas):
                self.tabla(presentacion(filas))
        self.tabla(documentos.ooxml("".join(map("".join, FILAS)), "pptx"))

    def test_rechaza_combinaciones_rejilla_incorrecta_y_texto_adicional(self):
        for antes, despues in [
            *(("<a:tc>", f'<a:tc {atributo}>') for atributo in
              ('gridSpan="2"', 'rowSpan="2"', 'hMerge="1"', 'vMerge="1"')),
            ('<a:gridCol w="10"/>', ''), ('</spTree>', '<a:t>Nota</a:t></spTree>'),
            ('</a:graphicData>', '<a:tbl/></a:graphicData>'),
            ('<a:r>', '<a:br/><a:r>'), ('<sld ', '<sld show="0" '),
        ]:
            with self.subTest(cambio=despues):
                partes = presentacion()
                partes[PPT] = partes[PPT].replace(antes, despues, 1)
                self.tabla(partes)

    def test_una_segunda_diapositiva_incluso_vacia_impide_el_cotejo(self):
        partes = presentacion()
        principal = "ppt/presentation.xml"
        relaciones = "ppt/_rels/presentation.xml.rels"
        partes[principal] = partes[principal].replace("</sldIdLst>", '<sldId r:id="r1"/></sldIdLst>')
        enlace = partes[relaciones].split("<Relationship ")[1].split("/>")[0]
        partes[relaciones] = partes[relaciones].replace(
            "</Relationships>", '<Relationship ' + enlace.replace("r0", "r1").replace("s1", "s2")
            + "/></Relationships>")
        partes["ppt/slides/s2.xml"] = documentos.ooxml("", "pptx")[PPT]
        self.tabla(partes)

    def test_separadores_solo_en_una_tabla_simple_completa(self):
        for md in (TABLA.replace("  1", "\n  1"), TABLA.replace("FileX", "     "),
                   TABLA.replace("---- ", "---  ", 1), TABLA.replace("    FileX", "   F ileX"),
                   "Texto\n" + TABLA, TABLA + "\nNota", TABLA.replace("  ", "    ", 1),
                   "\n".join("    " + linea for linea in TABLA.splitlines())):
            with self.subTest(md=md):
                self.tabla(presentacion(), md=md)
        self.comprobar(self.guardar("literal.txt", TABLA),
                       self.paquete("pptx", presentacion()), "aviso", "D9")

    def test_identificador_requiere_encabezado_ancla_y_parrafo(self):
        entrada = self.guardar("diapo.md", DIAPO)
        for formato, partes, nombre, inicio, cuerpo in diapositivas():
            with self.subTest(formato=formato):
                fin = "</" + inicio[1:]
                prefijo, resto = partes[nombre].split(inicio)
                sufijo = resto.split(fin)[1]
                otro_nivel = (cuerpo.replace("Heading2", "Heading3").replace("h2>", "h3>")
                              .replace('outline-level="2"', 'outline-level="3"'))
                ancla_rota = (cuerpo.replace('w:id="9"', 'w:id="10"', 1)
                              .replace('t:name="slide-1"', 't:name="slide-3"', 1)
                              .replace('id="section"', 'id="slide-1"'))
                for cambio in (cuerpo, cuerpo.replace("slide-1", "slide-2"),
                               cuerpo.replace("FileX 2026", "FileX 202"),
                               cuerpo.replace("-25", "25"), otro_nivel, ancla_rota,
                               cuerpo.replace("2026", "202").replace("Confidencial", "6Confidencial"),
                               cuerpo.replace("slide-1", "")):
                    partes[nombre] = prefijo + inicio + cambio + fin + sufijo
                    salida = self.paquete(formato, partes)
                    if cambio == cuerpo:
                        self.comprobar(entrada, salida)
                        for md in (DIAPO[3:], DIAPO.replace("## ", "    "), DIAPO + "{#slide-1}"):
                            self.comprobar(self.guardar("literal.md", md), salida, "aviso", "D9")
                        enlace = self.guardar("enlace.md", DIAPO + "\n[volver](#slide-1)")
                        self.comprobar(enlace, salida, "ok_parcial", "D9")
                    else:
                        self.comprobar(entrada, salida, "aviso", "D9")

    def test_no_acepta_texto_sin_ancla_ni_encabezado(self):
        salida = self.paquete("docx", documentos.ooxml("FileX 2026Confidencial -25,30."))
        self.comprobar(self.guardar("entrada.md", DIAPO), salida, "aviso", "D9")

    def test_no_oculta_titulo_repetido_ni_autor_anadido(self):
        html = self.guardar("entrada.html", "<head><title>salida</title></head><body>Dato</body>")
        repetido = documentos.epub("salidaDato")
        cap = "OEBPS/cap.xhtml"
        repetido[cap] = repetido[cap].replace(
            "<body>", '<body><section><h1 class="title">salida</h1></section>')
        self.comprobar(html, self.paquete("epub", repetido), "aviso", "D9")
        entrada = self.paquete("epub", documentos.epub("Dato"))
        salida = self.paquete("docx", documentos.ooxml("salidaUnknownDato"))
        self.comprobar(entrada, salida, "aviso", "D9")
