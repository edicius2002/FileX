"""PDF con sustituciones por /Prev, hojas mixtas y ramas fuera del árbol."""
from io import BytesIO
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from filex import ocr_pdf, verificador as v
from pruebas.test_pdf_r7 import arbol, clasico, con_senuelos


def actualizar(base, cambios, *, tamano=10):
    anterior = int(base.splitlines()[-2])
    datos = bytearray(base)
    tabla = bytearray(b"xref\n")
    for num, valor in cambios.items():
        tabla.extend(b"%d 1\n%010d 00000 n \n" % (num, len(datos)))
        datos.extend(b"%d 0 obj\n%s\nendobj\n" % (num, valor))
    pos = len(datos)
    datos.extend(tabla + b"trailer\n<</Root 1 0 R/Size %d/Prev %d>>\n" % (tamano, anterior))
    datos.extend(b"startxref\n%d\n%%%%EOF\n" % pos)
    return bytes(datos)


def segunda():
    # Retira la rama de tres hojas y sustituye una página existente.
    return actualizar(clasico(*arbol()), {
        2: b"<</Type/Pages/Count 2/Kids[9 0 R 3 0 R]/Resources<<>>>>",
        3: arbol()[2].replace(b"104", b"106"),
        9: arbol()[2].replace(b"104", b"105"),
    })


def mixto(visible, largo=3):
    # El flujo de contenido 10 guarda la longitud en el objeto comprimido 11.
    objetos = arbol() + [arbol()[2], b"<</Length 11 0 R>>\nstream\nq Q\nendstream",
                         str(largo).encode()]
    objetos[7] = objetos[7][:-2] + b"/Contents 10 0 R>>"
    datos = bytearray(b"%PDF-1.7\n")
    indice = [(0, 0, 65535)]
    cab, cuerpo = bytearray(), bytearray()
    n = 0
    for num, obj in enumerate(objetos, 1):
        if num in visible or num == 10:
            indice.append((1, len(datos), 0))
            datos.extend(b"%d 0 obj\n%s\nendobj\n" % (num, obj))
        else:
            indice.append((2, 12, n))
            cab.extend(b"%d %d " % (num, len(cuerpo)))
            cuerpo.extend(obj + b"\n")
            n += 1
    indice.append((1, len(datos), 0))
    bloque = zlib.compress(cab + cuerpo)
    datos.extend(b"12 0 obj\n<</Type/ObjStm/N %d/First %d/Filter/FlateDecode/Length %d>>"
                 b"\nstream\n%s\nendstream\nendobj\n" % (n, len(cab), len(bloque), bloque))
    inicio = len(datos)
    indice.append((1, inicio, 0))
    tabla = zlib.compress(b"".join(struct.pack(">BHH", *t) for t in indice))
    datos.extend(b"13 0 obj\n<</Type/XRef/Root 1 0 R/Size 14/W[1 2 2]"
                 b"/Filter/FlateDecode/Length %d>>\nstream\n%s\nendstream\nendobj\n"
                 b"startxref\n%d\n%%%%EOF\n" % (len(tabla), tabla, inicio))
    return bytes(datos)


def revision_comprimida(base, *, anterior=None, desfase=0, indice=b"2 2 14 1", ancho=106):
    # Reemplaza el nodo 2 y la hoja 3. La rama anterior sigue físicamente en el PDF.
    if anterior is None:
        anterior = int(base.splitlines()[-2])
    datos = bytearray(base)
    filas = []
    for num, valor in ((2, b"<</Type/Pages/Count 2/Kids[9 0 R 3 0 R]/Resources<<>>>>"),
                       (3, arbol()[2].replace(b"104", str(ancho).encode()))):
        filas.append((1, len(datos), 0))
        datos.extend(b"%d 0 obj\n%s\nendobj\n" % (num, valor))
    filas[0] = (1, filas[0][1] + desfase, 0)
    pos = len(datos)
    filas.append((1, pos, 0))
    tabla = zlib.compress(b"".join(struct.pack(">BHH", *f) for f in filas))
    datos.extend(b"14 0 obj\n<</Type/XRef/Root 1 0 R/Size 15/Prev %d/Index[%s]/W[1 2 2]"
                 b"/Filter/FlateDecode/Length %d>>\nstream\n%s\nendstream\nendobj\n"
                 b"startxref\n%d\n%%%%EOF\n" % (anterior, indice, len(tabla), tabla, pos))
    return bytes(datos)


