"""Integration tests for opt-in evidence, using only synthetic recognitions."""

from contextlib import nullcontext, redirect_stdout
import hashlib
from importlib.util import find_spec
import io
import json
import os
from pathlib import Path
import tempfile
from threading import Event
from types import SimpleNamespace
from unittest import TestCase, skipUnless
from unittest.mock import patch

from bench.scripts import alineacion_chino, importes_chino, revision_chino
from filex import cli, mcp, nucleo, ocr, ocr_documental, ocr_pdf, ocr_publicacion, servicio, sidecar
from filex import ocr_chino_pp as pp
from filex import evidencia_chino, orientacion_chino, watcher
from filex.confinamiento import Denegado
from pruebas.test_evidencia_chino import png
from pruebas.test_ocr import png as header


def box(x, y=2, w=1, h=6):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


LITERAL = "山水\n春風\n山水\n花開"
BOXES = [box(2), box(5), box(8), box(1, 0, 9, 1.5)]
SCORES = [0.7, None, 0.9, 0.8]


def response(motor="v6", device="cpu"):
    data = dict(boxes=BOXES, lines=4, scores=SCORES, rapidocr="test", opencv="test",
                weights_sha256={k: pp._SHA[v] for k, v in pp.pesos(motor).items()})
    return dict(ok=True, texto=LITERAL, chars=len(LITERAL), dispositivo=device,
                proveedor="CPUExecutionProvider" if device == "cpu" else "CUDAExecutionProvider",
                version="1", modelo="private-model", idioma="multilingüe", evidencia=data)


class WorkerGrid(TestCase):
    @skipUnless(find_spec("cv2") and find_spec("numpy"), "requires the vision environment")
    def test_pixel_grid_reaches_auto_profile_with_tall_cells(self):
        import numpy as np

        image = np.full((160, 160, 3), 255, dtype=np.uint8)
        image[8:153:48, 8:153] = image[8:153, 8:153:48] = 0
        boxes = [box(x, y, 8, 32) for y in (12, 60, 108) for x in (20, 68, 116)]
        result = SimpleNamespace(img=image, boxes=np.array(boxes), scores=None,
                                 txts=["紅花" + str(i + 10) for i in range(9)])
        with patch("importlib.metadata.version", return_value="test"):
            raw = pp._evidencia(result, "v6")
        page = evidencia_chino.adapt(raw, document_id="test", page=1, run_id="worker")
        self.assertEqual(ocr_documental.layout(page, "chino_auto")["view"], "columns")
        guarded = ocr_documental.layout(page, "chino_auto", grid=raw["grid"])
        self.assertEqual(guarded["layout"]["profile"], "table")
        self.assertEqual(guarded["order"], list(range(9)))
        self.assertEqual(evidencia_chino.render(guarded), raw["text"])


