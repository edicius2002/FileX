import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from filex import ocr_experimental as exp
from filex.experimental_revision import admitir


class RevisionVertical(unittest.TestCase):
    def setUp(self):
        self.fila = dict(delta=0, original="式", alertas=[], uso="numeral",
                         trazo="separacion", votos=3, easy="式", tesseract="", hanzi="弍")
        self.datos = dict(estable=True, trazo_nucleo="puente", votos_nucleo=0,
                          ndl_centro=None, hanzi_base="弍")

    def test_dos_vistas_y_contexto(self):
        self.assertEqual(admitir(self.fila, self.datos)[0], "弍")
        for cambio in (dict(delta=1), dict(original="十"), dict(uso="otro"),
                       dict(alertas=["corte_con_tinta"]), dict(easy=""), dict(votos=1)):
            self.assertIsNone(admitir(self.fila | cambio, self.datos)[0])
        for cambio in (dict(estable=False), dict(hanzi_base=None)):
            self.assertIsNone(admitir(self.fila, self.datos | cambio)[0])

    def test_nucleo_y_ndl(self):
        fila = self.fila | dict(trazo="puente", hanzi="")
        datos = self.datos | dict(ndl_centro="弐", votos_nucleo=2, trazo_nucleo="separacion")
        self.assertEqual(admitir(fila, datos)[0], "弍")
        self.assertIsNone(admitir(fila, datos | dict(estable=False))[0])

    def test_etapas_aisladas(self):
        page = SimpleNamespace(numero=1, imagen="ejemplo.png")
        doc = {"pages": [{"boxes": [{"literal": "式百", "polygon": []}],
                          "v2": {"rotation_clockwise": 270}}]}
        for modo in exp.VERTICALES:
            with TemporaryDirectory() as tmp, patch.object(exp, "_ejecutar") as run:
                Path(tmp, "propuestas.json").write_text('[{"pagina":1,"lecturas":[]}]')
                data, _ = exp.anotar(json.dumps(doc), [page], modo, None, Path(tmp), 1)
                etapas = ["columnas", "easy", exp.CHINO]
                if modo == exp.REVISION:
                    etapas.append(exp.REVISION)
                self.assertEqual([c.args[1] for c in run.call_args_list], etapas)
                self.assertFalse(json.loads(data)["segunda_lectura"]["aplicada"])
