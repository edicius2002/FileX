"""Additional installed-profile probes, separate from the frozen baseline checks.

Run from a disposable installation as described in ocr-chinese-audit-4b.md.
The live MCP test uses a local CPU v6 worker on a generated PNG.
"""

import hashlib
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

import filex
from filex import nucleo, ocr, ocr_chino_pp, ocr_documental, ocr_publicacion, watcher

SITE = Path.cwd() / "site"
PROFILES = (
    "chino_auto",
    "chino_moderno",
    "chino_historico",
    "chino_mixto",
    "chino_manuscrito",
    "chino_registros",
)
MARKER = "AUDIT 64132"
PROFILE = {"dispositivo": "cpu", "perfil_documental": "chino_auto"}


def reading(motor, path, *, dispositivo, evidencia=False, **kwargs):
    text = MARKER + "\n\n" + MARKER
    result = {
        "ok": True,
        "texto": text,
        "dispositivo": dispositivo,
        "idioma": "multilingüe",
        "proveedor": "CPUExecutionProvider",
        "version": "demo",
        "modelo": "demo-reader",
    }
    if evidencia:
        result["evidencia"] = {
            "lines": 3,
            "rapidocr": "demo",
            "opencv": "demo",
            "scores": [0, None, 0.85],
            "boxes": [[[10, y], [100, y], [100, y + 15], [10, y + 15]] for y in (10, 50, 90)],
            "weights_sha256": {k: ocr_chino_pp._SHA[v] for k, v in ocr_chino_pp.pesos(motor).items()},
        }
    return result


