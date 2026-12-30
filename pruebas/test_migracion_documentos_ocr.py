"""Controles R6 sin inferencia, descarga de modelos ni medidas de rendimiento."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from bench.migracion.documentos_ocr import Documento, calidad, crear
from bench.scripts.ocr_eval import norm_acentos
from filex import ocr_pdf, sidecar


class Calidad(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.doc = crear(self.raiz, "nativo", 2)
        self.salida = self.raiz / "resultado.txt"
        self.info = dict(paginas=[dict(pagina=i, origen="nativo") for i in (1, 2)])

    def evaluar(self, bloques):
        self.salida.write_text("\n\f\n".join(bloques), encoding="utf8")
        return calidad(self.doc, self.salida, self.info)

    def test_cer_acentuada_por_pagina(self):
        a, b = self.doc.referencia
        r = self.evaluar([a.replace("ñ", "n"), b.upper().replace(".", "")])
        self.assertEqual(r["metrica"], "acentos")
        self.assertEqual(r["errores"], 1)
        self.assertEqual(r["cer"], 1 / (len(norm_acentos(a)) + len(norm_acentos(b))))
        self.assertTrue(r["orden_valido"] and r["paginas_validas"] and r["origen_valido"])

    def test_chino_conserva_ideogramas(self):
        self.doc = Documento(self.raiz / "entrada.png", ("花园",), (), "chino")
        self.info = dict(paginas=[dict(pagina=1, origen="ocr")])
        r = self.evaluar(["花 开"])
        self.assertEqual(r["metrica"], "nfc_sin_espacios")
        self.assertEqual(r["cer"], .5)
        self.info["paginas"][0]["aviso"] = "花开"
        with self.assertRaises(ValueError):
            self.evaluar(["花 开"])

    def test_cuenta_paginas_vacias_omitidas_y_adicionales(self):
        a, b = self.doc.referencia
        for paginas in ([a], [a, " "], [a, b, b]):
            with self.subTest(cantidad=len(paginas)):
                r = self.evaluar(paginas)
                self.assertFalse(r["paginas_validas"])
                self.assertFalse(r["orden_valido"])
                self.assertGreater(r["cer"], 0)

    def test_orden_de_folios_y_metadatos_por_separado(self):
        a, b = self.doc.referencia
        self.assertFalse(self.evaluar([b, a])["orden_valido"])
        self.assertFalse(self.evaluar([a, a])["orden_valido"])
        self.info["paginas"].reverse()
        self.assertFalse(self.evaluar([a, b])["orden_valido"])
        self.info["paginas"].reverse()
        self.info["paginas"][0]["origen"] = "ocr"
        self.assertFalse(self.evaluar([a, b])["origen_valido"])
        self.info["paginas"].pop()
        self.assertFalse(self.evaluar([a, b])["paginas_validas"])

    def test_no_publica_ni_acepta_transcripciones_en_metadatos(self):
        paginas = self.doc.referencia
        linea = paginas[0].splitlines()[1]
        self.assertNotIn(linea, repr(self.doc))
        self.assertNotIn(linea, json.dumps(self.evaluar(paginas), ensure_ascii=False))
        for fuga in (linea.upper(), "lectura privada"):
            self.info["paginas"][0]["aviso"] = fuga
            with self.assertRaises(ValueError) as capturada:
                self.evaluar(["lectura privada", paginas[1]])
            self.assertNotIn(fuga, str(capturada.exception))
        self.info["paginas"][0] = dict(pagina=1, origen="nativo", texto="x")
        with self.assertRaises(ValueError):
            self.evaluar(paginas)

    def test_rechaza_tipos_tamanos_y_destinos_ocupados(self):
        for tipo, n in (("png", 2), ("nativo", 101), ("nativo", True), ("../otro", 1)):
            with self.assertRaises(ValueError):
                crear(self.raiz, tipo, n)
        with self.assertRaises(FileExistsError):
            crear(self.raiz, "nativo", 2)


class Muestras(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def comprobar_imagen(self, tipo, dimensiones):
        doc = crear(self.raiz, tipo)
        otra = crear(self.raiz / "copia", tipo)
        self.assertEqual(sidecar.dimensiones(str(doc.ruta)), dimensiones)
        self.assertTrue(doc.ruta.read_bytes() == otra.ruta.read_bytes())

    @unittest.skipUnless(ocr_pdf._ghostscript(), "requiere Ghostscript")
    def test_imagenes_latinas_reproducibles(self):
        for tipo in ("png", "jpeg"):
            self.comprobar_imagen(tipo, (800, 300))

    @unittest.skipUnless(shutil.which("magick") and
                         Path(os.getenv("FILEX_R6_FUENTE", "C:/Windows/Fonts/msyh.ttc")).is_file(),
                         "requiere ImageMagick y una fuente CJK")
    def test_imagen_china_reproducible(self):
        self.comprobar_imagen("chino", (800, 180))

    @unittest.skipUnless(ocr_pdf._ghostscript(), "requiere Ghostscript")
    def test_capas_y_presupuesto_de_paginas(self):
        for tipo, n in (("nativo", 100), ("escaneado", 10), ("mixto", 1), ("mixto", 50)):
            with self.subTest(tipo=tipo, paginas=n), tempfile.TemporaryDirectory() as tmp:
                doc = crear(self.raiz, tipo, n)
                hojas = ocr_pdf.preparar(doc.ruta, Path(tmp), timeout=60, ppp=200)
                self.assertEqual([p.numero for p in hojas], list(range(1, n + 1)))
                self.assertEqual(tuple(p.numero for p in hojas if not p.imagen), doc.nativas)
                for p, texto in zip(hojas, doc.referencia, strict=True):
                    if p.imagen:
                        self.assertEqual(sidecar.dimensiones(str(p.imagen)), (800, 300))
                        self.assertEqual(p.nativo, texto.splitlines()[0] if n == 1 else "")
                    else:
                        self.assertEqual(norm_acentos(p.nativo), norm_acentos(texto))
