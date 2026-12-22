"""Contrato del banco sintético sin instalar Pillow, motores ni controladores."""
from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch
import sys

from scripts import banco_ocr as b
from scripts import auditar_orden_ocr as auditoria


class BancoSintetico(TestCase):
    def test_composicion_no_depende_de_la_disponibilidad_de_raqm(self):
        pil = Mock()
        pil.Image.new.return_value.size = (1000, 580)
        pil.ImageDraw.Draw.return_value.textlength.return_value = 100
        with patch.dict(sys.modules, PIL=pil):
            b.renderizar(b.crear("factura", "limpio", 1, 0), ["fuente.ttf"], "prueba.png")
        llamadas = pil.ImageFont.truetype.call_args_list
        self.assertTrue(llamadas)
        for llamada in llamadas:
            self.assertIs(llamada.kwargs["layout_engine"], pil.ImageFont.Layout.BASIC)

    def test_auditoria_compara_una_inferencia_sin_exponer_texto(self):
        caso = b.crear("columnas", "limpio", 1, 0)
        por_filas = " ".join([caso.titulo] + [s for f in caso.filas for s in f])
        datos = auditoria.comparar_lectura(caso, json.dumps([por_filas, caso.referencia]))
        self.assertGreater(datos["antes"]["distancia"], 0)
        self.assertEqual(datos["distancia"], 0)
        self.assertTrue(datos["cambia"])
        self.assertNotIn(caso.titulo, json.dumps(datos, ensure_ascii=False))
        vacia = auditoria.comparar_lectura(caso, json.dumps(["", ""]))
        self.assertTrue(vacia["sin_texto"])
        self.assertFalse(vacia["cambia"])

    def test_auditoria_usa_las_cajas_del_trabajador_y_restaura_el_ordenador(self):
        ordenar = auditoria.sidecar._leer_columnas
        def leer(motor, dispositivo):
            comparar = auditoria.sidecar._leer_columnas
            self.assertEqual(json.loads(comparar(["alfa", "beta"], None)),
                             ["alfa\nbeta", "alfa\nbeta"])
        with patch.object(auditoria.sidecar, "_trabajador", leer):
            auditoria.trabajador("rapidocr", "cpu")
        self.assertIs(auditoria.sidecar._leer_columnas, ordenar)

    def test_equilibrio_y_referencias_distintas(self):
        todos = list(b.casos("todos"))
        self.assertEqual(todos, list(b.casos("todos")))
        self.assertEqual(len({c.doc for c in todos}), 240)
        self.assertEqual(len({c.referencia for c in todos}), 240)
        self.assertEqual(Counter(c.fuente for c in todos), {0: 80, 1: 80, 2: 80})
        for grupo, n in (("desarrollo", 1), ("evaluacion", 4)):
            seleccion = list(b.casos(grupo))
            self.assertEqual(seleccion, [c for c in todos if c.grupo == grupo])
            self.assertEqual(Counter((c.tipo, c.condicion) for c in seleccion),
                             {(t, e): n for t in b.TIPOS for e in b.CONDICIONES})
        for c in todos:
            m = b.evaluar(c.referencia, c.referencia)
            self.assertGreater(m["cifras_ref"], 0)
            self.assertTrue(m["cifras_exactas"])
            self.assertEqual(m["cer_pct"], 0)

    def test_orden_de_lectura(self):
        columnas = b.crear("columnas", "limpio", 1, 0)
        self.assertLess(columnas.referencia.index("urgente"),
                        columnas.referencia.index("Segunda sección"))
        por_filas = " ".join([columnas.titulo] + [s for f in columnas.filas for s in f])
        comparacion = b.evaluar_caso(columnas, por_filas)
        self.assertEqual(comparacion["distancia_por_filas"], 0)
        self.assertGreater(comparacion["distancia"], 0)
        tabla = b.crear("tabla", "limpio", 2, 1)
        self.assertIn("Artículo Entrada Salida Saldo", tabla.referencia)

    def test_cifras_y_signos_que_el_cer_normaliza(self):
        a = "Costó -12,50 el 09/01/2026 a las 16:30"
        b2 = "Costó +12.50 el 09-01-2026 a las 16:30"
        m = b.evaluar(a, b2)
        self.assertEqual(m["cer_pct"], 0)
        self.assertEqual(m["cambios_cifras"], 2)
        self.assertFalse(m["cifras_exactas"])
        self.assertEqual(b.evaluar("Año 2025", "Ano 2025")["cambios_palabras"], 1)
        self.assertEqual(b.evaluar(a, "")["cer_pct"], 100)
        self.assertEqual(b.evaluar("1 2", "1 2 3")["cambios_cifras"], 1)

    def test_agrupacion_separa_reservas_y_cuenta_repeticiones(self):
        casos = [b.crear("factura", "limpio", k, 0) for k in (0, 1)]
        indice = {c.doc: c for c in casos}
        filas = [dict(doc=c.doc, mediciones=[b.evaluar(c.referencia, t) for t in textos])
                 for c, textos in zip(casos, [("", ""), ("", casos[1].referencia)])]
        grupos = b.agrupar(filas, indice)
        self.assertEqual(grupos["desarrollo"]["cer_pct"], 100)
        self.assertEqual(grupos["evaluacion"]["wer_pct"], 50)
        self.assertEqual(grupos["factura"]["lecturas"], 4)
        self.assertEqual(grupos["total"]["lecturas_cifras_exactas"], 1)
        self.assertEqual(grupos["limpio"]["error_cifras_pct"], 75)

    def test_informe_no_divulga_transcripciones_ni_rutas(self):
        args = SimpleNamespace(grupo="desarrollo", fuentes=None, motor=["rapidocr"], tipo=None,
                               dispositivo="cpu", repeticiones=1, esperar_gpu=0)
        caso = next(b.casos(args.grupo))

        def imagen(c, fuentes, ruta):
            ruta.write_bytes(b"imagen simulada")
            return 200, 80

        def medir(motor, python, base, muestras, repeticiones, dispositivo, espera, evaluar):
            lectura = evaluar(muestras[0], "Prueba reservada 123")
            return dict(completo=True, filas=[dict(doc=caso.doc, mediciones=[lectura])])

        pil = SimpleNamespace(__version__="prueba", features=SimpleNamespace(version=str))
        with patch.dict(sys.modules, PIL=pil), patch.object(b, "casos", return_value=[caso]), \
                patch.object(b, "fuentes", return_value=[Path(__file__)]), \
                patch.object(b, "renderizar", side_effect=imagen), \
                patch.object(b.banco, "medir", side_effect=medir):
            informe = b.ejecutar(args)
        datos = json.dumps(informe, ensure_ascii=False)
        self.assertEqual(informe["composicion"], "BASIC")
        self.assertNotIn(caso.titulo, datos)
        self.assertNotIn("reservada", datos)
        self.assertNotIn(str(Path(__file__).parent), datos)
        self.assertIn("referencia_sha256", datos)
