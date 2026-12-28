"""Independent synthetic controls for source pilots and a standalone FileX install."""

import base64
import hashlib
import io
import json
import os
import struct
import sys
import time
import zlib
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from importlib import metadata
from importlib.util import find_spec
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import FunctionTestCase, SkipTest, TestCase, skipUnless
from unittest.mock import Mock, patch


def rect(x, y, w=8, h=32):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


def png(shade=180):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", 128, 96, 8, 0, 0, 0, 0)
    pixels = (b"\0" + bytes([shade]) * 128) * 96
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(pixels))
        + chunk(b"IEND", b"")
    )


def page(lines, boxes, variant="v6-small", image=None, **extra):
    from bench.scripts.evidencia_chino import adapt

    row = dict(
        text="\n".join(lines),
        boxes=boxes,
        variant=variant,
        sha256=hashlib.sha256(image or png()).hexdigest(),
        **extra,
    )
    return adapt(row, document_id="audit", page=7, run_id=variant)


class Harness(TestCase):
    def test_requires_immutable_revision(self):
        from bench.scripts.auditoria_chino import snapshot

        for mutable in ("HEAD", "working-tree", "5335885~1", "--help"):
            with self.assertRaises(ValueError):
                snapshot(mutable, None)

    def test_invalid_permutations_never_get_scores(self):
        from bench.scripts.auditoria_chino import positions

        self.assertEqual(
            positions([1, 2, 0], [0, 1, 2]), {"correct": 0, "total": 3, "inversions": 2, "pairs": 3}
        )
        for invalid in ([0, 0, 2], [0, 1], [0, 1, 3], [False, 1, 2]):
            with self.assertRaises(ValueError):
                positions(invalid, [0, 1, 2])

    def test_skips_and_failures_cannot_pass_or_echo_details(self):
        from bench.scripts.auditoria_chino import suite

        for error in (AssertionError(CANARY), SkipTest(CANARY)):

            def fail(error=error):
                raise error

            with patch("unittest.TestLoader.loadTestsFromNames", return_value=FunctionTestCase(fail)):
                report = suite(["synthetic"])
            self.assertFalse(report["ok"])
            self.assertNotIn(CANARY, json.dumps(report))
        self.assertFalse(suite([])["ok"])


