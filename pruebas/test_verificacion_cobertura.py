"""Pares de salida válida y degradada para el contrato, solo biblioteca estándar."""

import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from unittest import TestCase
import zipfile

from filex import contrato, verificador as v


def dib(ancho=2, alto=2, bits=24, comp=0, imagen=0, colores=0):
    return struct.pack("<IiiHHIIiiII", 40, ancho, alto, 1, bits, comp, imagen,
                       0, 0, colores, 0)


def bmp(ancho=2, rle=None):
    if rle is None:
        datos = dib(ancho=ancho)
        pixeles = bytes((ancho * 3 + 3) // 4 * 4 * 2)
    else:
        datos = dib(bits=8, comp=1, imagen=len(rle), colores=2) + bytes(8)
        pixeles = rle
    inicio = len(datos) + 14
    return struct.pack("<2sI4xI", b"BM", inicio + len(pixeles), inicio) + datos + pixeles


def ico(ancho=2, mascara=0, canal=255):
    datos = dib(alto=4, bits=32, imagen=16) + bytes([0, 0, 0, canal]) * 4
    datos += bytes([mascara]) + bytes(7)
    return struct.pack("<3H4B2H2I", 0, 1, 1, ancho, 2, 0, 0, 1, 32, len(datos), 22) + datos


def gif(transparente=False):
    # Cuatro píxeles de índice 0, con código de reinicio antes de cada píxel.
    codigos = [4, 0] * 4 + [5]
    lzw = sum(c << (3 * i) for i, c in enumerate(codigos)).to_bytes(4, "little")
    return (b"GIF89a\x02\0\x02\0\x80\0\0" + bytes(6) +
            b"!\xf9\x04" + bytes([int(transparente)]) + bytes(4) +
            b",\0\0\0\0\x02\0\x02\0\0\x02\x04" + lzw + b"\0;")


class Cobertura(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))

    def guardar(self, nombre, datos):
        ruta = self.base / nombre
        ruta.write_bytes(datos if isinstance(datos, bytes) else datos.encode("utf8"))
        return str(ruta)

    def comprobar(self, entrada, salida, estado="ok", regla=None, **pedido):
        informe = contrato.verificar(salida, entrada, pedido, {"antes": {}, "despues": {}})
        self.assertEqual(informe["veredicto"], estado, informe["hallazgos"])
        if regla:
            self.assertIn(regla, {h["regla"] for h in informe["hallazgos"]})
        if estado == "ok":
            self.assertTrue(all(informe["cobertura"].values()))
        self.assertNotIn("Confidencial", json.dumps(informe))
        return informe


