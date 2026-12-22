"""R3 · Recursos de los libros al preparar presentaciones."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zipfile

from filex.grafo import Arista, Grafo
from filex.nucleo import FileX
from scripts.matriz_rutas import catalogo


class PlanDePresentacion(unittest.TestCase):
    def test_prefiere_odt_aunque_el_epub_sea_mas_barato(self):
        decision = catalogo().camino("txt", "pptx")
        self.assertIn(decision.camino.formatos, [
            ["txt", "odt", puente, "md", "pptx"] for puente in ("docx", "html")
        ])
        self.assertFalse(decision.aviso)
        rechazados = [(c, motivo) for c, motivo in decision.rechazados if "epub" in c.formatos]
        self.assertTrue(any(c.coste < decision.camino.coste for c, _ in rechazados))
        self.assertEqual({c.formatos[2] for c, _ in rechazados}, {"md", "html", "docx"})
        for _, motivo in rechazados:
            self.assertIn("imágenes", motivo)

    def test_conserva_la_ruta_y_advierte_si_no_cabe_la_alternativa(self):
        g = catalogo()
        for origen in ("txt", "azw3", "mobi"):
            for destino in ("pptx", "odp"):
                with self.subTest(origen=origen, destino=destino):
                    ruta = [origen, "epub", "md", "pptx"]
                    if destino == "odp":
                        ruta.append("odp")
                    limite = 3 if (origen, destino) == ("txt", "pptx") else 4
                    decision = g.camino(origen, destino, max_saltos=limite)
                    self.assertEqual(decision.camino.formatos, ruta)
                    self.assertIn("EPUB de Calibre", decision.aviso)

    def test_el_riesgo_depende_de_ambos_motores_y_del_destino(self):
        for primero, ultimo, destino in (
            ("otro", "doc_pandoc", "pptx"),
            ("doc_calibre", "otro", "pptx"),
            ("doc_calibre", "doc_pandoc", "docx"),
        ):
            with self.subTest(primero=primero, ultimo=ultimo, destino=destino):
                g = Grafo([Arista("txt", "epub", primero),
                           Arista("epub", "md", "doc_pandoc"),
                           Arista("md", destino, ultimo)])
                decision = g.camino("txt", destino)
                self.assertTrue(decision.hay)
                self.assertFalse(decision.aviso)


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class PresentacionEnDocker(unittest.TestCase):
    def test_plan_predeterminado_conserva_secciones_lista_e_importes(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(base / "cache")))
        fx = FileX(raices_lectura=[str(base)])
        for nombre in ("doc_libreoffice", "doc_pandoc", "doc_calibre"):
            if nombre not in fx.motores or not fx.motores[nombre].disponible:
                self.skipTest("falta " + nombre)

        entrada = base / "cuentas.txt"
        salida = base / "cuentas.pptx"
        texto = ("Sección A\n\n1. Café 12,50\n2. Té 7,25\n\n"
                 "Sección B\n\nProducto | Cantidad\nCafé | 13\nTé | 21\n")
        entrada.write_text(texto, encoding="utf-8-sig")
        resultado = fx.convertir(str(entrada), str(salida), timeout=90)
        self.assertTrue(resultado.ok, resultado.motivo)
        self.assertEqual(resultado.camino.formatos[1], "odt")
        ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
        with zipfile.ZipFile(salida) as archivo:
            self.assertEqual([n for n in archivo.namelist() if n.startswith("ppt/slides/slide")
                              and n.endswith(".xml")], ["ppt/slides/slide1.xml"])
            diapo = ET.fromstring(archivo.read("ppt/slides/slide1.xml"))
        obtenido = " ".join("".join(t.text or "" for t in p.iter(ns + "t"))
                           for p in diapo.iter(ns + "p"))
        self.assertEqual(obtenido.split(), texto.split())
