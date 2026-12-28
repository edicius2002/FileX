"""Controles sintéticos independientes de modelos y documentos privados."""

from importlib.util import find_spec
import json
import unittest

from filex.manuscritos import comparar_campos, recortar


class Cotejo(unittest.TestCase):
    def test_intercambio_de_filas_no_cuenta_como_acierto(self):
        referencia = {"a": {"numero": "4015"}, "b": {"numero": "4016"}}
        lectura = {"b": {"numero": "4015"}, "a": {"numero": "4016"}}
        datos = comparar_campos(referencia, lectura)["numero"]
        self.assertEqual(datos["exactos"], 0)
        self.assertEqual(datos["cer"], .25)
        self.assertEqual(datos["posibles_cruces"], [
            {"fila": "a", "coincide_con": ["b"]},
            {"fila": "b", "coincide_con": ["a"]},
        ])
        self.assertEqual(lectura["a"]["numero"], "4016")

    def test_ceros_iniciales_y_cifras_aisladas(self):
        ref = {1: {"numero": "0316"}, 2: {"numero": "316"}, 3: {"numero": "316"}}
        lectura = {1: {"numero": "316"}, 2: {"numero": "316"}, 3: {"numero": "316 42"}}
        datos = comparar_campos(ref, lectura)["numero"]
        self.assertEqual(datos["exactos"], 1)
        self.assertEqual(datos["posibles_cruces"], [{"fila": 1, "coincide_con": [2, 3]}])
        with self.assertRaises(ValueError):
            comparar_campos({1: {"numero": 316}}, {})

    def test_nombres_y_omisiones(self):
        ref = {1: {"nombre": "José Díaz"}, 2: {"nombre": "Rosa"}, 3: {"nombre": "León"}}
        lecturas = {1: {"nombre": " JOSE\u0301  DÍAZ "}, 2: {}, 3: {"nombre": "Leon"}}
        datos = comparar_campos(ref, lecturas)
        self.assertEqual(datos["nombre"]["exactos"], 1)
        self.assertEqual(datos["nombre"]["omitidos"], 1)
        self.assertEqual(datos["nombre"]["errores_caracter"], 5)
        self.assertIsNone(datos["numero"]["cer"])


@unittest.skipUnless(find_spec("cv2") and find_spec("numpy"), "requiere OpenCV y NumPy")
class Recortes(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np = np
        self.imagen = np.zeros((32, 80, 3), dtype=np.uint8)
        self.imagen[11, 12] = [120, 30, 40]
        self.region = {"tipo": "renglon", "bbox": [10, 10, 70, 20]}

    def test_contexto_restringido_y_sin_modificar_original(self):
        self.region["limite_contexto"] = [0, 10, 80, 21]
        copia, datos = recortar(self.imagen, self.region, contexto=True)
        self.assertEqual(datos["bbox_recorte"], [9, 10, 71, 21])
        self.assertEqual(datos["margenes"], [1, 0, 1, 1])
        copia[:] = 255
        self.assertEqual(self.imagen[11, 12].tolist(), [120, 30, 40])

    def test_sin_limites_marca_renglon_y_respeta_celda(self):
        _, datos = recortar(self.imagen, self.region, contexto=True)
        self.assertIn("contexto_sin_limites_de_fila", datos["alertas"])
        self.region["tipo"] = "celda"
        _, datos = recortar(self.imagen, self.region, contexto=True)
        self.assertEqual(datos["bbox_recorte"], self.region["bbox"])

    def test_giros_y_retorno_al_folio(self):
        np = self.np
        for giro in (0, 90, 180, 270, -28.5):
            with self.subTest(giro=giro):
                salida, m = recortar(self.imagen, dict(self.region, giro=giro))
                json.dumps(m, allow_nan=False)
                local = np.array(m["original_a_recorte"]) @ [12, 11, 1]
                vuelta = np.array(m["recorte_a_original"]) @ [*local, 1]
                np.testing.assert_allclose(vuelta, [12, 11], atol=1e-8)
                if giro % 90 == 0:
                    np.testing.assert_array_equal(salida, np.rot90(self.imagen[10:20, 10:70], giro // 90))

    def test_cajas_limites_y_angulo(self):
        for extra in ({"bbox": [0, -1, 5, 5]}, {"bbox": [2, 2, 2, 4]},
                      {"giro": float("nan")}, {"limite_contexto": [12, 10, 70, 20]}):
            with self.assertRaises(ValueError):
                recortar(self.imagen, dict(self.region, **extra), contexto=True)
        # Vista sin reservar los 16 MP. El giro sobrepasa el límite de salida.
        grande = self.np.broadcast_to(self.imagen[0, 0], (3000, 3000, 3))
        with self.assertRaises(ValueError):
            recortar(grande, {"bbox": [0, 0, 3000, 3000], "giro": 45})