def hibrido(base, *, desfase=0, extra=b""):
    # La nueva hoja 9 vive en ObjStm 10. La tabla clásica describe los tres
    # objetos visibles, el flujo suplementario solo la entrada comprimida.
    prev = int(base.splitlines()[-2])
    datos = bytearray(base)
    tabla = bytearray(b"xref\n")

    def objeto(n, valor):
        tabla.extend(b"%d 1\n%010d 00000 n \n" % (n, len(datos)))
        datos.extend(b"%d 0 obj\n%s\nendobj\n" % (n, valor))

    objeto(2, b"<</Type/Pages/Count 2/Kids[9 0 R 3 0 R]/Resources<<>>>>")
    bloque = zlib.compress(b"9 0 " + arbol()[2].replace(b"104", b"105"))
    objeto(10, b"<</Type/ObjStm/N 1/First 4/Filter/FlateDecode/Length %d>>"
           b"\nstream\n%s\nendstream" % (len(bloque), bloque))
    posicion = len(datos)
    filas = zlib.compress(struct.pack(">BHH", 2, 10, desfase))
    objeto(11, b"<</Type/XRef/Size 12/Index[9 1]/W[1 2 2]%s"
           b"/Filter/FlateDecode/Length %d>>\nstream\n%s\nendstream"
           % (extra, len(filas), filas))
    inicio = len(datos)
    datos.extend(tabla + b"trailer\n<</Root 1 0 R/Size 12/Prev %d/XRefStm %d>>\n"
                 % (prev, posicion))
    datos.extend(b"startxref\n%d\n%%%%EOF\n" % inicio)
    return bytes(datos)


def alternadas():
    # El mismo número de objetos inicial en las dos bases permite reutilizar
    # la actualización que añade el flujo XRef 14 y retira una rama entera.
    base = clasico(*arbol(), arbol()[2], *([b"null"] * 4))
    comprimida = revision_comprimida(base)
    yield comprimida, [104, 106]
    yield actualizar(comprimida, {2: arbol()[1]}, tamano=15), [101, 102, 103, 106]

    base = mixto({1, 9})
    clasica = actualizar(base, {
        2: b"<</Type/Pages/Count 1/Kids[3 0 R]/Resources<<>>>>",
        3: arbol()[2].replace(b"104", b"108"),
    }, tamano=14)
    yield clasica, [108]
    yield revision_comprimida(clasica, ancho=109), [104, 109]


def muestras():
    doble = hibrido(clasico(*arbol()))
    yield doble, [105, 104]
    yield actualizar(doble, {2: arbol()[1]}, tamano=12), [101, 102, 103, 104]
    yield hibrido(clasico(*arbol()), extra=b"/Root 1 0 R"), [105, 104]
    yield segunda(), [105, 106]
    yield actualizar(segunda(), {2: arbol()[1]}), [101, 102, 103, 106]
    yield mixto({1, 3, 9}), [101, 102, 103, 104]
    yield mixto({2, 5, 7, 8}), [101, 102, 103, 104]
    base = mixto({1, 9})
    yield revision_comprimida(base), [104, 106]
    yield revision_comprimida(revision_comprimida(base), ancho=107), [104, 107]