class Pilots(TestCase):
    def test_columns_by_identity_across_detector_orders(self):
        from bench.scripts import orientacion_chino as layout
        from bench.scripts.orden_chino_columnas import orden_columnas

        # Physical positions in reading order, with lower boxes further right.
        boxes = [rect(74, 1), rect(76, 32), rect(24, 1), rect(25, 32)]
        lines = ["風雪", "霜雲", "風雪", "星月"]
        for perm in permutations(range(4)):
            shuffled = [boxes[i] for i in perm]
            data = page([lines[i] for i in perm], shuffled)
            before = deepcopy(data)
            expected = [perm.index(i) for i in range(4)]
            self.assertEqual(orden_columnas(shuffled), expected)
            plan = layout.select_region(data)
            self.assertEqual(plan["profile"], "vertical_rtl")
            self.assertEqual(plan["order"], expected)
            self.assertEqual(layout.render(data, plan), "\n".join(lines))
            self.assertEqual(data, before)

    def test_default_heading_is_literal(self):
        from bench.scripts import orientacion_chino as layout

        lines = ["雨星風", "春風", "秋雨", "白雲"]
        data = page(lines, [rect(5, 0, 90, 14), *(rect(x, 25) for x in (82, 48, 10))])
        plan = layout.select_region(data)
        self.assertEqual(layout.render(data, plan), "\n".join(lines))
        self.assertEqual(layout.render(data, plan, headings=True).splitlines()[0], lines[0][::-1])
        self.assertEqual(data["boxes"][0]["literal"], lines[0])

    def test_no_vertical_trigger(self):
        from bench.scripts import orientacion_chino as layout

        wide = [rect(5, y, 100, 12) for y in (1, 22, 43)]
        for lines, boxes in [
            (["圖書測試", "積雪與風", "橋樑試驗"], wide),
            (["Fila 8", "12,75", "玉"], [rect(4, 0), rect(44, 0), rect(82, 0)]),
            (["12"], [rect(15, 15)]),
            (["月"], [None]),
            ([], []),
            (["FLORA", "星月", "白雲"], [rect(1, 3), rect(88, 3), rect(44, 3)]),
        ]:
            data = page(lines, boxes)
            plan = layout.select_region(data)
            self.assertNotEqual(plan["profile"], "vertical_rtl")
            self.assertEqual(plan["reverse"], [])
            self.assertEqual(plan["order"], list(range(len(lines))))
            self.assertEqual(layout.render(data, plan), "\n".join(lines))

    def test_lossless_replay_and_invalid_views(self):
        from bench.scripts.evidencia_chino import render

        lines = [" 𠀀 ", "", " 𠀀 ", "e\u0301"]
        boxes = [rect(5, 3), None, rect(25, 6), rect(65, 3)]
        scores = [0, None, 1, 0.125]
        original = deepcopy(boxes)
        data = page(lines, boxes, scores=scores)
        boxes[0][0][0] = -1
        restored = json.loads(json.dumps(data, allow_nan=False))
        for i, item in enumerate(restored["boxes"]):
            self.assertEqual(
                (item["index"], item["literal"], item["polygon"], item["confidence"]),
                (i, lines[i], original[i], scores[i]),
            )
            self.assertIsNone(item["character_confidence"])
        self.assertEqual(render(restored, original=True), "\n".join(lines))
        for bad in ([1, 1, 2, 3], [False, 1, 2, 3], [0, 1, 2], [0, 1, 2, 4]):
            with self.assertRaises(ValueError):
                render(dict(restored, order=bad))
        for values in ([1], [0, 1, 0, float("nan")], [0, -1, 0, 0]):
            with self.assertRaises(ValueError):
                page(lines, original, scores=values)

    def test_order_omission_and_text_only_disagreement(self):
        from bench.scripts.alineacion_chino import compare

        lines = ["field-A", "field-B", "field-C"]
        boxes = [rect(x, 6) for x in (92, 53, 10)]
        data = page(lines, boxes)
        before = deepcopy(data)
        peer = page(lines[1::-1], boxes[1::-1], "v6-server")
        glm = {"model": "glm", "sha256": data["image"]["sha256"], "text": "field-X\nfield-B\nfield-C"}
        sidecar, report = compare(data, peer, glm)
        self.assertFalse(report["correlation"]["independent_votes"])
        self.assertNotIn("glm", report["positions"])
        self.assertEqual(report["comparisons"]["v6-server"]["order"]["original"]["inversions"], 1)
        self.assertTrue(
            any(a["kind"] == "unassigned" and a["indices"] == [2] for a in sidecar["alerts"])
        )
        self.assertTrue(any(a["kind"] == "ambiguous_text" for a in sidecar["alerts"]))
        self.assertFalse(any(a["kind"] == "literal" for a in sidecar["alerts"]))
        distinct = ["field-A", "mountain", "sky"]
        sidecar, _ = compare(
            page(distinct, boxes),
            page(distinct, boxes, "v6-server"),
            dict(glm, text="field-X\nmountain\nsky"),
        )
        changes = [a for a in sidecar["alerts"] if a["kind"] == "literal"]
        self.assertEqual(len(changes), 1)
        self.assertNotIn("other_regions", changes[0]["details"])
        self.assertEqual([a["literal"] for a in changes[0]["alternatives"]], ["A", "X"])
        self.assertTrue(all(a["confidence"] is None for a in changes[0]["alternatives"]))
        self.assertEqual(data, before)
        with self.assertRaises(ValueError):
            compare(data, peer, dict(glm, sha256="1" * 64))

    def test_ambiguous_total_and_search_limit(self):
        from bench.scripts.importes_chino import analyze

        for count in (2, 13):
            data = page([f"L{i}捐式拾元" for i in range(count)], [rect(9 * i, 3) for i in range(count)])
            before = deepcopy(data)
            choices = {str(i): {"values": [10, 30], "source": "fixture"} for i in range(count)}
            scope = {
                "first": 0,
                "last": count - 1,
                "form": "marked",
                "source": "fixture",
                "proposals": choices,
                "total": {"expected": 10 * count + 20, "source": "fixture"},
            }
            _, disabled = analyze(data, [scope])
            self.assertEqual(disabled["alerts"], [])
            sections, sidecar = analyze(data, [scope], enabled=True)
            for i, entry in enumerate(sections[0]["entries"]):
                self.assertEqual(
                    (entry["index"], entry["literal"], entry["value"], entry["status"]),
                    (i, "式拾元", None, "unreviewed"),
                )
            (total,) = [a for a in sidecar["alerts"] if a["kind"] == "amount.total"]
            result = total["details"]
            self.assertEqual(result["state"], "multiple" if count == 2 else "incomplete")
            self.assertEqual(len(result["solutions"]), 2 if count == 2 else 0)
            self.assertEqual(data, before)