class Avisos(TestCase):
    def test_ico_solo_admite_el_ajuste_proporcional_declarado(self):
        origen = dict(categoria="imagen", firma="png", ancho=1240, alto=1754)
        salida = dict(categoria="imagen", firma="ico", ancho=181, alto=256)
        pedido = dict(destino="ico", params={"limite_ico": 256})
        def evaluar(destino, solicitud):
            return [(h["regla"], h["severidad"])
                    for h in v.punto4_pedido(destino, origen, solicitud)]
        self.assertEqual(evaluar(salida, pedido), [("I1", "aviso")])
        self.assertIn(("I1/V7", "fallo"), evaluar(salida, {"destino": "ico"}))
        self.assertIn(("I1", "fallo"), evaluar(dict(salida, ancho=182), pedido))
        self.assertIn(("I1", "fallo"), evaluar(dict(salida, ancho=90, alto=128), pedido))
        self.assertIn(("I1/V7", "fallo"), evaluar(dict(salida, firma="png"),
                                                   dict(pedido, destino="png")))
        pedido["params"]["alto"] = 128
        self.assertIn(("I1", "fallo"), evaluar(salida, pedido))
        self.assertEqual(evaluar(dict(salida, ancho=90, alto=128), pedido), [])

    def test_gif_a_ico_exige_todos_los_cuadros_del_tamano_correcto(self):
        origen = dict(categoria="imagen", firma="gif", ancho=320, alto=180, n_imagenes=4)
        salida = dict(categoria="desconocida", firma="ico", n_imagenes=4,
                      tamano_comun_ico=(256, 144))
        pedido = dict(destino="ico", params={"limite_ico": 256})
        avisos = v.punto4_pedido(salida, origen, pedido)
        self.assertEqual([h["severidad"] for h in avisos], ["aviso", "aviso"])
        for cambio in (dict(n_imagenes=3), dict(tamano_comun_ico=None),
                       dict(tamano_comun_ico=(256, 145))):
            with self.subTest(cambio=cambio):
                hallazgos = v.punto4_pedido(dict(salida, **cambio), origen, pedido)
                self.assertIn("fallo", {h["severidad"] for h in hallazgos})

    def test_p1_distingue_paginas_contadas_comprimidas_y_ausentes(self):
        sonda = dict(categoria="pdf", n_paginas=1)
        self.assertEqual(v.punto3_propiedades(sonda, None, {}), [])
        for comprimido, severidad in ((True, "aviso"), (False, "fallo")):
            sonda.update(n_paginas=0, objetos_en_flujo_comprimido=comprimido)
            h, = v.punto3_propiedades(sonda, None, {})
            self.assertEqual((h["regla"], h["severidad"]), ("P1", severidad))

    def test_a6_flac_con_mas_bits_que_el_origen_mantiene_el_aviso(self):
        entrada = dict(categoria="av", pistas=[dict(tipo="audio", codec="pcm_s16le", profundidad_bits=16)])
        pista = dict(tipo="audio", codec="flac", profundidad_bits=16)
        salida = dict(categoria="av", pistas=[pista])
        pedido = {"destino": "flac"}
        self.assertEqual(v.punto4_pedido(salida, entrada, pedido), [])
        pista["profundidad_bits"] = 24
        h, = v.punto4_pedido(salida, entrada, pedido)
        self.assertEqual((h["regla"], h["severidad"]), ("A6", "aviso"))

    def test_a6_no_confunde_video_ni_profundidad_de_contenedor_con_pcm(self):
        def audio(codec, bits):
            return dict(tipo="audio", codec=codec, profundidad_bits=bits)

        video = dict(tipo="video", codec="avc1", profundidad_bits=8)
        salida = dict(categoria="av", pistas=[audio("flac", 24)])
        for codec, bits in (("mp4a", 16), ("aac", 16), ("A_OPUS", 16), ("flac", 24),
                            ("flac", None), ("flac", "0"), ("flac", "N/A")):
            with self.subTest(codec=codec, bits=bits):
                entrada = dict(categoria="av", pistas=[video, audio(codec, bits), audio("flac", 16)])
                hs = v.punto4_pedido(salida, entrada, {"destino": "flac"})
                self.assertFalse(any(h["regla"] == "A6" for h in hs))


