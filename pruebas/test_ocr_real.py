"""Controles de la evaluación FoNDUE sin descargar datos ni cargar motores."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

from scripts import evaluar_ocr_real as real


class FoNDUE(TestCase):
    def test_acepta_solo_el_par_reservado(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            datos = (b"imagen", b"xml")
            huella = hashlib.sha256(b"".join(hashlib.sha256(d).digest() for d in datos))
            (carpeta / "A_1.jpg").write_bytes(datos[0])
            (carpeta / "A_1.xml").write_bytes(datos[1])
            with patch.object(real, "PLIEGOS", (("A", 1),)), \
                    patch.object(real, "HUELLA", huella.hexdigest()):
                self.assertEqual(real.corpus(carpeta), [("A_1.jpg", *datos)])
                (carpeta / "A_1.xml").write_bytes(b"correccion posterior")
                with self.assertRaises(ValueError):
                    real.corpus(carpeta)

    def test_orden_alto_y_coincidencia_del_par(self):
        xml = """<alto xmlns="urn:ejemplo"><fileName>a.jpg</fileName>
            <Page WIDTH="23" HEIGHT="10"><TextBlock>
            <TextLine><String CONTENT="Zeta"/></TextLine>
            <TextLine><String CONTENT="Árbol"/></TextLine>
            </TextBlock></Page></alto>"""
        self.assertEqual(real.transcripcion(xml, "a.jpg", (23, 10)), "Zeta\nÁrbol")
        with self.assertRaises(ValueError):
            real.transcripcion(xml, "a.jpg", (10, 23))
        with self.assertRaises(ValueError):
            real.transcripcion(xml, "b.jpg", (23, 10))
        with self.assertRaises(ValueError):
            real.transcripcion(xml.replace("Árbol", " "), "a.jpg", (23, 10))

    def test_nfc_diacriticos_fechas_y_cifras(self):
        ref = "Árbol, cançó, mà. Siete de octubre de 1571"
        fiel = real.evaluar("Moreno_026_1", ref, ref.lower().replace("á", "a\u0301"))
        self.assertEqual(fiel["distancia"], 0)
        self.assertEqual(fiel["tildes_ref"], 3)
        self.assertEqual(fiel["fechas_exactas"], 1)
        error = real.evaluar("Moreno_026_1", ref, ref.replace("mà", "ma") + "0")
        self.assertEqual(error["distancia"], 2)
        self.assertEqual(error["cambios_palabras"], 2)
        self.assertEqual(error["cambios_tildes"], 1)
        self.assertEqual(error["cambios_cifras"], 1)
        self.assertEqual(error["fechas_exactas"], 0)
        self.assertNotIn("octubre", json.dumps(error))

    def test_medias_por_pagina_incluyen_vacios_e_inserciones(self):
        filas = [dict(mediciones=[dict(vacia=not texto, **real.evaluar("x", ref, texto))])
                 for ref, texto in (("un libro", ""), ("7", "7"), ("a", "a 2"))]
        r = real.resumir(filas)
        self.assertEqual(r["paginas"], 3)
        self.assertEqual(r["vacia"], 1)
        self.assertEqual(r["cer_pct"], 100)
        self.assertEqual(r["wer_pct"], 66.67)
        self.assertEqual(r["cifras_ref"], 1)
        self.assertEqual(r["cambios_cifras"], 1)
        self.assertEqual(r["fechas_ref"], 0)
        self.assertEqual(r["tildes_ref"], 0)

    def test_giros_solo_portadas_sin_textos_ni_rutas_en_informe(self):
        pares = [(f"{pliego}_{i}.jpg", b"jpeg", b"alto")
                 for pliego, paginas in real.PLIEGOS for i in range(1, paginas + 1)]
        imagen = MagicMock()
        rgb = imagen.open.return_value.__enter__.return_value.convert.return_value
        rgb.rotate.return_value.save.side_effect = lambda ruta: ruta.write_bytes(b"png")
        pil = SimpleNamespace(Image=imagen, __version__="prueba")
        ref = "Texto reservado, siete de octubre de 1571"

        def medir(motor, python, base, muestras, repeticiones, dispositivo, evaluar):
            self.assertEqual((motor, repeticiones, dispositivo), ("rapidocr", 1, "cpu"))
            filas = [dict(doc=m["doc"], mediciones=[dict(vacia=False, **evaluar(m, ref))])
                     for m in muestras]
            return dict(completo=True, filas=filas)

        with patch.dict(sys.modules, PIL=pil), patch.object(real, "corpus", return_value=pares), \
                patch.object(real, "transcripcion", return_value=ref), \
                patch.object(real.banco, "medir", medir):
            informe = real.ejecutar(Path("carpeta_privada"), ["rapidocr"], 90)
            parcial = real.ejecutar(Path("carpeta_privada"), ["rapidocr"], 90, "Varios_105_1")
        self.assertEqual(parcial["portada"], "Varios_105_1")
        self.assertEqual(len(parcial["muestras"]), 1)
        self.assertEqual(set(parcial["resultados"][0]["grupos"]), {"total", "catalan"})
        self.assertEqual(len(informe["muestras"]), 4)
        rgb.rotate.assert_called_with(90, expand=True)
        grupos = informe["resultados"][0]["grupos"]
        self.assertEqual(grupos["castellano"]["paginas"], 3)
        self.assertEqual(grupos["catalan"]["paginas"], 1)
        self.assertEqual(grupos["total"]["fechas_ref"], 1)
        self.assertNotIn("reservado", json.dumps(informe))
        self.assertNotIn("carpeta_privada", json.dumps(informe))
