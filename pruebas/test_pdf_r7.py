"""Árboles PDF con ramas desiguales y hojas en orden distinto del físico."""
from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from filex import ocr_pdf, verificador as v
from pruebas.test_pdf_comprimido import CATALOGO, documento


def arbol():
    # Las anchuras permiten identificar hojas y comprobar el orden al rasterizar.
    return [
        CATALOGO,
        b"<</Type/Pages/Count 4/Kids[4 0 R 3 0 R]/Resources<<>>>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 104 80]>>",
        b"<</Type/Pages/Parent 2 0 R/Count 3/Kids[6 0 R 5 0 R]>>",
        b"<</Type/Page/Parent 4 0 R/MediaBox[0 0 103 80]>>",
        b"<</Type/Pages/Parent 4 0 R/Count 2/Kids[8 0 R 7 0 R]>>",
        b"<</Type/Page/Parent 6 0 R/MediaBox[0 0 102 80]>>",
        b"<</Type/Page/Parent 6 0 R/MediaBox[0 0 101 80]>>",
    ]


def clasico(*objetos):
    datos = bytearray(b"%PDF-1.5\n")
    tabla = bytearray(b"0000000000 65535 f \n")
    for numero, obj in enumerate(objetos, 1):
        tabla.extend(b"%010d 00000 n \n" % len(datos))
        datos.extend(b"%d 0 obj\n%s\nendobj\n" % (numero, obj))
    inicio = len(datos)
    n = len(objetos) + 1
    datos.extend(b"xref\n0 %d\n" % n + tabla)
    datos.extend(b"trailer\n<</Root 1 0 R/Size %d>>\nstartxref\n%d\n%%%%EOF\n" % (n, inicio))
    return bytes(datos)


def con_senuelos(*, indirecta=False):
    objetos = arbol()
    objetos[0] = rb"<</Type/Catalog/Pages 2 0 R/Nota(Una \(/Type /Page\))>>"
    objetos[1] = b"% /Type /Page\n" + objetos[1]
    objetos[7] = objetos[7][:-2] + b"/Contents 9 0 R>>"
    flujo = b"% /Type /Page /Count 99\nq Q"
    longitud = b"%d" % len(flujo)
    valor = b"10 0 R" if indirecta else longitud
    objetos.append(b"<</Length %s>>\nstream\n%s\nendstream" % (valor, flujo))
    if indirecta:
        objetos.append(longitud)
    return clasico(*objetos)


class ArbolesPDF(unittest.TestCase):
    def test_ignora_literales_comentarios_flujos_y_hojas_fuera_de_la_raiz(self):
        for datos in (clasico(*arbol()), documento(*arbol()), con_senuelos(),
                      con_senuelos(indirecta=True), clasico(*arbol(), arbol()[2])):
            with self.subTest(tamano=len(datos)):
                self.assertEqual(v._pdf(BytesIO(datos), "muestra.pdf")["n_paginas"], 4)

    def test_incoherencias_de_una_rama_interior_mantienen_aviso_p1(self):
        for formato in (clasico, documento):
            for original, cambio in ((b"Count 2", b"Count 3"), (b"4 0 R", b"2 0 R"),
                                     (b"8 0 R", b"7 0 R"), (b"8 0 R", b"6 0 R")):
                with self.subTest(formato=formato.__name__, cambio=cambio):
                    objetos = arbol()
                    objetos[5] = objetos[5].replace(original, cambio)
                    s = v._pdf(BytesIO(formato(*objetos)), "muestra.pdf")
                    self.assertEqual(s["n_paginas"], 0)
                    self.assertEqual([(h["regla"], h["severidad"])
                                      for h in v.punto3_propiedades(s, None, {})],
                                     [("P1", "aviso")])

    @unittest.skipUnless(ocr_pdf._ghostscript(), "falta Ghostscript")
    def test_ghostscript_cuenta_y_recorre_las_hojas_en_orden(self):
        for datos in (clasico(*arbol()), documento(*arbol()), con_senuelos(),
                      con_senuelos(indirecta=True)):
            with self.subTest(tamano=len(datos)), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                ruta = base / "arbol.pdf"
                ruta.write_bytes(datos)
                paginas = ocr_pdf.rasterizar(ruta, base, timeout=30, ppp=72)
                anchos = [int.from_bytes(p.read_bytes()[16:20], "big") for p in paginas]
                self.assertEqual(anchos, [101, 102, 103, 104])
                self.assertEqual(v.sondear_en_proceso(str(ruta))["n_paginas"], len(paginas))
