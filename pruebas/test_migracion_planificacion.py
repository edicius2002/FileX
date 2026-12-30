"""Verify the observable result and effort bound of route planning."""
import unittest

from filex.grafo import Arista, Grafo, NOMINAL, REAL


class Planificacion(unittest.TestCase):
    def test_inventario_reproducible_entre_procesos(self):
        import os
        import subprocess
        import sys
        code = ("from bench.migracion.planificacion import inventario; "
                "print([edge.clave for edge in inventario()])")
        results = [subprocess.check_output([sys.executable, "-B", "-X", "utf8", "-c", code],
                                           env=dict(os.environ, PYTHONHASHSEED=seed), timeout=30)
                   for seed in ("1", "2")]
        self.assertEqual(*results)

    def test_presupuesto_en_ultimo_salto_y_empates(self):
        graph = Grafo([
            Arista("png", "gif", "ignorado", estado=NOMINAL),
            Arista("png", "bmp", "intermedio", estado=REAL),
            Arista("png", "webp", "primero", estado=REAL),
            Arista("png", "webp", "segundo", estado=REAL),
            Arista("bmp", "webp", "final", estado=REAL),
        ])
        graph.TOPE_EXPANSIONES = 1
        exhausted = graph.camino("png", "webp", max_saltos=1)
        self.assertFalse(exhausted.hay)
        self.assertIn("límite de 1 expansiones", exhausted.motivo)
        graph.TOPE_EXPANSIONES = 3
        result = graph.camino("png", "webp", max_saltos=1)
        self.assertEqual(result.camino.pasos[0].arista.motor, "primero")
        self.assertEqual([c.pasos[0].arista.motor for c, _ in result.rechazados], ["segundo"])

    def test_comparacion_detecta_cambios_en_descartes_y_avisos(self):
        from bench.migracion.planificacion import huella
        graph = Grafo([Arista("docx", "pdf", "directo", estado=REAL)])
        original = graph.camino("docx", "pdf")
        base = huella(original)
        graph.añadir(Arista("docx", "pdf", "imagen", estado=REAL, rasteriza=True))
        with_rejection = graph.camino("docx", "pdf")
        self.assertEqual(original.camino, with_rejection.camino)
        self.assertNotEqual(huella(with_rejection), base)
        original.aviso = "revisar"
        self.assertNotEqual(huella(original), base)
