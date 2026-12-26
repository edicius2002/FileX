"""Check OCR alignment without models or private documents."""

from unittest import TestCase

from filex.consenso_chino import comparar


class ConsensoChino(TestCase):
    def test_sin_discrepancias(self):
        self.assertEqual(comparar("語言", {}), [])
        self.assertEqual(comparar(" 語\n言\t", {"a": "語\u3000言", "b": "語言"}), [])
        self.assertEqual(comparar("", {"a": " \n"}), [])

    def test_indices_originales_y_agrupacion_estable(self):
        datos = comparar(" 甲\n乙 丙。", {"z": "甲木丙。", "a": "甲 丁 丙。", "b": "甲乙丙."})
        self.assertEqual(datos, [
            {"inicio": 3, "fin": 4, "motores": ["a", "z"]},
            {"inicio": 6, "fin": 7, "motores": ["b"]},
        ])

    def test_intervalo_de_varios_caracteres_con_espacios(self):
        self.assertEqual(comparar("𠀀 甲\n乙 丙", {"a": "𠀀丙"}),
                         [{"inicio": 2, "fin": 5, "motores": ["a"]}])

    def test_inserciones_en_inicio_medio_final_y_pagina_vacia(self):
        self.assertEqual(comparar("甲 乙", {"a": "丙甲丁乙戊"}), [
            {"inicio": 0, "fin": 0, "motores": ["a"]},
            {"inicio": 2, "fin": 2, "motores": ["a"]},
            {"inicio": 3, "fin": 3, "motores": ["a"]},
        ])
        self.assertEqual(comparar("", {"a": "甲"}), [{"inicio": 0, "fin": 0, "motores": ["a"]}])

    def test_conserva_variantes_y_signos_sin_texto_en_metadatos(self):
        self.assertEqual(comparar("書，７", {"a": "书,7"}),
                         [{"inicio": 0, "fin": 3, "motores": ["a"]}])

    def test_repeticiones_con_un_cambio_local(self):
        lado = "一" * 30000
        self.assertEqual(comparar(lado + "二" + lado, {"a": lado + "三" + lado}),
                         [{"inicio": 30000, "fin": 30001, "motores": ["a"]}])

    def test_paginas_grandes_y_demasiadas_diferencias(self):
        for n in (200, 10000):
            with self.subTest(n=n):
                base = " 甲乙" * n
                self.assertEqual(comparar(base, {"a": "丙乙" * n, "b": base}),
                                 [{"inicio": 0, "fin": len(base), "motores": ["a"]}])

    def test_muchos_intervalos_con_caracteres_distintos(self):
        caracteres = [chr(0x5000 + n) for n in range(150)]
        base = "甲".join(caracteres)
        self.assertEqual(comparar(base, {"a": "乙".join(caracteres)}),
                         [{"inicio": 0, "fin": len(base), "motores": ["a"]}])
