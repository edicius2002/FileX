"""Parallel batches retain collision handling, failure indices and cancellation."""

import io
import json
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

from filex import cli
from filex.nucleo import Conversion, FileX


class ParallelBatches(unittest.TestCase):
    def test_unstarted_items_are_not_counted_as_converted(self):
        cancelled = {
            "n": 10,
            "convertidos": 1,
            "veredictos": {"ok": 1},
            "fallos": [],
            "primeras_rutas": ["1.webp"],
        }
        merged = cli._resumen_grupos([cancelled], "out", 0)
        self.assertEqual(merged["convertidos"], 1)
        self.assertEqual(merged["n"], 10)

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch("filex.motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos", return_value={}))

    def run_batch(self, names, workers=2):
        argv = [
            "--raiz",
            str(self.root),
            "lote",
            "webp",
            str(self.root),
            *names,
            "--json",
            "--trabajadores",
            str(workers),
            "--reintentos",
            "1",
        ]
        with redirect_stdout(io.StringIO()) as stream, redirect_stderr(io.StringIO()):
            status = cli.main(argv)
        return status, json.loads(stream.getvalue())

    def test_ordered_indices_and_retry(self):
        active = threading.Barrier(2, timeout=5)
        names = [f"{i}.png" for i in range(1, 11)]
        attempts = []

        def convert(name, output, *args, **kwargs):
            attempts.append(name)
            if name in names[:2]:
                active.wait()
            if name == "6.png" and attempts.count(name) == 1:
                return Conversion(name, output, motivo="tiempo_agotado")
            return Conversion(name, output, ok=name not in {"2.png", "5.png", "10.png"})

        with patch.object(FileX, "convertir", side_effect=convert):
            code, data = self.run_batch(names)
        self.assertEqual(code, 1)
        self.assertEqual(data["n"], 10)
        self.assertEqual(data["convertidos"], 7)
        self.assertEqual(data["fallidos"], 3)
        self.assertEqual(data["reintentos_realizados"], 1)
        self.assertEqual([f["indice"] for f in data["fallos"]], [2, 5, 10])
        self.assertEqual(
            [Path(p).stem for p in data["primeras_rutas"]], ["1", "3", "4", "6", "7"]
        )

    def test_unsupported_inputs_and_collisions_never_run(self):
        with patch.object(FileX, "convertir") as convert:
            self.assertEqual(self.run_batch(["a.png", "a.jpg"])[0], 2)
            self.assertEqual(self.run_batch(["a.png", "b.pdf"])[0], 2)
            self.assertEqual(self.run_batch(["a.webp"])[0], 2)
            for count in (0, 5):
                with self.assertRaises(SystemExit):
                    self.run_batch(["a.png"], count)
            convert.assert_not_called()

    def test_interrupt_cancels_all_workers(self):
        jobs = [SimpleNamespace(id=i, hilo=Mock()) for i in range(2)]
        jobs[0].hilo.join.side_effect = [KeyboardInterrupt, None]
        with (
            patch(
                "filex.servicio.Servicio.batch",
                side_effect=[{"job_id": j.id} for j in jobs],
            ),
            patch("filex.servicio.Trabajos.get", side_effect=jobs),
            patch("filex.servicio.Servicio.job") as cancel,
        ):
            self.assertEqual(self.run_batch(["a.png", "b.png"])[0], 130)
        self.assertEqual(
            cancel.call_args_list, [call(0, "cancelar"), call(1, "cancelar")]
        )
        for job in jobs:
            job.hilo.join.assert_called_with()