class Imagenes(Cobertura):
    # Imagen negra 2x2 con alfa 125, en PNG RGBA, WebP ALPH y WebP sin pérdida.
    png = bytes.fromhex(
        "89504e470d0a1a0a0000000d494844520000000200000002080600000072b60d24"
        "0000001549444154789c63646060a865606060600211200c00070c008180f7d21b"
        "0000000049454e44ae426082")
    webp = bytes.fromhex(
        "524946464400000057454250565038580a00000010000000010000010000414c5048"
        "05000000007d7d7d7d0056503820180000003001009d012a0200020001402625a400037000fefd366800")
    vp8l = bytes.fromhex("524946461a000000574542505650384c0e0000002f01400010071011ed0b4444ff03")

    def test_png_webp_exige_transparencia_efectiva(self):
        entrada = self.guardar("a.png", self.png)
        for datos in (self.webp, self.vp8l):
            with self.subTest(datos=datos):
                r = self.comprobar(entrada, self.guardar("b.webp", datos))
                self.assertEqual(r["n_procesos"], 0)
        sin_alfa = bytes.fromhex("524946462400000057454250") + self.webp[44:]
        for datos in (sin_alfa, self.webp.replace(b"}" * 4, b"\xff" * 4)):
            with self.subTest(datos=datos):
                r = self.comprobar(entrada, self.guardar("b.webp", datos), "fallo", "I2")
                self.assertTrue(r["cobertura"]["4_alfa"])

    def test_png_webp_no_presume_alfa_por_cabeceras(self):
        entrada = self.guardar("a.png", self.png)
        # VP8L con alpha_is_used pero píxeles opacos.
        opaco = self.vp8l.replace(b"\xed\x0b", b"\xfd\x0f")
        self.comprobar(entrada, self.guardar("b.webp", opaco), "fallo", "I2")
        # VP8L truncado con longitudes RIFF y de bloque ajustadas.
        corto = bytearray(self.vp8l[:-4])
        corto[4] -= 4
        corto[16] -= 4
        for datos in (self.webp[:-1], bytes(corto), self.webp[:38] + b"\x02" + self.webp[39:],
                      self.webp[:34] + b"\x04" + self.webp[35:]):
            with self.subTest(datos=datos):
                salida = self.guardar("b.webp", datos)
                r = self.comprobar(entrada, salida, "ok_parcial", "I2")
                self.assertFalse(r["cobertura"]["4_alfa"])
                self.assertFalse(v.verificar(salida, entrada=entrada, censo={}, alfa=True)
                                 ["cobertura"]["4_alfa"])

    def test_png_webp_limita_idat_y_lienzo_interno(self):
        import zlib

        # El IDAT arroja más bytes que las dos filas declaradas.
        comprimido = zlib.compress(bytes(100000))
        bloque = b"IDAT" + comprimido
        png = (self.png[:33] + struct.pack(">I", len(comprimido)) + bloque
               + struct.pack(">I", zlib.crc32(bloque)) + self.png[-12:])
        r = self.comprobar(self.guardar("a.png", png), self.guardar("b.webp", self.webp),
                           "ok_parcial")
        self.assertFalse(r["cobertura"]["4_alfa"])
        # El lienzo VP8X es 2x2 pero el VP8L declara 300x300.
        grande = struct.pack("<I", 299 | (299 << 14) | 1 << 28)
        datos = self.webp[8:30] + self.vp8l[12:21] + grande + self.vp8l[25:]
        webp = b"RIFF" + struct.pack("<I", len(datos)) + datos
        r = self.comprobar(self.guardar("a.png", self.png), self.guardar("b.webp", webp),
                           "ok_parcial")
        self.assertFalse(r["cobertura"]["4_alfa"])

    def test_png_webp_mantiene_alfa_explicito_e_inyectado(self):
        import zlib

        def bloque(tipo, datos):
            return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))

        cab = struct.pack(">IIBBBBB", 257, 257, 8, 6, 0, 0, 0)
        datos = (self.png[:8] + bloque(b"IHDR", cab)
                 + bloque(b"IDAT", zlib.compress(bytes(257 * (257 * 4 + 1)))) + self.png[-12:])
        entrada = self.guardar("a.png", datos)
        salida = self.guardar("b.webp", self.webp.replace(b"}" * 4, b"\xff" * 4))
        pedido = {"destino": "webp", "params": {"ancho": 2, "alto": 2}}
        for opciones, esperado in (({}, "ok_parcial"), ({"alfa": True}, "fallo"),
                                  ({"sonda_ent": v.sondear(entrada, alfa=True)}, "fallo")):
            with self.subTest(opciones=opciones):
                r = v.verificar(salida, pedido, entrada, censo={}, **opciones)
                self.assertEqual(r["veredicto"], esperado, r["hallazgos"])
                self.assertEqual(r["cobertura"]["4_alfa"], esperado == "fallo")

    def test_geometria_bmp_y_redimensionado(self):
        entrada = self.guardar("a.gif", gif())
        self.comprobar(entrada, self.guardar("b.bmp", bmp()))
        salida = self.guardar("b.bmp", bmp(3))
        self.comprobar(entrada, salida, "fallo", "I1/V7")
        self.comprobar(entrada, salida, ancho=3, alto=2)
        self.comprobar(entrada, self.guardar("b.bmp", bmp()[:-1]), "fallo", "G2")

    def test_bmp_rle8_fuera_del_lienzo_o_sin_terminador(self):
        entrada = self.guardar("a.gif", gif())
        valido = b"\x02\x01\0\0" * 2 + b"\0\x01"
        self.comprobar(entrada, self.guardar("b.bmp", bmp(rle=valido)))
        for malo in (b"\x03" + valido[1:], valido[:-2], b"\0\x01"):
            with self.subTest(malo=malo):
                self.comprobar(entrada, self.guardar("b.bmp", bmp(rle=malo)), "fallo", "G2")

    def test_icono_exige_dib_congruente_y_mascara_completa(self):
        entrada = self.guardar("a.bmp", bmp())
        self.comprobar(entrada, self.guardar("b.ico", ico()))
        for malo in (ico(3), ico()[:-1], ico()[:14] + struct.pack("<I", 56) + ico()[18:]):
            self.comprobar(entrada, self.guardar("b.ico", malo), "fallo", "G2")

    def test_icono_transparente_no_equivale_a_mascara_opaca(self):
        salida = self.guardar("b.bmp", bmp())
        self.comprobar(self.guardar("a.ico", ico(mascara=1)), salida)  # bit de relleno
        for a in (ico(mascara=128), ico(canal=120)):
            self.comprobar(self.guardar("a.ico", a), salida, "fallo", "I2")

    def test_ico_multiple_no_oculta_ancho_truncado_en_otra_entrada(self):
        entrada = self.guardar("a.bmp", bmp())

        def dos(ancho):
            uno = ico()[22:]
            otro = dib(ancho=ancho, alto=4, bits=32) + bytes(8 * ancho + 8 * ((ancho + 31) // 32))
            return (struct.pack("<3H", 0, 1, 2) +
                    struct.pack("<4B2H2I", 2, 2, 0, 0, 1, 32, len(uno), 38) +
                    struct.pack("<4B2H2I", ancho % 256, 2, 0, 0, 1, 32, len(otro), 38 + len(uno)) +
                    uno + otro)

        for ancho in (64, 256):
            self.comprobar(entrada, self.guardar("b.ico", dos(ancho)), "ok_parcial")
        for malo in (dos(320), dos(64)[:-1], dos(64)[:35]):
            self.comprobar(entrada, self.guardar("b.ico", malo), "fallo", "G2")

    def test_ico_multiple_con_png_y_dib_contrasta_cada_entrada(self):
        import zlib

        def bloque(tipo, datos):
            return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))

        png = (b"\x89PNG\r\n\x1a\n" + bloque(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
               + bloque(b"IDAT", zlib.compress(bytes(5))) + bloque(b"IEND", b""))
        imagen = ico()[22:]
        directorio = (struct.pack("<3H", 0, 1, 2)
                      + struct.pack("<4B2H2I", 2, 2, 0, 0, 1, 32, len(imagen), 38)
                      + struct.pack("<4B2H2I", 1, 1, 0, 0, 1, 32, len(png), 38 + len(imagen)))
        entrada = self.guardar("a.bmp", bmp())
        self.comprobar(entrada, self.guardar("b.ico", directorio + imagen + png), "ok_parcial")
        malo = directorio[:22] + b"\x02" + directorio[23:] + imagen + png
        self.comprobar(entrada, self.guardar("b.ico", malo), "fallo", "G2")

    def test_gif_opaco_declarado_y_control_ambiguo(self):
        salida = self.guardar("b.bmp", bmp())
        self.comprobar(self.guardar("a.gif", gif()), salida)
        for a in (gif(True), gif()[:-1], gif()[:6] + b"\x03" + gif()[7:]):
            entrada = self.guardar("a.gif", a)
            info = v.sondear_en_proceso(entrada)
            self.assertNotIn("alfa_no_trivial", info)
        entrada = self.guardar("a.gif", gif(True))
        informe = self.comprobar(entrada, salida, "ok_parcial")
        self.assertFalse(informe["cobertura"]["4_alfa"])
        self.assertEqual(v.verificar(salida, entrada=entrada, censo={}, alfa=True)["veredicto"],
                         "fallo")


def odf(texto, tipo="text"):
    subtipo = "text" if tipo == "text" else "presentation"
    return {
        "mimetype": "application/vnd.oasis.opendocument." + subtipo,
        "META-INF/manifest.xml": (
            '<m:manifest xmlns:m="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0">'
            '<m:file-entry m:full-path="content.xml" m:media-type="text/xml"/></m:manifest>'),
        "content.xml": (
            '<o:document-content xmlns:o="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
            'xmlns:t="urn:oasis:names:tc:opendocument:xmlns:text:1.0">'
            f'<o:body><o:{tipo}><t:p>{texto}</t:p></o:{tipo}></o:body></o:document-content>'),
    }


def epub(texto):
    return {
        "mimetype": "application/epub+zip",
        "META-INF/container.xml": (
            '<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
            '<rootfiles><rootfile full-path="OEBPS/libro.opf"/></rootfiles></container>'),
        "OEBPS/libro.opf": (
            '<package xmlns="http://www.idpf.org/2007/opf"><manifest>'
            '<item id="cap" href="cap.xhtml" media-type="application/xhtml+xml"/>'
            '</manifest><spine><itemref idref="cap"/></spine></package>'),
        "OEBPS/cap.xhtml": (
            f'<html xmlns="http://www.w3.org/1999/xhtml"><body><p>{texto}</p></body></html>'),
    }


def ooxml(texto, formato="docx"):
    ns = "http://schemas.openxmlformats.org/"
    rel = ns + "officeDocument/2006/relationships"

    def relaciones(*pares):
        return (f'<Relationships xmlns="{ns}package/2006/relationships">' +
                "".join(f'<Relationship Id="r{i}" Type="{rel}/{tipo}" Target="{ruta}"/>'
                        for i, (tipo, ruta) in enumerate(pares)) + "</Relationships>")

    archivo, familia, tipo = {
        "docx": ("word/document.xml", "wordprocessingml", "document"),
        "pptx": ("ppt/presentation.xml", "presentationml", "presentation"),
        "xlsx": ("xl/workbook.xml", "spreadsheetml", "sheet"),
    }[formato]
    ns_doc = ns + familia + "/2006/main"
    paquete = {
        "[Content_Types].xml": (
            f'<Types xmlns="{ns}package/2006/content-types"><Override PartName="/{archivo}" '
            f'ContentType="application/vnd.openxmlformats-officedocument.{familia}.{tipo}.main+xml"/>'
            '</Types>'),
        "_rels/.rels": relaciones(("officeDocument", archivo)),
    }
    if formato == "docx":
        paquete[archivo] = (f'<document xmlns="{ns_doc}"><body><p><r><t>{texto}</t></r></p>'
                            '</body></document>')
    elif formato == "pptx":
        paquete[archivo] = (f'<presentation xmlns="{ns_doc}" xmlns:r="{rel}"><sldIdLst>'
                            '<sldId r:id="r0"/></sldIdLst></presentation>')
        paquete["ppt/_rels/presentation.xml.rels"] = relaciones(("slide", "slides/s1.xml"))
        paquete["ppt/slides/s1.xml"] = (
            f'<sld xmlns="{ns_doc}"><cSld><t xmlns="{ns}drawingml/2006/main">{texto}</t>'
            '</cSld></sld>')
    else:
        paquete[archivo] = (f'<workbook xmlns="{ns_doc}" xmlns:r="{rel}"><sheets>'
                            '<sheet r:id="r0"/></sheets></workbook>')
        paquete["xl/_rels/workbook.xml.rels"] = relaciones(
            ("worksheet", "worksheets/s1.xml"), ("sharedStrings", "sharedStrings.xml"))
        paquete["xl/sharedStrings.xml"] = f'<sst xmlns="{ns_doc}"><si><t>dato</t></si></sst>'
        paquete["xl/worksheets/s1.xml"] = (
            f'<worksheet xmlns="{ns_doc}"><sheetData><row><c r="A1" t="s"><v>0</v></c>'
            f'<c r="B1" t="inlineStr"><is><t>{texto}</t></is></c></row></sheetData></worksheet>')
    return paquete


class Documentos(Cobertura):
    def paquete(self, formato, partes):
        salida = self.base / ("salida." + formato)
        with zipfile.ZipFile(salida, "w") as z:
            for nombre, datos in partes.items():
                z.writestr(nombre, datos)
        return str(salida)

    def docx_con_cuerpo(self, cuerpo):
        partes = ooxml("")
        ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        partes["word/document.xml"] = (
            f'<w:document xmlns:w="{ns}"><w:body>{cuerpo}</w:body></w:document>')
        return self.paquete("docx", partes)

    def test_pdf_alerta_si_un_salto_explicito_del_docx_no_cabe(self):
        from pruebas.test_pdf_comprimido import CATALOGO, PAGINAS, PAGINA, documento
        entrada = self.docx_con_cuerpo(
            '<w:p><w:r><w:t>Confidencial</w:t></w:r></w:p>'
            '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
            '<w:p><w:r><w:t>Dos</w:t></w:r></w:p>')
        # The CalRGB white point in D1 uses decimals without a leading zero.
        color = b"<</WhitePoint[.95046 1 1.08906]>>"
        una = self.guardar("una.pdf", documento(CATALOGO, PAGINAS, PAGINA, color))
        informe = self.comprobar(entrada, una, "aviso", "P1")
        aviso, = (h for h in informe["hallazgos"] if h["regla"] == "P1")
        self.assertEqual((aviso["punto"], aviso["esperado"], aviso["obtenido"]), (4, 2, 1))
        self.assertIn("salto", aviso["mensaje"])
        dos = b"<</Type/Pages/Count 2/Kids[3 0 R 4 0 R]>>"
        correcto = self.guardar("dos.pdf", documento(CATALOGO, dos, PAGINA, PAGINA, color))
        self.comprobar(entrada, correcto)

    def test_pdf_sin_arbol_validado_no_prueba_que_falten_paginas(self):
        from pruebas.test_pdf_comprimido import CATALOGO, PAGINAS, PAGINA, documento
        entrada = self.docx_con_cuerpo(
            '<w:p><w:r><w:t>Uno</w:t><w:br w:type="page"/><w:t>Dos</w:t></w:r></w:p>')
        for datos, estado in ((b"%PDF-1.7\n/Type /Page\n", "ok_parcial"),
                              (documento(CATALOGO, PAGINAS, PAGINA, cortar=True), "aviso")):
            with self.subTest(estado=estado):
                salida = self.guardar("dudoso.pdf", datos)
                informe = self.comprobar(entrada, salida, estado, "P1")
                self.assertFalse(informe["cobertura"]["4_pedido"])
                hallazgo, = (h for h in informe["hallazgos"] if h["punto"] == 4)
                self.assertEqual(hallazgo["severidad"], "informativo")
                self.assertIsNone(hallazgo["obtenido"])

    def test_pdf_cota_minima_no_duplica_saltos_ni_exige_un_total_exacto(self):
        from pruebas.test_pdf_comprimido import CATALOGO, PAGINA, documento
        entrada = self.docx_con_cuerpo(
            '<w:p><w:r><w:t>Uno</w:t><w:br w:type="page"/></w:r></w:p>'
            '<w:p><w:pPr><w:pageBreakBefore/></w:pPr><w:r><w:t>Dos</w:t></w:r></w:p>'
            '<w:p><w:pPr><w:pageBreakBefore w:val="off"/></w:pPr><w:r><w:t>Dos</w:t></w:r></w:p>'
            '<w:p><w:pPr><w:pageBreakBefore w:val="1"/></w:pPr><w:r><w:t>Tres</w:t></w:r></w:p>')
        dos = b"<</Type/Pages/Count 2/Kids[3 0 R 4 0 R]>>"
        corto = self.guardar("dos.pdf", documento(CATALOGO, dos, PAGINA, PAGINA))
        informe = self.comprobar(entrada, corto, "aviso", "P1")
        aviso, = (h for h in informe["hallazgos"] if h["regla"] == "P1")
        self.assertEqual((aviso["esperado"], aviso["obtenido"]), (3, 2))
        cuatro = b"<</Type/Pages/Count 4/Kids[3 0 R 4 0 R 5 0 R 6 0 R]>>"
        largo = self.guardar("cuatro.pdf", documento(CATALOGO, cuatro, *[PAGINA] * 4))
        self.comprobar(entrada, largo)

    def test_docx_sigue_enlaces_y_controles_estaticos_en_orden(self):
        from pruebas.test_pdf_comprimido import CATALOGO, PAGINAS, PAGINA, documento
        salida = self.guardar("una.pdf", documento(CATALOGO, PAGINAS, PAGINA))
        entrada = self.docx_con_cuerpo(
            '<w:sdt><w:sdtPr><w:alias w:val="Inicio"/></w:sdtPr><w:sdtContent>'
            '<w:p><w:hyperlink w:anchor="uno"><w:r><w:t>Uno</w:t><w:br w:type="page"/>'
            '</w:r></w:hyperlink><w:r><w:t>Dos</w:t></w:r></w:p></w:sdtContent></w:sdt>'
            '<w:p><w:sdt><w:sdtPr><w:text/></w:sdtPr><w:sdtContent>'
            '<w:r><w:br w:type="page"/><w:t>Tres</w:t></w:r></w:sdtContent></w:sdt></w:p>')
        informe = self.comprobar(entrada, salida, "aviso", "P1")
        aviso, = (h for h in informe["hallazgos"] if h["regla"] == "P1")
        self.assertEqual((aviso["esperado"], aviso["obtenido"]), (3, 1))

    def test_docx_sin_saltos_trazables_deja_cobertura_parcial(self):
        from pruebas.test_pdf_comprimido import CATALOGO, PAGINAS, PAGINA, documento
        salida = self.guardar("una.pdf", documento(CATALOGO, PAGINAS, PAGINA))
        salto = '<w:br w:type="page"/>'
        parrafo = '<w:p><w:r><w:t>Confidencial</w:t></w:r></w:p>'
        for contenido in (
            parrafo,
            '<w:p><w:r>' + salto + '</w:r></w:p>' + parrafo,
            parrafo + '<w:p><w:r>' + salto + '</w:r></w:p>',
            parrafo + '<w:p><w:r><w:br/><w:lastRenderedPageBreak/></w:r></w:p>' + parrafo,
            parrafo + '<w:p><w:del><w:r>' + salto + '</w:r></w:del></w:p>' + parrafo,
            parrafo + '<w:p><w:r><w:rPr><w:vanish/></w:rPr>' + salto + '</w:r></w:p>' + parrafo,
            parrafo + '<w:p><w:sdt><w:sdtPr><w:dataBinding/></w:sdtPr><w:sdtContent>'
            '<w:r>' + salto + '</w:r></w:sdtContent></w:sdt></w:p>' + parrafo,
            parrafo + '<w:p><w:sdt><w:sdtPr><w:showingPlcHdr/></w:sdtPr><w:sdtContent>'
            '<w:r>' + salto + '</w:r></w:sdtContent></w:sdt></w:p>' + parrafo,
            parrafo + '<w:p><w:hyperlink><w:r><w:rPr><w:vanish/></w:rPr>' + salto
            + '</w:r></w:hyperlink></w:p>' + parrafo,
            parrafo + '<w:p><w:r><w:fldChar w:fldCharType="begin"/>' + salto
            + '<w:fldChar w:fldCharType="end"/></w:r></w:p>' + parrafo,
            parrafo + '<w:p>' + '<w:sdt><w:sdtContent>' * 50 + '<w:r>' + salto + '</w:r>'
            + '</w:sdtContent></w:sdt>' * 50 + '</w:p>' + parrafo,
            parrafo + '<w:p><w:r>' + salto + '</w:r></w:p>' + parrafo + ' ' * (4 << 20),
            '<w:p>',
        ):
            with self.subTest(inicio=contenido[:100], longitud=len(contenido)):
                entrada = self.docx_con_cuerpo(contenido)
                informe = self.comprobar(entrada, salida, "ok_parcial", "P1")
                self.assertFalse(informe["cobertura"]["4_pedido"])

    def test_texto_preserva_signo_decimal_acentos_y_orden(self):
        texto = "Confidencial café -25 1,20"
        entrada = self.guardar("a.md", "# " + texto)
        for formato, construir in (("epub", epub), ("docx", ooxml), ("odt", odf),
                                    ("pptx", lambda t: ooxml(t, "pptx"))):
            with self.subTest(formato=formato):
                self.comprobar(entrada, self.paquete(formato, construir(texto)))
                for malo in ("25 1,20", "-25 120", "1,20 -25"):
                    salida = self.paquete(formato, construir("Confidencial café " + malo))
                    self.comprobar(entrada, salida, "aviso", "D9")
                self.comprobar(entrada, self.paquete(formato, construir("")), "fallo", "D9")

    def test_png_cuenta_diapositivas_referenciadas_y_avisa_si_falta_una(self):
        from pruebas.test_recursos_r4 import PORTADA
        salida = self.guardar("una.png", PORTADA)
        partes = ooxml("Título", "pptx")
        partes["ppt/slides/s2.xml"] = partes["ppt/slides/s1.xml"]
        self.comprobar(self.paquete("pptx", partes), salida)
        del partes["ppt/slides/s1.xml"]
        self.comprobar(self.paquete("pptx", partes), salida, "aviso", "P1")

    def test_png_directo_explica_el_requisito_para_elegir_diapositiva(self):
        from pruebas.test_recursos_r4 import PORTADA
        partes = ooxml("Confidencial", "pptx")
        lista = "ppt/presentation.xml"
        relaciones = "ppt/_rels/presentation.xml.rels"
        partes[lista] = partes[lista].replace('</sldIdLst>', '<sldId r:id="r1"/></sldIdLst>')
        partes[relaciones] = partes[relaciones].replace(
            '</Relationships>', '<Relationship Id="r1" Target="slides/s2.xml" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"/>'
            '</Relationships>')
        partes["ppt/slides/s2.xml"] = partes["ppt/slides/s1.xml"]
        entrada = self.paquete("pptx", partes)
        salida = self.guardar("una.png", PORTADA)
        for disponible in (False, True, None):
            with self.subTest(disponible=disponible):
                pedido = {} if disponible is None else {"puede_elegir_pagina": disponible}
                informe = self.comprobar(entrada, salida, "aviso", "P1", **pedido)
                self.assertTrue(informe["cobertura"]["4_pedido"])
                aviso, = (h for h in informe["hallazgos"] if h["regla"] == "P1")
                self.assertEqual((aviso["esperado"], aviso["obtenido"]), (2, 1))
                if disponible is not True:
                    self.assertIn("Ghostscript", aviso["mensaje"])
                    self.assertIn("PDF", aviso["mensaje"])
                if disponible is False:
                    self.assertNotIn("--pagina", aviso["mensaje"])
                else:
                    self.assertIn("--pagina N", aviso["mensaje"])

    def test_presentacion_con_y_sin_texto(self):
        entrada = self.paquete("pptx", ooxml("Título", "pptx"))
        self.comprobar(entrada, self.paquete("odp", odf("Título", "presentation")))
        self.comprobar(entrada, self.paquete("odp", odf("Titulo", "presentation")), "aviso", "D9")

    def test_titulo_html_exige_estilo_metadato_y_cuerpo_integro(self):
        entrada = self.guardar("a.html", "<head><title>Libro</title></head><body>Dato -25</body>")
        for formato, construir, nombre, inicio, titulo in (
            ("docx", ooxml, "word/document.xml", "<body>",
             '<p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
             '<pPr><pStyle w:val="Title"/></pPr><r><t>Libro</t></r></p>'),
            ("odt", odf, "content.xml", "<o:text>", '<t:p t:style-name="Title">Libro</t:p>'),
            ("epub", epub, "OEBPS/cap.xhtml", "<body>",
             '<section><h1 class="title">Libro</h1></section>'),
        ):
            with self.subTest(formato=formato):
                partes = construir("Dato -25")
                xml = partes[nombre].replace(inicio, inicio + titulo)
                partes[nombre] = xml
                self.comprobar(entrada, self.paquete(formato, partes))
                for malo in (xml.replace("Libro", "Otro"), xml.replace("-25", "25"),
                             xml.replace("Dato -25", "")):
                    partes[nombre] = malo
                    self.comprobar(entrada, self.paquete(formato, partes), "aviso", "D9")
                sin_estilo = construir("LibroDato -25")
                self.comprobar(entrada, self.paquete(formato, sin_estilo), "aviso", "D9")

    def test_fecha_epub_solo_en_primer_parrafo_date_docx(self):
        fecha = "2026-12-22T17:00:00Z"
        partes = epub("Capítulo")
        meta = ('<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
                f'<dc:date>{fecha}</dc:date></metadata>')
        opf = "OEBPS/libro.opf"
        partes[opf] = partes[opf].replace("<manifest>", meta + "<manifest>")
        entrada = self.paquete("epub", partes)
        salida = ooxml("Capítulo")
        cabecera = ('<p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    f'<pPr><pStyle w:val="Date"/></pPr><r><t>{fecha}</t></r></p>')
        nombre = "word/document.xml"
        xml = salida[nombre].replace("<body>", "<body>" + cabecera)
        salida[nombre] = xml
        self.comprobar(entrada, self.paquete("docx", salida))
        for malo in (xml.replace("Date", "Normal"), xml.replace("2026", "2027"),
                     xml.replace("Capítulo", "Capitulo")):
            salida[nombre] = malo
            self.comprobar(entrada, self.paquete("docx", salida), "aviso", "D9")

    def test_referencias_rotas_xml_y_manifiesto(self):
        entrada = self.guardar("a.txt", "Título")
        for formato, construir, parte in (("docx", ooxml, "_rels/.rels"),
                                           ("epub", epub, "OEBPS/cap.xhtml"),
                                           ("odt", odf, "META-INF/manifest.xml")):
            with self.subTest(formato=formato):
                partes = construir("Título")
                self.comprobar(entrada, self.paquete(formato, partes))
                partes[parte] = "<malformado"
                self.comprobar(entrada, self.paquete(formato, partes), "fallo", "G2")
                del partes[parte]
                self.comprobar(entrada, self.paquete(formato, partes), "fallo", "G2")

    def test_csv_coteja_celdas_incluso_con_comas_y_signos(self):
        for valor, alterado in (("-25", "25"), ("1,20", "120")):
            entrada = self.guardar("a.csv", f'dato,"{valor}"\n')
            self.comprobar(entrada, self.paquete("xlsx", ooxml(valor, "xlsx")))
            salida = self.paquete("xlsx", ooxml(alterado, "xlsx"))
            self.comprobar(entrada, salida, "aviso", "D9")
            partes = ooxml(valor, "xlsx")
            del partes["xl/sharedStrings.xml"]
            self.comprobar(entrada, self.paquete("xlsx", partes), "fallo", "G2")

    def test_estructura_sola_no_demuestra_conservacion(self):
        for nombre, contenido in (("a.md", "| A | B |\n|---|---|"), ("a.csv", "a;b;c"),
                                    ("a.tex", r"\begin{document}\ref{x}\end{document}")):
            entrada = self.guardar(nombre, contenido)
            r = self.comprobar(entrada, self.paquete("docx", ooxml("texto")), "ok_parcial")
            self.assertFalse(r["cobertura"]["4_pedido"])

    def test_entradas_sencillas_conservan_texto_visible(self):
        for extension, texto in (("rtf", r"{\rtf1\ansi Hola\par FileX}"),
                                 ("tex", r"\begin{document}Hola FileX\end{document}"),
                                 ("html", "<html><body><b>Hola</b> FileX</body></html>"),
                                 ("txt", "Hola FileX")):
            with self.subTest(extension=extension):
                entrada = self.guardar("a." + extension, texto)
                self.comprobar(entrada, self.paquete("odt", odf("Hola FileX")))
                self.comprobar(entrada, self.paquete("odt", odf("Hola")), "aviso", "D9")

    def test_no_se_expanden_entidades_ni_xml_excesivo(self):
        entrada = self.guardar("a.txt", "texto")
        partes = odf("texto")
        for contenido in (b'<!DOCTYPE x [<!ENTITY x "texto">]>', b"x" * ((4 << 20) + 1)):
            partes["content.xml"] = contenido
            r = self.comprobar(entrada, self.paquete("odt", partes), "ok_parcial")
            self.assertFalse(r["cobertura"]["3_propiedades"])
