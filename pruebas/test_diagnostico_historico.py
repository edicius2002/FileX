"""Ejemplos sintéticos. No se usan documentos privados ni motores OCR."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from bench.scripts.diagnostico_lecturas import resumen
from filex.diagnostico_ocr import comparar, evaluar_campos, evaluar_region


def _lectura(motor, texto, variante="original", estado="ok"):
    return dict(motor=motor, texto=texto, variante=variante, estado=estado)


class Acuerdo(TestCase):
    def test_d212_la_lectura_corta_puede_coincidir_por_completo(self):
        resultado = comparar("Profesión ocupación" + " dato" * 83, "Profesión ocupación")
        self.assertEqual(resultado["tokens_rapid"], 85)
        self.assertEqual(resultado["tokens_tess"], 2)
        self.assertEqual(resultado["comunes"], 2)
        self.assertEqual(resultado["acuerdo"], 4.6)
        self.assertEqual(resultado["techo"], 4.6)
        self.assertIn("techo_inferior_5", resultado["alertas"])

    def test_d189_alerta_simetrica_fuera_del_tramo(self):
        largo = ("uno dos" + " dato" * 51).ljust(344)
        corto = "uno dos".ljust(18)
        for a, b in ((largo, corto), (corto, largo)):
            resultado = comparar(a, b)
            self.assertEqual(resultado["acuerdo"], 7.3)
            self.assertIn("cobertura_desigual", resultado["alertas"])
        self.assertNotIn("cobertura_desigual", comparar(largo, corto.ljust(20))["alertas"])

    def test_signos_vacio_y_sin_puntuacion(self):
        resultado = comparar("_", "")
        self.assertEqual(resultado["estado_rapid"], "solo_signos")
        self.assertEqual(resultado["estado_tess"], "vacio")
        self.assertIsNone(resultado["acuerdo"])
        self.assertIsNone(resultado["techo"])
        self.assertEqual(comparar("texto", "=")["techo"], 0.0)

    def test_unicode_repeticiones_y_orden(self):
        resultado = comparar("Árbol 李李 ３１６", "李 316 李 árbol")
        self.assertEqual(resultado["comunes"], 4)
        self.assertEqual(resultado["acuerdo"], 100.0)
        self.assertIn("orden_distinto", resultado["alertas"])
        self.assertEqual(comparar("李李", "李")["comunes"], 1)
        self.assertIn("cifras_distintas", comparar("20,4", "20.4")["alertas"])
        self.assertIn("han_distintos", comparar("李林", "林李")["alertas"])


class Regiones(TestCase):
    def test_sin_datos_no_equivale_a_texto_vacio(self):
        region = dict(tipo="renglon", tinta=True)
        original = _lectura("rapidocr", "reservado")
        for estado in ("error", "sin_datos"):
            resultado = evaluar_region(region, [original, _lectura("tesseract", "", estado=estado)])
            self.assertIsNone(resultado["comparacion"])
            self.assertEqual(resultado["estados"]["tesseract"], estado)
            self.assertTrue(resultado["requiere_revision"])
            self.assertFalse(resultado["reintentar"])
            self.assertNotIn("reservado", json.dumps(resultado))
        vacio = evaluar_region(region, [original, _lectura("tesseract", "")])
        self.assertEqual(vacio["comparacion"]["acuerdo"], 0)
        self.assertTrue(vacio["reintentar"])

    def test_no_mezcla_variantes(self):
        region = dict(tipo="celda", tinta=True)
        lecturas = [_lectura("rapidocr", "A"), _lectura("tesseract", "B", "recorte")]
        self.assertIsNone(evaluar_region(region, lecturas)["comparacion"])
        lecturas.append(_lectura("rapidocr", "B", "recorte"))
        resultado = evaluar_region(region, lecturas)
        self.assertEqual(resultado["variante"], "recorte")
        self.assertEqual(resultado["comparacion"]["acuerdo"], 100)
        self.assertFalse(resultado["requiere_revision"])

    def test_firma_aunque_coincidan_las_cifras(self):
        lecturas = [_lectura(motor, "202.4") for motor in ("rapidocr", "tesseract")]
        resultado = evaluar_region(dict(tipo="firma", tinta=True), lecturas)
        self.assertIn("verificar_firma", resultado["alertas"])
        self.assertTrue(resultado["reintentar"])
        self.assertTrue(resultado["requiere_revision"])

    def test_margen_retrato_y_ruido(self):
        margen = evaluar_region(dict(tipo="margen", tinta=True, alertas=["borde"]), [])
        self.assertIn("borde", margen["alertas"])
        self.assertIn("tinta_sin_lectura", margen["alertas"])
        self.assertTrue(margen["reintentar"])
        self.assertFalse(evaluar_region(dict(tipo="retrato", tinta=True), [])["reintentar"])
        ruido = evaluar_region(dict(tipo="texto", tinta=False), [_lectura("rapidocr", "ABC")])
        self.assertIn("posible_ruido", ruido["alertas"])
        self.assertFalse(ruido["reintentar"])


class Referencias(TestCase):
    def test_cifras_por_fila_y_controles_vacios(self):
        referencias = {"a": "0316", "b": "317", "c": "nota", "d": "", "e": "123"}
        observado = {"a": "317", "b": "0316", "c": "NOTA", "d": "ruido", "e": "="}
        resultado = evaluar_campos(referencias, observado)
        self.assertEqual(resultado["cobertura"], 75.0)
        self.assertEqual(resultado["exactos"], 1)
        self.assertEqual(resultado["cifras_exactas"], 0)
        self.assertEqual(resultado["omitidos"], 1)
        self.assertEqual(resultado["falsos_positivos"], 1)
        self.assertIsNone(evaluar_campos({"vacio": ""}, {})["cobertura"])


class LecturasPrevias(TestCase):
    def test_delimita_el_corte_y_comprueba_la_huella(self):
        fila = dict(giro=0, rapidocr=dict(ok=True, chars=1, texto="a"),
                    tesseract=dict(ok=True, chars=1, texto="b"), comparacion={"acuerdo": 0.0})
        datos = json.dumps(fila).encode()
        with TemporaryDirectory() as temporal:
            carpeta = Path(temporal)
            corte = carpeta / "Paginas.csv"
            corte.write_text("stem,sha256_lectura\na," + hashlib.sha256(datos).hexdigest(),
                             encoding="utf-8-sig")
            for nombre in ("a.json", "b.json"):
                (carpeta / nombre).write_bytes(datos)
            resultado = resumen(carpeta, corte)
            self.assertEqual(resultado["tramo_0_5"], 1)
            self.assertEqual(resultado["excluidas_del_tramo"], 1)
            (carpeta / "a.json").write_bytes(datos + b" ")
            with self.assertRaises(ValueError):
                resumen(carpeta, corte)
            (carpeta / "a.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                resumen(carpeta, corte)

    def test_resumen_separa_giros_y_errores_sin_publicar_texto(self):
        texto = "reservado " * 22
        fila = dict(giro=0, rapidocr=dict(ok=True, chars=len(texto), texto=texto),
                    tesseract=dict(ok=True, chars=0, texto=""), comparacion={"acuerdo": 0.0})
        with TemporaryDirectory() as temporal:
            carpeta = Path(temporal)
            for i, caso in enumerate([fila, dict(fila, giro=90), dict(fila, tesseract=None)]):
                (carpeta / f"{i}.json").write_text(json.dumps(caso), encoding="utf-8")
            datos = resumen(carpeta)
        self.assertEqual(datos["giros_auxiliares"], 1)
        self.assertEqual(datos["errores_lectura"], 1)
        self.assertEqual(datos["tramo_0_5"], 1)
        self.assertEqual(datos["cobertura_desigual_dentro"], 1)
        self.assertEqual(datos["porcentaje_techo_bajo"], 100.0)
        self.assertNotIn("reservado", json.dumps(datos))
