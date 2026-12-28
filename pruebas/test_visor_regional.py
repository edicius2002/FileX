"""Synthetic, local checks of the region viewer and its offline controls."""

import json
from hashlib import sha256
from html.parser import HTMLParser
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from bench.scripts import revisar_regiones as visor
from filex import ocr_historico


def region(i, tipo="renglon", aviso=False):
    return {
        "tipo": tipo,
        "id": f"ref{i}",
        "fila": i,
        "columna": None,
        "bbox": [0, 0, 8, 8],
        "diagnostico": {"alertas": ["duda"] if aviso else []},
        "lecturas": [
            {
                "texto": "<script>hola</script>",
                "motor": "rapidocr",
                "estado": "ok",
                "variante": "original",
                "indices": [],
            }
        ],
    }


class Pagina(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class VisorRegional(TestCase):
    def test_filtro_enlaces_y_privacidad(self):
        campos = []
        for i in (1, 3, 4, 5):
            r = region(i, aviso=i in (3, 5))
            campos.append(
                (i, r, "campos/test.png", visor._avisos(r, "campos/test.png"))
            )
        html = visor._indice(2, ["<img>"], campos)
        pagina = Pagina(html)
        self.assertIn("4 regiones ? 2 con avisos", html)
        self.assertIn("&lt;img&gt;", html)
        self.assertIn("#filtrar:checked ~ section .normal", html)
        self.assertIn("default-src 'none'", html)
        self.assertIn("img-src 'self'", html)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertEqual(
            [a["class"] for t, a in pagina.tags if t == "article"],
            ["normal", "alerta", "normal", "alerta"],
        )
        destinos = [a["href"] for t, a in pagina.tags if t == "a"]
        self.assertEqual(
            [v for v in destinos if v.startswith("#r")], ["#r3", "#r3", "#r5", "#r5"]
        )
        for t, a in pagina.tags:
            if t == "img":
                self.assertEqual(a["src"], "campos/test.png")

    def test_sin_recorte_y_sin_alertas(self):
        r = region(1)
        self.assertEqual(visor._avisos(r, "a.png"), [])
        self.assertIn("fuera de l?mites", visor._avisos(r, None)[0])
        r["diagnostico"]["requiere_revision"] = True
        self.assertTrue(visor._avisos(r, "a.png"))
        html = visor._indice(1, [], [])
        self.assertIn("no contiene regiones", html)
        self.assertNotIn("<input", html)

    @skipUnless(
        find_spec("cv2") and find_spec("numpy"), "Requires local vision packages"
    )
    def test_imagen_real_con_retrato_omitido(self):
        import cv2
        import numpy as np

        base = Path(self.enterContext(TemporaryDirectory()))
        src, evidencia, dest = base / "in.png", base / "in.json", base / "salida"
        src.write_bytes(
            cv2.imencode(".png", np.zeros((12, 12, 3), np.uint8))[1].tobytes()
        )
        fuente = visor._digest(src)
        regiones = [region(1, "retrato"), region(2), region(3, "firma", aviso=True)]
        regiones[2]["bbox"] = [-1, 0, 8, 8]
        pagina = {
            "pdf_page": 1,
            "image_sha256": fuente,
            "dimensiones": [12, 12],
            "regiones": regiones,
            "rapidocr": {"cajas": []},
            "recuperar_omisiones": False,
            "sin_region": {"rapidocr": []},
        }
        doc = {
            "schema": ocr_historico.SCHEMA,
            "profile": "registro_historico",
            "source_sha256": fuente,
            "dpi": None,
            "pages": [pagina],
            "txt_sha256": sha256(ocr_historico._texto(pagina).encode()).hexdigest(),
        }
        doc["evidence_sha256"] = ocr_historico._fingerprint(doc)
        evidencia.write_text(json.dumps(doc), encoding="utf-8")
        visor.crear(src, evidencia, dest, 1)
        html = (dest / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("ref1", html)
        self.assertIn("ref2", html)
        self.assertIn("ref3", html)
        self.assertIn("2 regiones ? 1 con avisos", html)
        self.assertEqual(list(dest.rglob("*.png")), [dest / "renglones/p0001-0002.png"])
        src.write_bytes(b"fuente distinta")
        with self.assertRaisesRegex(ValueError, "original"):
            visor.crear(src, evidencia, base / "otra", 1)