class Document(TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.tmp / "allowed"
        self.root.mkdir()
        self.src = self.root / "sample.png"
        self.src.write_bytes(png())
        self.txt = self.root / "out.txt"
        self.data = self.root / "out.json"
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = nucleo.FileX(raices_lectura=[str(self.root)])
        self.read = self.enterContext(patch.object(ocr._RegistroChino, "procesar",
                                                   return_value=response()))
        self.options = dict(dispositivo="cpu", perfil_documental="chino_auto",
                            salida_json=str(self.data))

    def recognize(self, **kw):
        return ocr.reconocer(self.fx, str(self.src), str(self.txt), **(self.options | kw))

    def empty(self):
        self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_cli_replay_and_offline_pilots(self):
        log = io.StringIO()
        with redirect_stdout(log):
            code = cli.main(["--raiz", str(self.root), "ocr", str(self.src), str(self.txt),
                             "--perfil-documental", "chino_registros", "--salida-json", str(self.data),
                             "--dispositivo", "cpu", "--json"])
        self.assertEqual(code, 0, log.getvalue())
        self.assertTrue(self.read.call_args.kwargs["evidencia"])
        self.assertEqual(json.loads(log.getvalue())["ruta_json"], str(self.data))
        self.assertNotIn("山水", log.getvalue())
        doc = json.loads(self.data.read_bytes())
        self.assertEqual(doc["source_sha256"], hashlib.sha256(png()).hexdigest())
        self.assertEqual(ocr_documental.render(doc, original=True), LITERAL)
        self.assertEqual(ocr_documental.render(doc).encode(), self.txt.read_bytes())
        page, = doc["pages"]
        self.assertEqual(page["layout"]["reverse"], [3])
        self.assertEqual(page["order"], [3, 2, 1, 0])
        self.assertTrue(self.txt.read_bytes().startswith("花開".encode()))
        self.assertTrue(orientacion_chino.render(page, page["layout"], headings=True).startswith("開花"))
        self.assertEqual([b["polygon"] for b in page["boxes"]], BOXES)
        self.assertEqual([b["confidence"] for b in page["boxes"]], SCORES)
        self.assertEqual([b["index"] for b in page["boxes"]], list(range(4)))
        self.assertNotIn(str(self.src), str(doc))
        self.read.return_value = response("v6-server")
        self.txt = self.root / "second.txt"
        self.data = self.root / "second.json"
        self.recognize(salida_json=str(self.data), perfil_documental="chino_historico",
                       chino_historico="v6-server")
        server, = json.loads(self.data.read_bytes())["pages"]
        glm = dict(sha256=page["image"]["sha256"], model="glm", text=LITERAL)
        agreement, ledger = alineacion_chino.compare(page, server, glm)
        self.assertTrue(ledger["correlation"]["det"]["same_observed_weights"])
        _, amounts = importes_chino.analyze(page, [dict(first=2, last=0, form="suffix", source="demo")])
        view = revision_chino.prepare(page, png(), [agreement, amounts])
        self.assertEqual(view["order"], page["order"])
        page["order"][1] = 3
        with self.assertRaises(ValueError):
            ocr_documental.render(doc)

    def test_profiles_and_txt_only(self):
        tool, = [t for t in json.loads(mcp.catalogo_serializado(self.fx)) if t["name"] == "ocr"]
        self.assertEqual(tool["inputSchema"]["properties"]["perfil_documental"]["enum"],
                         list(ocr.PERFILES))
        parser = cli.construir_parser()
        for profile in ocr.PERFILES_CHINOS:
            with self.subTest(profile=profile):
                args = parser.parse_args(["ocr", "a.png", "b.txt", "--perfil-documental", profile])
                self.assertEqual(args.perfil_documental, profile)
                info = self.recognize(perfil_documental=profile, salida_json=None)
                self.assertNotIn("ruta_json", info)
                expected = LITERAL if profile in ("chino_moderno", "chino_manuscrito") else "花開\n山水\n春風\n山水"
                self.assertEqual(self.txt.read_bytes(), expected.encode())
                self.txt.unlink()
                self.empty()

    def test_cli_profile_languages_publish_replayable_pairs(self):
        for profile in ocr.PERFILES_CHINOS:
            for language in ("auto", "zh-Hans", "zh-Hant", "zh-Hans+en", "zh-Hant+en"):
                with self.subTest(profile=profile, language=language):
                    log = io.StringIO()
                    with redirect_stdout(log):
                        code = cli.main(["--raiz", str(self.root), "ocr", str(self.src), str(self.txt),
                                         "--dispositivo", "cpu", "--perfil-documental", profile,
                                         "--idioma", language, "--salida-json", str(self.data), "--json"])
                    self.assertEqual(code, 0, log.getvalue())
                    info = json.loads(log.getvalue())
                    self.assertEqual(info["idioma_pedido"], language)
                    self.assertEqual(info["idioma"], "multilingüe")
                    doc = json.loads(self.data.read_bytes())
                    self.assertEqual(doc["profile"], profile)
                    self.assertEqual(doc["requested_language"], language)
                    page, = doc["pages"]
                    self.assertEqual(page["engine"]["variant"], "v6")
                    self.assertEqual(page["engine"]["language"], "multilingüe")
                    self.assertEqual(ocr_documental.render(doc, original=True), LITERAL)
                    self.assertEqual(ocr_documental.render(doc).encode(), self.txt.read_bytes())
                    self.txt.unlink()
                    self.data.unlink()
        self.assertEqual(self.read.call_count, 30)

    def test_explicit_language_keeps_pp_variant_and_rejects_wrong_metadata(self):
        for variant in sidecar.CHINOS_PP:
            options = dict(perfil_documental="chino_registros", chino_historico=variant,
                           idioma="zh-Hant")
            for bad in (dict(idioma="zh-Hant"), dict(idioma=None), dict(proveedor="CUDAExecutionProvider"),
                        dict(proveedor=None), dict(dispositivo="cuda")):
                with self.subTest(variant=variant, bad=bad):
                    self.read.return_value = response(variant) | bad
                    with self.assertRaises(sidecar.ErrorTrabajador):
                        self.recognize(**options)
                    self.empty()
            self.read.return_value = response(variant)
            info = self.recognize(**options)
            self.assertEqual(info["motor"], variant)
            doc = json.loads(self.data.read_bytes())
            self.assertEqual(doc["pages"][0]["engine"]["variant"], variant)
            self.assertEqual(ocr_documental.render(doc).encode(), self.txt.read_bytes())
            self.txt.unlink()
            self.data.unlink()

    def test_profile_rejects_unsupported_languages_before_reading(self):
        for language in ("es", "en", "es+en", "zh", "zh-Hant+es", "multilingüe"):
            with self.subTest(language=language), self.assertRaises(ValueError):
                self.recognize(idioma=language)
        self.read.assert_not_called()
        self.empty()

    def test_explicit_profile_language_in_job_and_watcher(self):
        jobs = servicio.Trabajos(str(self.tmp / "jobs"))
        api = servicio.Servicio(self.fx, jobs)
        options = dict(dispositivo="cpu", perfil_documental="chino_auto", idioma="zh-Hant")
        ack = api.despachar("ocr", dict(options, entrada=str(self.src), salida=str(self.txt),
                                        salida_json=str(self.data)))
        jobs.get(ack["job_id"]).hilo.join(10)
        result = api.job(ack["job_id"], "resultado")
        self.assertEqual(result["estado"], servicio.COMPLETADO)
        self.assertEqual(result["idioma_pedido"], options["idioma"])
        self.assertEqual(result["ruta_json"], str(self.data))
        self.assertNotIn("山水", str(result))
        target = self.root / "watched"
        target.mkdir()
        monitor = watcher.Vigilante(self.fx, [self.root], target, "txt", motor_ocr="rapidocr",
                                    parametros=options, trabajos=jobs, estables=1, cerrojo=False)
        event, = monitor.paso()
        self.assertEqual(event.estado, "convertido")
        self.assertEqual(event.ocr["idioma_pedido"], options["idioma"])
        self.assertEqual((target / "sample.txt").read_bytes(), self.txt.read_bytes())
        self.assertEqual(monitor.paso(), [])
        self.assertEqual(self.read.call_count, 2)

    def test_table_veto_and_unknown_scores(self):
        self.read.return_value["evidencia"].update(grid=dict(crossings=9, columns=3, rows=3),
                                                  scores=None)
        self.recognize()
        page, = json.loads(self.data.read_bytes())["pages"]
        self.assertEqual(page["layout"]["profile"], "table")
        self.assertEqual(self.txt.read_bytes(), LITERAL.encode())
        self.assertTrue(all(b["confidence"] is None for b in page["boxes"]))

    def test_numeric_suffixes_need_stacked_columns_and_keep_all_digits(self):
        self.src.write_bytes(header())
        boxes = [box(12 * x + y % 2, 34 * y, 8, 32) for y in range(4) for x in range(8)]
        expected = [8 * row + col for col in reversed(range(8)) for row in range(4)]
        labels = ["風雪" + str(i) for i in range(32)]
        table = dict(crossings=12, rows=3, columns=4)
        controls = [
            (boxes, labels, None, expected),
            (boxes, labels, table, None),
            (boxes, ["山" + str(i) for i in range(32)], None, None),
            (boxes, ["AB" + str(i) for i in range(31)] + ["山"], None, None),
            (boxes, ["一二" + str(i) for i in range(32)], None, None),
            ([box(1, 4 * i, 18, 2) for i in range(32)], labels, None, None),
            ([box(1, 6 * i, 1, 5) for i in range(32)], labels, None, None),
        ]
        for i, (geometry, words, grid, order) in enumerate(controls):
            with self.subTest(control=i):
                text = "\n".join(words)
                r = response()
                r.update(texto=text, chars=len(text))
                r["evidencia"].update(lines=32, boxes=geometry, scores=None, grid=grid)
                self.read.return_value = r
                self.recognize()
                doc = json.loads(self.data.read_bytes())
                page, = doc["pages"]
                self.assertEqual(ocr_documental.render(doc, original=True), text)
                self.assertEqual(page["order"], order or list(range(32)))
                self.assertEqual(page["view"], "columns" if order else "original")
                self.assertEqual(self.txt.read_bytes(), "\n".join(words[j] for j in page["order"]).encode())
                self.data.unlink()
                self.txt.unlink()

    def test_invalid_options(self):
        for changes in (dict(salida_json="x.txt"), dict(salida_json=True), dict(perfil_documental=None),
                        dict(perfil_documental="chino"), dict(perfil_documental=[]), dict(motor="paddleocr"),
                        dict(chino_historico="v6"), dict(por_filas=True), dict(idioma="es"),
                        dict(perfil_local=True), dict(completar_texto=True), dict(timeout=True),
                        dict(perfil_documental="chino_historico", chino_historico="consenso")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                ocr.validar("x.pdf", "y.txt", **(self.options | changes))
        with self.assertRaises(ValueError):
            watcher.Vigilante(self.fx, str(self.root), str(self.tmp), "txt",
                              motor_ocr="rapidocr", parametros=self.options)
        self.read.assert_not_called()

    def test_service_rejects_before_admission(self):
        jobs = servicio.Trabajos(str(self.tmp / "jobs"))
        api = servicio.Servicio(self.fx, jobs)
        with patch.object(jobs, "nuevo") as create:
            for options in (dict(salida_json=str(self.tmp / "forbidden.json")),
                            dict(salida_json=None), dict(perfil_documental=None),
                            dict(chino_historico=None), dict(paginas=None)):
                self.assertIn("error", api.ocr(str(self.src), str(self.txt), **(self.options | options)))
            create.assert_not_called()
        with self.assertRaises(Denegado):
            self.recognize(salida_json=str(self.tmp / "forbidden.json"))
        self.read.assert_not_called()
        self.empty()

    def test_private_data_excluded_from_job_summary(self):
        result = ocr.reconocer_trabajo(self.fx, str(self.src), str(self.txt), self.options, 30)
        self.assertEqual(result["ruta_json"], str(self.data))
        self.assertEqual(result["ruta_salida"], str(self.txt))
        for private in ("山水", "private-model", "boxes", "weights", "layout", "confidence"):
            self.assertNotIn(private, str(result))

    def test_bad_evidence_and_size_limit(self):
        for changes in (dict(lines=3), dict(scores=[0.4]), dict(scores=[0, 1, None, float("nan")]),
                        dict(boxes=[None] * 4), dict(boxes=[box(100)] * 4), dict(weights_sha256={})):
            self.read.return_value = response()
            self.read.return_value["evidencia"].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ocr.ErrorOCR):
                self.recognize()
            self.empty()
        self.read.return_value = response()
        with patch.object(ocr_documental, "MAX_JSON", 50), self.assertRaises(ocr.ErrorOCR):
            self.recognize()
        self.empty()

    def test_json_reservation_and_existing_file(self):
        self.assertTrue(nucleo._reservar_destino(str(self.data)))
        try:
            with self.assertRaises(ocr.ErrorOCR):
                self.recognize()
        finally:
            nucleo._soltar_destino(str(self.data))
        self.data.write_bytes(b"sentinel")
        with self.assertRaises(FileExistsError):
            self.recognize()
        self.assertEqual(self.data.read_bytes(), b"sentinel")
        self.assertFalse(self.txt.exists())
        self.read.assert_not_called()
        self.data.unlink()
        self.recognize()

    def test_no_clobber_on_second_link(self):
        link = os.link

        def race(src, dst):
            # Linux publishes via /proc/self/fd/<directory fd>/out.json.
            if dst.resolve() == self.data:
                self.assertTrue(self.txt.exists())
                dst.write_bytes(b"sentinel")
            link(src, dst)

        with patch.object(os, "link", race), self.assertRaises(FileExistsError):
            self.recognize()
        self.assertEqual(self.data.read_bytes(), b"sentinel")
        self.assertEqual(set(self.root.iterdir()), {self.src, self.data})

    def test_cancellation_after_first_link(self):
        with patch.object(ocr.invocacion, "hilo_cancelado", side_effect=self.txt.exists):
            with self.assertRaises(InterruptedError):
                self.recognize()
        self.empty()

    def test_cancellation_after_both_links(self):
        with patch.object(ocr.invocacion, "hilo_cancelado", side_effect=self.data.exists):
            with self.assertRaises(InterruptedError):
                self.recognize()
        self.empty()

    def test_protocol_bounds_and_cancel(self):
        worker = sidecar.Trabajador("v6", "cpu")
        for wire in (b'{"ok":true}', b'{"ok":"\xff"}\n', b"x" * (8 * 1024 * 1024) + b"\n"):
            worker.proc = SimpleNamespace(stdout=io.BytesIO(wire))
            self.assertIsNone(worker._leer_linea(1, evidencia=True))
        release = Event()
        worker.proc = SimpleNamespace(stdout=SimpleNamespace(readline=lambda _: release.wait(3)))
        with patch.object(ocr.invocacion, "hilo_cancelado", return_value=True), patch.object(
                worker, "matar", side_effect=release.set) as stop:
            with self.assertRaises(InterruptedError):
                worker._leer_linea(2, evidencia=True)
            stop.assert_called_once()
        worker.proc = None

    def test_wrong_pdf_interval(self):
        self.src = self.root / "sample.pdf"
        self.src.write_bytes(b"%PDF-1.4")
        with patch.object(ocr_pdf, "preparar", return_value=[ocr_pdf.Pagina(3, None, "Native")]):
            with self.assertRaises(ocr.ErrorOCR):
                self.recognize(paginas="3-4")
        self.assertFalse(self.txt.exists())
        self.assertFalse(self.data.exists())

    def test_blank_scan(self):
        self.read.return_value.update(texto="", chars=0)
        self.read.return_value["evidencia"].update(boxes=[], lines=0, scores=None)
        self.recognize()
        doc = json.loads(self.data.read_bytes())
        self.assertEqual(ocr_documental.render(doc), "")
        self.assertEqual(doc["pages"][0]["boxes"], [])
        self.assertEqual(self.txt.read_bytes(), b"")

    def test_staged_tampering(self):
        verify = ocr_publicacion._verify

        def damage(stream, data):
            if data.startswith(b"{"):
                stream.seek(0)
                stream.write(b"!")
            verify(stream, data)

        with patch.object(ocr_publicacion, "_verify", damage), self.assertRaises(ValueError):
            self.recognize()
        self.empty()

    def test_pdf_page_numbers_native_and_device_retry(self):
        self.src = self.root / "sample.pdf"
        self.src.write_bytes(b"%PDF-1.4")
        pages = [ocr_pdf.Pagina(3, None, "Native"), ocr_pdf.Pagina(4, self.root / "sample.png")]
        self.read.side_effect = [sidecar.ErrorTrabajador("private error"), response()]
        with patch.object(ocr_pdf, "preparar", return_value=pages), patch.object(
                ocr, "_tarjeta", return_value=nullcontext("")):
            self.recognize(paginas="3-4", dispositivo="auto", ppp=144)
        self.assertEqual(self.read.call_count, 2)
        doc = json.loads(self.data.read_bytes())
        native, scan = doc["pages"]
        self.assertEqual([native["pdf_page"], scan["pdf_page"]], [3, 4])
        self.assertIsNone(native["boxes"][0]["polygon"])
        self.assertEqual(scan["image"]["dpi"], [144, 144])
        self.assertEqual(ocr_documental.render(doc, original=True), "Native\n\f\n" + LITERAL)
        self.assertEqual(ocr_documental.render(doc).encode(), self.txt.read_bytes())