class Vision(TestCase):
    @skipUnless(find_spec("cv2") and find_spec("numpy"), "OpenCV and NumPy required")
    def test_real_grid_overrides_tall_cells(self):
        import numpy as np

        from bench.scripts import orientacion_chino as layout

        image = np.full((160, 160), 255, dtype=np.uint8)
        image[8:153:48, 8:153] = image[8:153, 8:153:48] = 0
        boxes = [rect(x, y) for y in (12, 60, 108) for x in (20, 68, 116)]
        data = page(["紅花"] * len(boxes), boxes)
        self.assertEqual(layout.select_region(data)["profile"], "vertical_rtl")
        plan = layout.select_region(data, grid=layout.inspect_grid(image))
        self.assertEqual(plan["profile"], "table")
        self.assertEqual(plan["order"], list(range(9)))

    @skipUnless(find_spec("PIL"), "Pillow required")
    def test_selective_cache_and_correction_binding(self):
        from bench.scripts import revision_chino as review

        temp = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.object(review, "ROOT", Path(temp).resolve()))
        data = page(["X", "Y", "Z"], [rect(x, 1) for x in (12, 44, 88)])
        before = deepcopy(data)
        binding = review.prepare(data, png())["binding"]
        alert = {
            "indices": [0, 1, 2],
            "status": "unreviewed",
            "kind": "fixture",
            "reason": "contrast",
            "alternatives": [],
        }
        alerts = [dict(schema=review.ALERTS, alerts=[alert], **binding)]
        decision = {"at": "2026-01-01T00:00:00Z", "reviewer": "demo", "reason": "fixture"}
        decisions = [
            dict(decision, index=0, status="accepted", correction=None),
            dict(decision, index=1, status="corrected", correction="review-only"),
        ]
        history = dict(
            binding, decisions=decisions, schema=review.REVIEW, revision_id="a" * 32, parent_id=None
        )
        reader = Mock(return_value={"source": "demo", "literal": "alternate", "confidence": None})
        for model, turn, hit in [("a", 0, False), ("a", 0, True), ("b", 0, False), ("b", 90, False)]:
            output = review.reread(
                data,
                png(),
                alerts,
                history,
                reader=reader,
                model_sha256=model * 64,
                config={"turn": turn},
            )
            (issue,) = output["alerts"]
            self.assertEqual((issue["indices"], issue["details"]["cache_hit"]), ([2], hit))
        self.assertEqual(reader.call_count, 3)
        self.assertEqual(data, before)
        with self.assertRaises(ValueError):
            review.prepare(data, png(80), alerts, history)
        with self.assertRaises(ValueError):
            review.prepare(dict(data, order=[1, 0, 2]), png(), alerts, history)
        with self.assertRaises(ValueError):
            review.prepare(data, png(), alerts, dict(history, decisions=decisions * 2))
        for path in Path(temp).glob(".filex-cache/reread-*.json"):
            path.write_text("{}", encoding="utf8")
        with self.assertRaises(ValueError):
            review.reread(
                data, png(), alerts, history, reader=reader, model_sha256="b" * 64, config={"turn": 90}
            )
        self.assertEqual(reader.call_count, 3)


CANARY = "AUDIT_CONTENT_753"
OPTIONS = {"dispositivo": "cpu", "chino_historico": "consenso"}


def sdk2():
    try:
        return metadata.version("mcp").startswith("2.")
    except metadata.PackageNotFoundError:
        return False


