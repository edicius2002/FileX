"""OCR desktop acceptance without models, external converters or GPU."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from filex import cli, gpu, ocr, ocr_pdf, sidecar
from filex.escritorio import abrir, procesar
from filex.nucleo import Conversion
from pruebas.test_escritorio import mensaje
from pruebas.test_ocr import lectura, png


class OcrEscritorio(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.root = base / "docs"
        self.root.mkdir()
        self.src = self.root / "imagen.png"
        self.src.write_bytes(png())
        self.enterContext(patch("filex.motores.sondear_todos", return_value=[]))
        self.service = abrir(self.root, self.root, base / "state", "a"*32)
        self.addCleanup(self.service.trabajos.cerrar)
        self.worker = self.enterContext(patch.object(sidecar, "Registro")).return_value.__enter__.return_value
        self.worker.residentes = {}
        self.worker.procesar.return_value = lectura("SECRETO_02")

    def job(self, req):
        start = procesar(req, self.service)["resultado"]
        jid = start["job_id"]
        self.service.trabajos.get(jid).hilo.join(5)
        result = procesar(mensaje("job", job_id=jid, accion="resultado"), self.service)["resultado"]
        self.assertNotEqual(result["estado"], "working")
        for text in ("SECRETO_01", "SECRETO_02"):
            self.assertNotIn(text, json.dumps([start, result]))
            for path in Path(self.service.trabajos.dir).glob("*.json"):
                self.assertNotIn(text, path.read_text(encoding="utf8"))
        return result

    def test_pdf_mixto_respeta_paginas(self):
        pdf = self.root / "mixto.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        dest = self.root / "out.txt"
        reference = self.root / "cli.txt"
        pages = [ocr_pdf.Pagina(2, None, "SECRETO_01"), ocr_pdf.Pagina(3, self.src)]
        with patch.object(ocr_pdf, "preparar", return_value=pages) as render:
            result = self.job(mensaje("ocr", entrada=str(pdf), salida=str(dest),
                                      paginas="2-3", dispositivo="cpu", ppp=180))
            stream = io.StringIO()
            with redirect_stdout(stream):
                rc = cli.main(["--raiz", str(self.root), "ocr", str(pdf), str(reference),
                               "--paginas", "2-3", "--dispositivo", "cpu", "--ppp", "180", "--json"])
        self.assertEqual(rc, 0)
        self.assertEqual(dest.read_bytes(), reference.read_bytes())
        self.assertEqual(dest.read_text(encoding="utf8"), "SECRETO_01\n\f\nSECRETO_02")
        self.assertEqual(result["paginas"], 2)
        self.assertEqual(result["veredicto"], json.loads(stream.getvalue())["veredicto"])
        self.assertTrue(result["texto_nativo"])
        self.assertEqual(render.call_count, 2)
        for call in render.call_args_list:
            self.assertEqual(call.kwargs["limites"], (2, 3))
            self.assertFalse(call.kwargs["forzar_ocr"])
            self.assertEqual(call.kwargs["ppp"], 180)

    def test_cuda_explicita_no_degrada_en_silencio(self):
        dst = self.root / "cuda.txt"
        with patch.object(ocr, "_tarjeta", side_effect=gpu.GpuOcupada("SECRETO_01")):
            result = self.job(mensaje("ocr", entrada=str(self.src), salida=str(dst), dispositivo="cuda"))
            self.assertEqual(result["estado"], "failed")
            self.assertFalse(dst.exists())
            self.worker.procesar.assert_not_called()
            auto = self.job(mensaje("ocr", "auto", entrada=str(self.src), salida=str(dst), dispositivo="auto"))
        self.assertEqual(result["motivo"], "ocr_no_disponible")
        self.assertTrue(auto["alternativa_cpu"])
        self.assertEqual(auto["dispositivo"], "cpu")

    def test_sin_modelos_sigue_convirtiendo(self):
        self.worker.procesar.side_effect = sidecar.ErrorTrabajador("SECRETO_01")
        dst = self.root / "out.txt"
        result = self.job(mensaje("ocr", entrada=str(self.src), salida=str(dst), dispositivo="cpu"))
        self.assertEqual(result["estado"], "failed")
        self.assertFalse(dst.exists())
        with patch.object(self.service.fx, "convertir", return_value=Conversion("a", "b", ok=True)):
            batch = self.job(mensaje("batch", "lote", entradas=[str(self.src)],
                                     formato_destino="webp", directorio_salida=str(self.root)))
        self.assertEqual(batch["convertidos"], 1)
        self.assertEqual(result["motivo"], "ocr_no_disponible")

    def test_inspeccion_sin_cargar_modelos(self):
        info = procesar(mensaje("inspect", ruta=str(self.src)), self.service)["resultado"]
        self.assertEqual(set(info["motores_ocr"]), set(ocr.ENTORNOS))
        self.assertEqual(set(info["perfiles_ocr"]), set(ocr.PERFILES))
        self.assertIn("es", info["idiomas_ocr"])
        self.worker.procesar.assert_not_called()
