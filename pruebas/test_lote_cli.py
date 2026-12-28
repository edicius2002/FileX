"""CLI batch controls using the production worker and a single engine registry."""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from filex import cli
from filex.nucleo import Conversion, FileX


class LoteCLI(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.out = self.root / "out"
        self.out.mkdir()
        self.probe = self.enterContext(
            patch("filex.motores.sondear_todos", return_value=[])
        )
        self.enterContext(patch("filex.nucleo.barrer_huerfanos", return_value={}))

    def invoke(self, *paths, source="", target="webp", output=None, retries=0):
        args = [
            "--raiz",
            str(self.root),
            "lote",
            target,
            str(output or self.out),
            *paths,
            "--json",
            "--reintentos",
            str(retries),
        ]
        stdout = io.StringIO()
        with (
            patch("sys.stdin", io.StringIO(source)),
            redirect_stdout(stdout),
            redirect_stderr(io.StringIO()),
        ):
            status = cli.main(args)
        return status, json.loads(stdout.getvalue())

    def test_single_conversion_does_not_build_batch_parser(self):
        self.assertNotIn(
            "lote", cli.construir_parser(solo_conversion=True).format_help()
        )
        self.assertIn("lote", cli.construir_parser(solo_lote=True).format_help())

    def test_stdin_preserves_order_spaces_and_all_failed_indices(self):
        names = [f"file {i}.png" for i in range(41)]
        status, data = self.invoke("-", source="\r\n".join(names))
        self.assertEqual(status, 1)
        self.assertEqual(data["fallidos"], 41)
        self.assertEqual([r["indice"] for r in data["fallos"]], list(range(1, 42)))
        self.assertNotIn("file 0.png", str(data["fallos"]))
        self.probe.assert_called_once_with(origen="png")

    def test_retry_reuses_instance_preserves_warnings_and_canonical_target(self):
        ids = []

        def convert(fx, name, out, *_args, **_kwargs):
            ids.append((id(fx), name, Path(out).name))
            if len(ids) == 1:
                return Conversion(name, out, motivo="tiempo_agotado")
            return Conversion(
                name, out, ok=True, saltos=[SimpleNamespace(veredicto="aviso")]
            )

        with patch.object(FileX, "convertir", convert):
            status, data = self.invoke("01.png", "02.tif", target=".jpeg", retries=1)
        self.assertEqual(status, 0)
        self.assertEqual([p[2] for p in ids], ["01.jpg", "01.jpg", "02.jpg"])
        self.assertEqual(len({p[0] for p in ids}), 1)
        self.assertEqual(data["veredictos"]["aviso"], 2)
        self.assertEqual(data["reintentos_realizados"], 1)
        self.probe.assert_called_once_with()

    def test_errors_before_any_motor_call(self):
        saved = self.out / "02.webp"
        saved.write_bytes(b"existing")
        with patch.object(FileX, "convertir") as convert:
            self.assertEqual(self.invoke("01.png", "02.jpg")[0], 1)
            self.assertEqual(self.invoke("01.png", "01.jpg")[0], 2)
            if os.name == "nt":
                self.assertEqual(self.invoke("01.png", "NUL.png")[0], 1)
            self.assertEqual(self.invoke("01.png", target="../webp")[0], 2)
            self.assertEqual(self.invoke("01.png", retries=3)[0], 2)
            self.assertEqual(self.invoke("01.png", output=self.root.parent)[0], 1)
            convert.assert_not_called()
        self.assertEqual(saved.read_bytes(), b"existing")

    def test_partial_failure_keeps_successful_results_in_order(self):
        outcomes = [
            Conversion("uno.png", "uno.webp", ok=True),
            Conversion("dos.png", "dos.webp", motivo="motor_no_disponible"),
            Conversion("tres.png", "tres.webp", ok=True),
        ]
        with patch.object(FileX, "convertir", side_effect=outcomes) as convert:
            status, data = self.invoke("uno.png", "dos.png", "tres.png", retries=2)
        self.assertEqual(status, 1)
        self.assertEqual(convert.call_count, 3)
        self.assertEqual(data["convertidos"], 2)
        self.assertEqual(data["primeras_rutas"], ["uno.webp", "tres.webp"])
        self.assertEqual(
            data["fallos"], [{"indice": 2, "motivo": "motor_no_disponible"}]
        )

    def test_interrupt_requests_cancellation_and_waits_for_cleanup(self):
        worker = Mock()
        worker.join.side_effect = [KeyboardInterrupt, None]
        job = SimpleNamespace(id="job", hilo=worker)
        with (
            patch("filex.servicio.Servicio.batch", return_value={"job_id": job.id}),
            patch("filex.servicio.Trabajos.get", return_value=job),
            patch("filex.servicio.Servicio.job") as cancel,
        ):
            status, data = self.invoke("01.png")
        self.assertEqual(status, 130)
        self.assertIn("cancelado", data["error"])
        cancel.assert_called_once_with(job.id, "cancelar")
        worker.join.assert_called_with()

    def test_empty_source_or_ambiguous_stdin_is_rejected(self):
        for names in (["-"], ["a.png", "-"]):
            with self.assertRaises(SystemExit) as exc:
                self.invoke(*names)
            self.assertEqual(exc.exception.code, 2)
        self.probe.assert_not_called()