class Installed(TestCase):
    """Exercise public surfaces with only the OCR worker and engine discovery replaced."""

    def setUp(self):
        from filex import ocr, servicio
        from filex.nucleo import FileX

        self.tmp = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.root = self.tmp / "allowed"
        self.root.mkdir()
        self.src = self.root / "audit.png"
        self.src.write_bytes(png())
        self.dst = self.root / "audit.txt"
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.tmp)))
        self.fx = FileX(raices_lectura=[str(self.root)])
        self.jobs = servicio.Trabajos(str(self.tmp / "jobs"))
        self.service = servicio.Servicio(self.fx, self.jobs)
        self.reader = self.enterContext(
            patch.object(ocr._RegistroChino, "procesar", side_effect=self.read)
        )

    def read(self, motor, path, *, dispositivo, **kwargs):
        self.assertEqual(dispositivo, "cpu")
        return {
            "ok": True,
            "texto": CANARY + "-" + motor,
            "dispositivo": "cpu",
            "proveedor": "cpu" if motor == "glm" else "CPUExecutionProvider",
            "modelo": motor,
            "idioma": "multilingüe",
            "ms": 1,
            "version": "demo",
        }

    def private(self, obj):
        value = json.dumps(obj, ensure_ascii=False)
        for token in (
            CANARY,
            base64.b64encode(CANARY.encode()).decode()[:20],
            base64.b64encode(png()).decode()[:32],
        ):
            self.assertNotIn(token, value)

    def tearDown(self):
        self.assertEqual(self.src.read_bytes(), png())
        for path in (self.tmp / "jobs").rglob("*.json"):
            self.private(json.loads(path.read_bytes()))

    def test_cli_default_and_consensus(self):
        from filex import cli

        for flags, variant in [([], "v6"), (["consenso"], "consenso")]:
            dst = self.root / (variant + ".txt")
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = cli.main(
                    [
                        "--raiz",
                        str(self.root),
                        "ocr",
                        str(self.src),
                        str(dst),
                        "--dispositivo",
                        "cpu",
                        "--chino-historico",
                        *flags,
                        "--json",
                    ]
                )
            self.assertEqual(code, 0)
            info = json.loads(out.getvalue())
            self.private([info, err.getvalue()])
            self.assertEqual(info["chino_historico"], variant)
            self.assertEqual(dst.read_bytes(), (CANARY + "-v6").encode())
        self.assertEqual(
            [call.args[0] for call in self.reader.call_args_list], ["v6", "v6", "v6-server", "glm"]
        )

    def job(self):
        result = self.service.despachar(
            "ocr", dict(entrada=str(self.src), salida=str(self.dst), **OPTIONS)
        )
        self.private(result)
        token = result["job_id"]
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            status = self.service.despachar("job", {"accion": "resultado", "job_id": token})
            self.private(status)
            if status["estado"] != "working":
                return status
            time.sleep(0.02)
        self.fail("OCR job timeout")

    def test_job_success_and_no_clobber(self):
        status = self.job()
        self.assertTrue(status["ok"])
        self.assertEqual(status["ruta_salida"], str(self.dst))
        self.assertEqual(status["paginas_con_discrepancias"], [1])
        self.assertEqual(self.dst.read_bytes(), (CANARY + "-v6").encode())
        self.dst.write_bytes(b"unchanged")
        self.assertFalse(self.job()["ok"])
        self.assertEqual(self.dst.read_bytes(), b"unchanged")
        self.assertEqual(self.reader.call_count, 3)

    def test_job_error_and_no_partial_publication(self):
        from filex import sidecar

        self.reader.side_effect = sidecar.ErrorTrabajador(CANARY)
        self.assertFalse(self.job()["ok"])
        self.assertTrue(self.reader.called)
        self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_admission_limits_and_confinement(self):
        from filex import ocr

        for dpi in (72, 400):
            ocr.validar("a.pdf", "a.txt", ppp=dpi, paginas="5-104", **OPTIONS)
        for invalid in [
            {"ppp": 71},
            {"ppp": 401},
            {"ppp": True},
            {"paginas": "1-101"},
            {"timeout": 0},
            {"timeout": float("nan")},
            {"por_filas": True},
        ]:
            with self.assertRaises(ValueError):
                ocr.validar("a.pdf", "a.txt", **OPTIONS, **invalid)
        with patch.object(self.jobs, "nuevo") as start:
            for path in [self.tmp / "outside.txt", self.root / "wrong.pdf"]:
                result = self.service.despachar(
                    "ocr", dict(entrada=str(self.src), salida=str(path), **OPTIONS)
                )
                self.assertIn("error", result)
                self.assertFalse(path.exists())
            start.assert_not_called()
        self.reader.assert_not_called()

    def test_optional_fields_when_advertised(self):
        from filex import cli, mcp, ocr

        (schema,) = [
            tool["inputSchema"]
            for tool in json.loads(mcp.catalogo_serializado(self.fx))
            if tool["name"] == "ocr"
        ]
        for field in ("perfil_documental", "salida_json"):
            self.assertEqual(field in schema["properties"], field in ocr.OPCIONES)
        if "perfil_documental" in ocr.OPCIONES:
            choices = schema["properties"]["perfil_documental"]["enum"]
            self.assertEqual(
                set(choices),
                {
                    "chino_moderno",
                    "chino_historico",
                    "chino_registros",
                    "chino_manuscrito",
                    "chino_mixto",
                    "chino_auto",
                    "historico_auto",
                    "registro_historico",
                    "manuscrito_latino",
                    "tabla_historica",
                    "documento_mixto",
                    "formulario_historico",
                },
            )
            for profile in choices:
                args = cli.construir_parser().parse_args(
                    ["ocr", "a.png", "a.txt", "--perfil-documental", profile]
                )
                self.assertEqual(args.perfil_documental, profile)
                ocr.validar("a.png", "a.txt", perfil_documental=profile, dispositivo="cpu")
            with self.assertRaises(ValueError):
                ocr.validar("a.png", "a.txt", perfil_documental="unknown")
        if "salida_json" in ocr.OPCIONES:
            with patch.object(self.jobs, "nuevo") as start:
                for path in [self.src, self.dst, self.tmp / "outside.json"]:
                    response = self.service.despachar(
                        "ocr",
                        {
                            "entrada": str(self.src),
                            "salida": str(self.dst),
                            "salida_json": str(path),
                            "dispositivo": "cpu",
                            "chino_historico": "v6",
                        },
                    )
                    self.assertIn("error", response)
                    self.assertFalse(self.dst.exists())
                start.assert_not_called()

    def test_watcher_consumes_source_once(self):
        from filex.watcher import Vigilante

        dest = self.root / "out"
        dest.mkdir()
        watcher = Vigilante(
            self.fx,
            [self.root],
            dest,
            "txt",
            motor_ocr="rapidocr",
            trabajos=self.jobs,
            parametros=OPTIONS.copy(),
            estables=1,
            recursivo=True,
            cerrojo=False,
            coherencia=False,
        )
        (event,) = watcher.paso()
        self.assertEqual(event.estado, "convertido")
        self.assertEqual(event.ocr["chino_historico"], "consenso")
        self.private([event.ocr, event.motivo])
        self.assertEqual((dest / "audit.txt").read_bytes(), (CANARY + "-v6").encode())
        self.assertEqual(watcher.paso(), [])
        self.assertEqual(self.reader.call_count, 3)

    @skipUnless(sdk2(), "MCP SDK 2.x required for stdio")
    def test_wire_and_catalog(self):
        import anyio
        from mcp.client.session import ClientSession
        from mcp.client.stdio import StdioServerParameters, stdio_client

        import filex
        from filex import mcp

        def schema(tools):
            (value,) = [t["inputSchema"] for t in tools if t["name"] == "ocr"]
            return value

        catalog = schema(json.loads(mcp.catalogo_serializado(self.fx)))
        self.assertEqual(
            catalog["properties"]["chino_historico"]["enum"],
            ["v6", "v6-server", "v5-mobile", "glm", "tonggu", "consenso"],
        )
        env = {
            "PATH": str(self.tmp),
            "PYTHONPATH": str(Path(filex.__file__).resolve().parents[1]),
            "FILEX_CACHE_DIR": str(self.tmp),
            "TMP": str(self.tmp),
            "TEMP": str(self.tmp),
            "TMPDIR": str(self.tmp),
            "PYTHONNOUSERSITE": "1",
            "CUDA_VISIBLE_DEVICES": "",
        }
        if os.name == "nt":
            env["SystemRoot"] = os.environ["SystemRoot"]
        server = StdioServerParameters(
            command=sys.executable,
            cwd=self.tmp,
            env=env,
            args=["-B", "-X", "utf8", "-m", "filex.mcp", "--raiz", str(self.root)],
        )
        # Keep the live transport away from inference even if admission changes.
        src = self.root / "invalid.pdf"
        src.write_text(CANARY, encoding="utf8")
        self.dst.write_bytes(b"prior")

        log = self.enterContext(open(os.devnull, "w"))

        async def check():
            with anyio.fail_after(60):
                async with stdio_client(server, errlog=log) as pipes, ClientSession(*pipes) as client:
                    init = await client.initialize()
                    self.assertEqual(init.server_info.version, filex.__version__)
                    listing = await client.list_tools()
                    tools = listing.model_dump(by_alias=True, exclude_none=True)["tools"]
                    self.assertEqual(schema(tools), catalog)
                    args = dict(entrada=str(src), salida=str(self.dst), **OPTIONS)
                    bad = await client.call_tool("ocr", dict(args, ppp=401))
                    self.assertTrue(bad.is_error)
                    self.private(bad.model_dump(mode="json"))
                    response = await client.call_tool("ocr", args)
                    self.private(response.model_dump(mode="json"))
                    token = json.loads(response.content[0].text)["job_id"]
                    while True:
                        result = await client.call_tool("job", {"job_id": token, "accion": "resultado"})
                        self.private(result.model_dump(mode="json"))
                        body = json.loads(result.content[0].text)
                        if body["estado"] != "working":
                            break
                        await anyio.sleep(0.025)
                    self.assertEqual(body["motivo"], "el destino ya existe")
                    self.assertFalse(body["ok"])

        anyio.run(check)
        self.assertEqual(self.dst.read_bytes(), b"prior")