class RevisionesPDF(unittest.TestCase):
    def test_rechaza_suplemento_ambiguo_o_desfasado(self):
        base = clasico(*arbol())
        d = hibrido(base)
        for caso, datos in (
            ("posición del suplemento", d.replace(b"/XRefStm ", b"/XRefStm 1")),
            ("miembro equivocado", hibrido(base, desfase=1)),
            ("tamaño distinto", d.replace(b"/Size 12", b"/Size 13", 1)),
            ("fila duplicada", d.replace(b"/Index[9", b"/Index[2")),
            ("catálogo distinto", hibrido(base, extra=b"/Root 2 0 R")),
            ("segunda cadena", hibrido(base, extra=b"/Prev " + base.splitlines()[-2])),
            ("miembro inexistente", d.replace(b"/Index[9", b"/Index[8")),
            ("truncado", d[:-6]),
        ):
            with self.subTest(caso=caso):
                self.assertEqual(v._pdf_paginas_arbol(datos), 0)

    def test_cadenas_alternadas_descartan_ambiguedades(self):
        # Ghostscript estricto rechaza estos /Prev entre clases distintas.
        # En modo reparación llegó a recuperar cuatro hojas en lugar de una.
        for datos, _ in alternadas():
            self.assertEqual(v._pdf_paginas_arbol(datos), 0)

    def test_revisiones_hibridas_conservan_limites_y_referencias(self):
        base = hibrido(clasico(*arbol()))
        exceso = base
        for _ in range(15):
            exceso = actualizar(exceso, {2: arbol()[1]}, tamano=12)
        for caso, datos in (
            ("sin enlace", base.replace(b"/Prev ", b"/Otra ")),
            ("posición desplazada", base.replace(b"0000000009 00000 n", b"0000000010 00000 n")),
            ("generación", base.replace(b"00000 n", b"00001 n")),
            ("objeto equivocado", base.replace(b"2 1\n", b"4 1\n")),
            ("longitud reemplazada", actualizar(con_senuelos(indirecta=True), {10: b"2"}, tamano=11)),
            ("contenedor reemplazado", actualizar(base, {10: b"null"}, tamano=12)),
            ("más de 16 revisiones", exceso),
        ):
            with self.subTest(caso=caso):
                s = v._pdf(BytesIO(datos), "r.pdf")
                self.assertEqual(s["n_paginas"], 0)
                self.assertTrue(s["arbol_no_verificable"])
                self.assertEqual([(h["regla"], h["severidad"])
                                  for h in v.punto3_propiedades(s, None, {})], [("P1", "aviso")])

    def test_xref_comprimida_rechaza_referencias_obsoletas_y_limites(self):
        base = mixto({1, 9})
        segunda = revision_comprimida(base)
        exceso = base
        for _ in range(16):
            exceso = revision_comprimida(exceso)
        for datos in (revision_comprimida(base, desfase=-1),
                      revision_comprimida(segunda, anterior=int(base.splitlines()[-2])),
                      revision_comprimida(base, indice=b"2 2 3 1"),
                      revision_comprimida(base, indice=b"2 2 14 2"),
                      segunda.replace(b"Size 15", b"Size 16"), segunda[:-6], exceso):
            with self.subTest(tamano=len(datos)):
                self.assertEqual(v._pdf_paginas_arbol(datos), 0)
                self.assertTrue(v._pdf(BytesIO(datos), "r.pdf")["arbol_no_verificable"])

    def test_solo_las_hojas_vigentes_y_alcanzables(self):
        for datos, anchos in muestras():
            with self.subTest(tamano=len(datos)):
                self.assertEqual(v._pdf_paginas_arbol(datos), len(anchos))
                self.assertEqual(v._pdf(BytesIO(datos), "r.pdf")["n_paginas"], len(anchos))

    def test_danos_y_topes_sin_estimacion_por_menciones(self):
        d = segunda()
        exceso = d
        for _ in range(15):
            exceso = actualizar(exceso, {2: arbol()[1]})
        for datos in (d[:-6], exceso, d.replace(b"/Prev ", b"/Prev 9"),
                      d.replace(b"/Size 10", b"/Size 11"), d.replace(b"Count 2/Kids[9", b"Count 3/Kids[9"),
                      d.replace(b"2 1\n", b"3 1\n"), mixto({3}, 1), mixto({3}, 9),
                      mixto({3}).replace(b"/W[1 2 2]", b"/W[1 3 2]")):
            with self.subTest(tamano=len(datos)):
                s = v._pdf(BytesIO(datos), "r.pdf")
                self.assertEqual(s["n_paginas"], 0)
                self.assertEqual([(h["regla"], h["severidad"])
                                  for h in v.punto3_propiedades(s, None, {})], [("P1", "aviso")])

    @unittest.skipUnless(ocr_pdf._ghostscript(), "falta Ghostscript")
    def test_ghostscript_confirma_numero_y_orden(self):
        for datos, anchos in muestras():
            with self.subTest(tamano=len(datos)), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                entrada = base / "r.pdf"
                entrada.write_bytes(datos)
                hojas = ocr_pdf.rasterizar(entrada, base, timeout=30, ppp=72)
                self.assertEqual([int.from_bytes(p.read_bytes()[16:20], "big") for p in hojas],
                                 anchos)
                self.assertEqual(v.sondear_en_proceso(str(entrada))["n_paginas"], len(hojas))