class Profiles(TestCase):
    def setUp(self):
        self.assertTrue(Path(filex.__file__).resolve().is_relative_to(SITE))
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory(dir=Path.cwd())))
        self.root = self.base / "input"
        self.root.mkdir()
        self.src = self.root / "sample.png"
        self.image = Path("audit.png").read_bytes()
        self.src.write_bytes(self.image)
        self.txt = self.root / "result.txt"
        self.data = self.root / "result.json"
        self.options = dict(PROFILE, salida_json=str(self.data))
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = nucleo.FileX(raices_lectura=[str(self.root)])
        self.read = self.enterContext(patch.object(ocr._RegistroChino, "procesar", side_effect=reading))

    def tearDown(self):
        self.assertEqual(self.src.read_bytes(), self.image)

    def recognize(self, **changes):
        return ocr.reconocer(self.fx, str(self.src), str(self.txt), **(self.options | changes))

    def verify_pair(self):
        self.assertEqual(set(self.root.iterdir()), {self.src, self.data, self.txt})
        doc = json.loads(self.data.read_bytes())
        self.assertEqual(doc["schema"], "filex.ocr-document/1")
        self.assertEqual(doc["source_sha256"], hashlib.sha256(self.image).hexdigest())
        self.assertEqual(doc["txt_sha256"], hashlib.sha256(self.txt.read_bytes()).hexdigest())
        self.assertEqual(ocr_documental.render(doc).encode(), self.txt.read_bytes())
        (page,) = doc["pages"]
        self.assertEqual(page["image"]["sha256"], doc["source_sha256"])
        boxes = page["boxes"]
        self.assertTrue(boxes)
        ids = list(range(len(boxes)))
        self.assertEqual([b["index"] for b in boxes], ids)
        self.assertEqual(sorted(page["order"]), ids)
        self.assertEqual(
            "\n".join(boxes[i]["literal"] for i in page["order"]).encode(), self.txt.read_bytes()
        )
        self.assertEqual(
            ocr_documental.render(doc, original=True), "\n".join(b["literal"] for b in boxes)
        )
        boxes[0]["literal"] += "!"
        with self.assertRaises(ValueError):
            ocr_documental.render(doc)
        return boxes

    def test_profile_languages(self):
        failures = []
        for profile in PROFILES:
            for language in ("auto", "zh-Hans", "zh-Hant", "zh-Hans+en", "zh-Hant+en"):
                ocr.validar(str(self.src), str(self.txt), perfil_documental=profile, idioma=language)
                try:
                    self.recognize(perfil_documental=profile, idioma=language)
                except ValueError as exc:
                    self.assertEqual(set(self.root.iterdir()), {self.src})
                    failures.append((profile, language, str(exc)))
                else:
                    boxes = self.verify_pair()
                    self.assertEqual([b["confidence"] for b in boxes], [0, None, 0.85])
                    self.assertEqual(self.txt.read_text("utf8"), MARKER + "\n\n" + MARKER)
                    self.txt.unlink()
                    self.data.unlink()
        self.assertFalse(failures, f"{len(failures)}/30 rejected after validation, first {failures[:1]}")

    def test_legacy_language(self):
        ocr.reconocer(
            self.fx,
            str(self.src),
            str(self.txt),
            dispositivo="cpu",
            chino_historico="v6",
            idioma="zh-Hant",
        )
        self.assertEqual(self.txt.read_text("utf8"), MARKER + "\n\n" + MARKER)

    def test_publish_collisions_and_io_errors(self):
        link = os.link
        for target in (self.txt, self.data):
            for mode in ("before", "during", "io"):
                with self.subTest(path=target.name, mode=mode):
                    if mode == "before":
                        target.write_bytes(b"original")

                    def publish(src, dst, mode=mode, target=target):
                        if Path(dst).name == target.name:
                            if mode == "during":
                                target.write_bytes(b"original")
                            if mode == "io":
                                raise OSError("simulated volume error")
                        link(src, dst)

                    with (
                        patch.object(os, "link", publish),
                        self.assertRaises(OSError if mode == "io" else FileExistsError),
                    ):
                        self.recognize()
                    if mode != "io":
                        self.assertEqual(target.read_bytes(), b"original")
                        target.unlink()
                    self.assertEqual(set(self.root.iterdir()), {self.src})
        self.recognize()
        self.verify_pair()

    def test_verification_error_after_both_links(self):
        verify = ocr_publicacion._verify

        def fail(stream, data):
            verify(stream, data)
            if self.txt.exists() and self.data.exists() and data.startswith(b"{"):
                raise ValueError("simulated final verification error")

        with (
            patch.object(ocr_publicacion, "_verify", fail),
            self.assertRaisesRegex(ValueError, "simulated"),
        ):
            self.recognize()
        self.assertEqual(set(self.root.iterdir()), {self.src})
        self.recognize()
        self.verify_pair()

    def test_watcher_restart_and_fixed_json_refusal(self):
        target = self.root / "output"
        memory = self.base / "memory.json"
        args = [
            "--raiz",
            str(self.root),
            "--vigilar",
            str(self.root),
            "--salida",
            str(target),
            "--destino",
            "txt",
            "--ocr",
            "rapidocr",
            "--memoria",
            str(memory),
            "--estables",
            "1",
            "--ciclos",
            "1",
            "--sin-cerrojo",
            "--json",
            "--params",
        ]
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            self.assertEqual(watcher.main([*args, json.dumps(self.options)]), 2)
            self.read.assert_not_called()
            for _ in range(2):
                self.assertEqual(watcher.main([*args, json.dumps(PROFILE)]), 0)
        event = json.loads(out.getvalue())
        self.assertEqual(event["ocr"]["perfil_documental"], "chino_auto")
        self.assertNotIn(MARKER, out.getvalue())
        self.assertEqual((target / "sample.txt").read_text("utf8"), MARKER + "\n\n" + MARKER)
        self.assertFalse(self.data.exists())
        self.read.assert_called_once()

    def test_real_stdio(self):
        tmp = str(self.base)
        env = dict(
            os.environ,
            PATH=tmp,
            TMP=tmp,
            TEMP=tmp,
            TMPDIR=tmp,
            FILEX_CACHE_DIR=tmp,
            PYTHONPATH=str(SITE),
            PYTHONDONTWRITEBYTECODE="1",
            CUDA_VISIBLE_DEVICES="",
            HF_HUB_OFFLINE="1",
            PYTHONNOUSERSITE="1",
        )
        server = StdioServerParameters(
            command=sys.executable,
            cwd=self.base,
            env=env,
            args=["-B", "-X", "utf8", "-m", "filex.mcp", "--raiz", str(self.root)],
        )
        log = self.enterContext(open(os.devnull, "w"))
        args = dict(self.options, entrada=str(self.src), salida=str(self.txt))
        responses = []

        async def check():
            with anyio.fail_after(150):
                async with stdio_client(server, errlog=log) as pipes, ClientSession(*pipes) as client:
                    await client.initialize()
                    listing = (await client.list_tools()).model_dump(by_alias=True)
                    (schema,) = [t["inputSchema"] for t in listing["tools"] if t["name"] == "ocr"]
                    self.assertEqual(set(schema["properties"]), {"entrada", "salida", *ocr.OPCIONES})
                    for key in schema["properties"]:
                        invalid = await client.call_tool("ocr", args | {key: None})
                        self.assertTrue(invalid.is_error, key)
                        self.assertEqual(set(json.loads(invalid.content[0].text)), {"error"})
                        responses.append(invalid.model_dump_json())
                    for success in (True, False):
                        request = await client.call_tool("ocr", args)
                        responses.append(request.model_dump_json())
                        job = json.loads(request.content[0].text)["job_id"]
                        while True:
                            reply = await client.call_tool("job", {"job_id": job, "accion": "resultado"})
                            responses.append(reply.model_dump_json())
                            status = json.loads(reply.content[0].text)
                            if status["estado"] != "working":
                                break
                            await anyio.sleep(0.25)
                        self.assertEqual(status["ok"], success)
                        if success:
                            self.assertEqual(
                                (status["ruta_salida"], status["ruta_json"]),
                                (str(self.txt), str(self.data)),
                            )
                            self.verify_pair()
                            pair = self.txt.read_bytes(), self.data.read_bytes()
                        else:
                            self.assertEqual(status["motivo"], "el destino ya existe")
                            self.assertEqual(pair, (self.txt.read_bytes(), self.data.read_bytes()))

        anyio.run(check)
        records = list((self.base / "filex-trabajos").glob("*.json"))
        self.assertEqual(len(records), 2)
        responses.extend(p.read_text("utf8") for p in records)
        doc = json.loads(self.data.read_bytes())
        for token in (
            MARKER,
            self.txt.read_text("utf8"),
            "polygon",
            "literal",
            "confidence",
            "weights_sha256",
            "image_sha256",
            doc["txt_sha256"],
            doc["source_sha256"],
        ):
            self.assertFalse(any(token in response for response in responses))


if __name__ == "__main__":
    main(verbosity=2)
