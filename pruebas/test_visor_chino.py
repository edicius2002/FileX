"""The optional Chinese review is bound to the source and published as one set."""

import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from filex import cli, gpu, mcp, nucleo, ocr, ocr_documental, ocr_pdf, servicio, visor_chino
from filex.confinamiento import Denegado
from pruebas import test_ocr_documental as fixtures


def leer_html(path):
    raw = path.read_text("utf-8")
    return json.loads(raw.split('<script id="data" type="application/json">')[1].split("</script>")[0])


class Visor(TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.tmp / "allowed"
        self.root.mkdir()
        self.src = self.root / "sample.png"
        self.src.write_bytes(fixtures.png())
        self.txt = self.root / "lectura.txt"
        self.doc = self.txt.with_suffix(".json")
        self.html = self.txt.with_suffix(".html")
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = nucleo.FileX(raices_lectura=[str(self.root)])
        self.read = self.enterContext(patch.object(ocr._RegistroChino, "procesar",
                                                   return_value=fixtures.response()))

    def run_ocr(self, **kw):
        return ocr.reconocer(self.fx, str(self.src), str(self.txt), dispositivo="cpu",
                             **({"revision_chino": True} | kw))

    def test_automatic_three_outputs(self):
        log = io.StringIO()
        with redirect_stdout(log):
            result = cli.main(["--raiz", str(self.root), "ocr", str(self.src), str(self.txt),
                               "--revision-chino", "--dispositivo", "cpu", "--json"])
        self.assertEqual(result, 0, log.getvalue())
        meta = json.loads(log.getvalue())
        self.assertEqual(meta["ruta_revision"], str(self.html))
        self.assertNotIn("山水", log.getvalue())
        doc = json.loads(self.doc.read_bytes())
        data = leer_html(self.html)
        self.assertEqual(doc["evidence_sha256"], data["id"])
        self.assertEqual(data["profile"], "chino_auto")
        page, = data["pages"]
        self.assertEqual(meta["alertas_revision"], len(page["alerts"]))
        self.assertEqual(page["order"], doc["pages"][0]["order"])
        text = "\n".join(page["lines"][i] for i in page["order"])
        self.assertEqual(text.encode(), self.txt.read_bytes())
        self.assertEqual(ocr_documental.render(doc), text)
        self.assertEqual(page["headings"], [3])
        self.assertIsNone(page["other"])
        self.assertEqual(self.read.call_count, 1)

    def test_contrast_safe_embedding_and_primary_unchanged(self):
        second = fixtures.response("v6-server")
        second["texto"] = fixtures.LITERAL.replace("春風", "</script><script>alert(1)</script>")
        second["chars"] = len(second["texto"])
        self.read.side_effect = [fixtures.response(), second]
        meta = self.run_ocr(contrastar_chino=True, perfil_documental="chino_moderno")
        self.assertEqual(meta["contraste_chino"], "v6-server")
        self.assertEqual(meta["proveedor_contraste"], "CPUExecutionProvider")
        self.assertEqual(self.txt.read_bytes(), fixtures.LITERAL.encode())
        self.assertNotIn("<script>alert", self.html.read_text("utf-8"))
        page, = leer_html(self.html)["pages"]
        self.assertIn("</script>", page["other"])
        self.assertTrue(any(1 in ids for ids, _ in page["alerts"]))

    def test_mcp_review_contract_and_result(self):
        tools = json.loads(mcp.catalogo_serializado(self.fx))
        props = next(t["inputSchema"]["properties"] for t in tools if t["name"] == "ocr")
        for key in ("revision_chino", "contrastar_chino"):
            self.assertEqual(props[key]["type"], "boolean")
        jobs = servicio.Trabajos(str(self.tmp / "jobs"))
        api = servicio.Servicio(self.fx, jobs)
        self.read.side_effect = [fixtures.response(), fixtures.response("v6-server")]
        ack = api.despachar("ocr", dict(entrada=str(self.src), salida=str(self.txt), dispositivo="cpu",
                                         revision_chino=True, contrastar_chino=True))
        jobs.get(ack["job_id"]).hilo.join(10)
        result = api.job(ack["job_id"], "resultado")
        self.assertEqual(result["estado"], servicio.COMPLETADO)
        self.assertEqual(result["ruta_revision"], str(self.html))
        self.assertEqual(result["ruta_json"], str(self.doc))
        self.assertEqual(result["perfil_documental"], "chino_auto")
        self.assertEqual(result["contraste_chino"], "v6-server")
        self.assertEqual(result["dispositivo_contraste"], "cpu")
        self.assertEqual(result["alertas_revision"], len(leer_html(self.html)["pages"][0]["alerts"]))
        self.assertNotIn("山水", str(result))
        self.assertNotIn("data:image", str(result))

    def test_mcp_invalid_review_rejected_before_admission(self):
        api = servicio.Servicio(self.fx, servicio.Trabajos(str(self.tmp / "jobs")))
        for invalid in (dict(contrastar_chino=True), dict(revision_chino=None),
                        dict(revision_chino=1), dict(revision_chino=True, contrastar_chino="true"),
                        dict(revision_chino=True, salida_json=str(self.tmp / "outside.json")),
                        dict(revision_chino=True, idioma="es"), dict(revision_chino=True, por_filas=True)):
            with self.subTest(invalid=invalid):
                result = api.ocr(str(self.src), str(self.txt), **invalid)
                self.assertIn("error", result)
        self.read.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_collision_before_inference(self):
        self.html.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            self.run_ocr()
        self.read.assert_not_called()
        self.assertEqual(self.html.read_bytes(), b"existing")
        self.assertFalse(self.txt.exists() or self.doc.exists())

    def test_third_link_race_keeps_foreign_output(self):
        link = os.link

        def race(src, dest):
            if Path(dest).suffix == ".html":
                Path(dest).write_bytes(b"other")
            return link(src, dest)

        with patch("filex.ocr_publicacion.os.link", side_effect=race), self.assertRaises(FileExistsError):
            self.run_ocr()
        self.assertEqual(self.html.read_bytes(), b"other")
        self.assertEqual(set(self.root.iterdir()), {self.src, self.html})

    def test_invalid_options_size_and_output_confinement(self):
        for kw in (dict(revision_chino=False, contrastar_chino=True), dict(perfil_documental="otro"),
                   dict(chino_historico="consenso"), dict(por_filas=True), dict(salida_json="")):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.run_ocr(**kw)
        with patch.object(visor_chino, "MAX_IMAGES", 1), self.assertRaises(ValueError):
            self.run_ocr()
        with self.assertRaises(Denegado):
            self.run_ocr(salida_json=str(self.tmp / "outside.json"))
        self.read.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_failure_of_second_reader_publishes_nothing(self):
        self.read.side_effect = [fixtures.response(), ocr.ErrorOCR("sin lector")]
        with self.assertRaises(ocr.ErrorOCR):
            self.run_ocr(contrastar_chino=True)
        self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_changed_raster_rejected(self):
        self.run_ocr()
        self.src.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            visor_chino.crear(self.doc.read_bytes(), [ocr_pdf.Pagina(1, self.src)])

    def test_mixed_range_with_native_and_empty_pages(self):
        pages = [ocr_pdf.Pagina(7, None, "原文\n名稱"), ocr_pdf.Pagina(8, self.src)]
        source = self.root / "input.pdf"
        source.write_bytes(b"%PDF-")
        doc = ocr_documental.Documento(source, "chino_auto", "auto", 200)
        doc.add(pages[0], pages[0].nativo)
        reply = fixtures.response()
        reply["evidencia"].update(boxes=[], lines=0, scores=[])
        doc.add(pages[1], "", "v6", reply)
        data = doc.encode(pages, pages[0].nativo + "\n\f\n")
        html, _ = visor_chino.crear(data, pages)
        self.html.write_bytes(html)
        first, last = leer_html(self.html)["pages"]
        self.assertEqual(first["number"], 7)
        self.assertIsNone(first["image"])
        self.assertEqual(last["number"], 8)
        self.assertEqual(last["lines"], [])
        self.assertTrue(last["alerts"])
        with self.assertRaises(ValueError):
            visor_chino.crear(data, pages[::-1])

    def test_pp_gpu_boundary_and_unrelated_guard(self):
        self.assertEqual(gpu.CHINO_PP_MIN_MIB, int(os.environ.get("GPU_LIBRE_MIN_MIB", "4096")))
        with patch.object(gpu, "Lock"), patch.object(gpu, "vram_libre_mib") as free, \
                patch.object(gpu, "CHINO_PP_MIN_MIB", 4096), patch.object(gpu, "LIBRE_MIN_MIB", 6000):
            free.return_value = 4096
            with ocr._tarjeta(chino_pp=True):
                pass
            with self.assertRaises(gpu.GpuOcupada), ocr._tarjeta():
                self.fail("unrelated GPU task admitted")
            free.return_value = 4095
            with self.assertRaises(gpu.GpuOcupada), ocr._tarjeta(chino_pp=True):
                self.fail("admitted below 4096 MiB")
            with ocr._RegistroChino(vram_libre=free) as reg:
                self.assertEqual(reg.admitir("v6-server", 1).veredicto, "rechazar")
                free.return_value = 4096
                self.assertEqual(reg.admitir("v6-server", 1).veredicto, "admitir")
