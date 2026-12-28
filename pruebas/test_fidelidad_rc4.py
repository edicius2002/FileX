"""Offline checks for AVIF transparency evidence and Word section boundaries."""

import struct
import zlib

from filex import verificador as v
from pruebas import test_verificacion_cobertura as fixture
from pruebas.test_pdf_comprimido import CATALOGO, PAGINA, PAGINAS, documento


def png16(alpha, width=1, extra=b""):
    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data))
        )

    hdr = struct.pack(">IIBBBBB", width, 1, 16, 6, 0, 0, 0)
    row = b"\x00" + (bytes(6) + struct.pack(">H", alpha)) * width + extra
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", hdr)
        + chunk(b"IDAT", zlib.compress(row))
        + chunk(b"IEND", b"")
    )


class Avif(fixture.Cobertura):
    def verify_alpha(self, src, alpha=True, **kw):
        target = self.guardar(
            "target.avif", b"\x00\x00\x00\x14ftypavif\x00\x00\x00\x00mif1"
        )
        meta = v.sondear(src)
        probe = {
            "firma": "avif",
            "categoria": "imagen",
            "tiene_alfa": alpha,
            "ancho": meta["ancho"],
            "alto": meta["alto"],
            "profundidad_bits": 12,
        }
        return v.verificar(target, {"destino": "avif"}, src, sonda_sal=probe, **kw)

    def test_low_byte_of_16_bit_alpha_and_lost_plane(self):
        src = self.guardar("alpha.png", png16(0xFF00))
        self.assertEqual(v.alfa_minimo(src)["alfa_min"], 0xFF00 / 65535)
        result = self.verify_alpha(src, False)
        self.assertIn(
            ("I2", "fallo"), {(h["regla"], h["severidad"]) for h in result["hallazgos"]}
        )

    def test_opaque_source_and_undecoded_plane(self):
        src = self.guardar("input.png", png16(0xFFFF))
        self.assertTrue(self.verify_alpha(src, False)["cobertura"]["4_alfa"])
        declared = self.verify_alpha(src)
        self.assertFalse(declared["cobertura"]["4_alfa"])
        self.assertTrue(any(h["regla"] == "I2" for h in declared["hallazgos"]))
        for level in (0xFFFE, 0):
            self.guardar("input.png", png16(level))
            result = self.verify_alpha(src)
            self.assertFalse(result["cobertura"]["4_alfa"])
            self.assertTrue(any(h["regla"] == "I2" for h in result["hallazgos"]))

    def test_idat_overflow_and_dimension_budget(self):
        for data in (png16(0xFFFF, extra=b"X"), png16(0xFFFF, width=65536)):
            src = self.guardar("invalid.png", data)
            self.assertFalse(self.verify_alpha(src, False)["cobertura"]["4_alfa"])


class Sections(fixture.Cobertura):
    paquete = fixture.Documentos.paquete
    docx_con_cuerpo = fixture.Documentos.docx_con_cuerpo

    def pair(self, kind, prev="continuous", extra=""):
        first = f'<w:pPr><w:sectPr><w:type w:val="{prev}"/></w:sectPr></w:pPr>'
        last = f'<w:sectPr><w:type w:val="{kind}"/></w:sectPr>'
        src = self.docx_con_cuerpo(
            f"<w:p>{first}<w:r><w:t>First</w:t></w:r></w:p>"
            f"<w:p>{extra}<w:r><w:t>Second</w:t></w:r></w:p>{last}"
        )
        pdf = self.guardar("short.pdf", documento(CATALOGO, PAGINAS, PAGINA))
        return src, pdf

    def test_following_section_controls_next_page_and_coalesces_breaks(self):
        for kind in ("nextPage", "evenPage", "oddPage"):
            for extra in ("", "<w:pPr><w:pageBreakBefore/></w:pPr>"):
                report = self.comprobar(*self.pair(kind, extra=extra), "aviso", "P1")
                (warning,) = (h for h in report["hallazgos"] if h["regla"] == "P1")
                self.assertEqual(warning["esperado"], 2)

    def test_continuous_and_columns_are_not_page_breaks(self):
        for kind in ("continuous", "nextColumn", "unknown"):
            self.comprobar(*self.pair(kind, prev="nextPage"), "ok_parcial", "P1")

    def test_consecutive_sections_only_count_boundaries_between_text(self):
        part = '<w:pPr><w:sectPr><w:type w:val="nextPage"/></w:sectPr></w:pPr>'
        end = '<w:sectPr><w:type w:val="nextPage"/></w:sectPr>'
        body = (
            f"<w:p>{part}</w:p>"
            f"<w:p>{part}<w:r><w:t>A</w:t></w:r></w:p>"
            f"<w:p>{part}</w:p>"
            f"<w:p>{part}<w:r><w:t>B</w:t></w:r></w:p>"
            f"<w:p>{part}<w:r><w:t>C</w:t></w:r></w:p>{end}"
        )
        src = self.docx_con_cuerpo(body)
        pdf = self.guardar("one.pdf", documento(CATALOGO, PAGINAS, PAGINA))
        report = self.comprobar(src, pdf, "aviso", "P1")
        (warning,) = (h for h in report["hallazgos"] if h["regla"] == "P1")
        self.assertEqual(warning["esperado"], 3)
        pages = b"<</Type/Pages/Count 3/Kids[3 0 R 4 0 R 5 0 R]>>"
        self.comprobar(
            src, self.guardar("three.pdf", documento(CATALOGO, pages, *[PAGINA] * 3))
        )
