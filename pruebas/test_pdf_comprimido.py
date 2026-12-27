"""P1 en PDF simples de una revisión con ObjStm y XRef. Solo memoria."""

from io import BytesIO
from pathlib import Path
import struct
from unittest import TestCase
import zlib

from filex import verificador as v


CATALOGO = b"<</Type/Catalog/Pages 2 0 R>>"
PAGINAS = b"<</Type/Pages/Count 1/Kids[3 0 R]/MediaBox[0 0 612 792]>>"
PAGINA = b"<</Type/Page/Parent 2 0 R/Resources<<>>>>"


def documento(*objetos, extra=b"", filtro=b"FlateDecode", indice_inexacto=False,
              desfasar=False, cortar=False):
    """Construye los flujos con posiciones e índices calculados, sin un motor externo."""
    datos = bytearray(b"%PDF-1.7\n%\xe4\xf0\xed\xf8\n")
    cab, cuerpo = bytearray(), bytearray()
    contenedor = len(objetos) + 1
    tabla = [(0, 0, 65535)]
    for num, obj in enumerate(objetos, 1):
        cab.extend(b"%d %d " % (num, len(cuerpo) + int(desfasar)))
        cuerpo.extend(obj + b"\n")
        tabla.append((2, contenedor, num - 1 + int(indice_inexacto)))
    tabla.append((1, len(datos), 0))
    bloque = zlib.compress(cab + cuerpo)
    if cortar:
        bloque = bloque[:-2]
    datos.extend(b"%d 0 obj\n<</Type/ObjStm/N %d/First %d/Filter/%s/Length %d>>\nstream\n"
                 % (contenedor, len(objetos), len(cab), filtro, len(bloque)))
    datos.extend(bloque + b"\nendstream\nendobj\n")
    inicio = len(datos)
    tabla.append((1, inicio, 0))
    referencias = zlib.compress(b"".join(struct.pack(">BHH", *fila) for fila in tabla))
    datos.extend(b"%d 0 obj\n<</Type/XRef/Root 1 0 R/Size %d/W[1 2 2]%s"
                 b"/Filter/FlateDecode/Length %d>>\nstream\n"
                 % (contenedor + 1, len(tabla), extra, len(referencias)))
    datos.extend(referencias + b"\nendstream\nendobj\nstartxref\n%d\n%%%%EOF\n" % inicio)
    return bytes(datos)


class PaginasComprimidas(TestCase):
    def comprobar(self, datos, n):
        sonda = v._pdf(BytesIO(datos), "prueba.pdf")
        self.assertEqual(sonda["n_paginas"], n)
        hallazgos = v.punto3_propiedades(sonda, None, {})
        self.assertEqual([(h["regla"], h["severidad"]) for h in hallazgos],
                         [] if n else [("P1", "aviso")])

    def test_cuenta_hojas_y_excluye_literales_y_contadores_ajenos(self):
        metadatos = rb"<</Title(Una \(/Type /Page\) y /Count 29)/Count 29>>"
        self.comprobar(documento(CATALOGO, PAGINAS, PAGINA, metadatos), 1)
        self.comprobar(documento(CATALOGO, PAGINAS, metadatos), 0)

    def test_arbol_de_dos_niveles(self):
        raiz = b"<</Type/Pages/Count 2/Kids[3 0 R 4 0 R]/MediaBox[0 0 612 792]>>"
        rama = b"<</Parent 2 0 R/Type/Pages/Count 1/Kids[5 0 R]>>"
        self.comprobar(documento(CATALOGO, raiz, PAGINA, rama, PAGINA.replace(b"2", b"4")), 2)

    def test_no_acepta_ambiguedades_ni_un_arbol_incompleto(self):
        for objetos in (
            (CATALOGO, PAGINAS.replace(b"Count 1", b"Count 2"), PAGINA),
            (CATALOGO, PAGINAS.replace(b"3 0 R", b"2 0 R"), PAGINA),
            (CATALOGO, PAGINAS.replace(b"3 0 R", b"3 0 R 3 0 R"), PAGINA),
            (CATALOGO, PAGINAS, PAGINA.replace(b"2 0 R", b"4 0 R")),
            (CATALOGO, PAGINAS, PAGINA, PAGINA),
            (CATALOGO, PAGINAS, PAGINA, CATALOGO),
            (CATALOGO, PAGINAS.replace(b"/Count 1", b"/Count 1/Count 1"), PAGINA),
            (CATALOGO, PAGINAS),
        ):
            with self.subTest(objetos=objetos):
                self.comprobar(documento(*objetos), 0)

    def test_conserva_aviso_si_el_flujo_o_la_tabla_no_son_verificables(self):
        for opciones in (dict(extra=b"/Prev 12"), dict(extra=b"/Encrypt 2 0 R"),
                         dict(extra=b"/Count 9"), dict(filtro=b"LZWDecode"),
                         dict(indice_inexacto=True), dict(desfasar=True), dict(cortar=True)):
            with self.subTest(opciones=opciones):
                self.comprobar(documento(CATALOGO, PAGINAS, PAGINA, **opciones), 0)
        self.comprobar(documento(CATALOGO, PAGINAS, PAGINA)[:-6], 0)

    def test_limites_de_inflado_y_anidamiento(self):
        self.comprobar(documento(CATALOGO, PAGINAS, PAGINA, b"(" + b"x" * (2 << 20) + b")"), 0)
        self.comprobar(documento(CATALOGO, PAGINAS, PAGINA, b"[" * 25 + b"]" * 25), 0)

    def test_flujo_grande_solo_se_omite_si_coinciden_longitud_y_tabla(self):
        from pruebas.test_pdf_r7 import clasico
        pagina = PAGINA[:-2] + b"/Contents 4 0 R>>"
        contenido = b"% /Type /Page /Count 99\n" + b" " * (8 << 20)
        flujo = b"<</Length %d>>\nstream\n" % len(contenido) + contenido + b"\nendstream"
        datos = clasico(CATALOGO, PAGINAS, pagina, flujo)
        sonda = v._pdf(BytesIO(datos), "grande.pdf")
        self.assertTrue(sonda["arbol_verificado"])
        self.assertEqual(sonda["n_paginas"], 1)
        self.comprobar(datos.replace(b"/Length 8", b"/Length 7", 1), 0)
        self.comprobar(datos.replace(b"/Count 1", b"/Count 2", 1), 0)

    def test_ghostscript_con_paginas_visibles_y_otros_objetos_comprimidos(self):
        ruta = Path(__file__).resolve().parents[1] / "corpus" / "pdf" / "tipico_texto.pdf"
        if not ruta.is_file() or not ruta.read_bytes().startswith(b"%PDF-"):
            self.skipTest("falta el PDF real de Git LFS")
        self.comprobar(ruta.read_bytes(), 1)
