"""A process that only knows the parent job can cancel both active batch engines."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

from filex import cerrojo, invocacion
from filex.nucleo import Conversion, FileX
from filex.servicio import Servicio, Trabajos


# Each real engine announces that it is running. The release file is only
# touched during teardown, so a successful cancellation must stop the process.
MOTOR = """
from pathlib import Path
import sys, time
ready, release = map(Path, sys.argv[1:])
ready.touch()
deadline = time.monotonic() + 60
while not release.exists() and time.monotonic() < deadline:
    time.sleep(0.05)
"""

CANCELAR = """
import json, sys
from filex.servicio import Servicio, Trabajos
remote = Servicio(object(), Trabajos(sys.argv[1]))
print(json.dumps(remote.job(sys.argv[2], "cancelar")))
"""


class MotorSintetico(FileX):
    def __init__(self, root):
        self.confinamiento = None
        self.root = root
        self.starts = []
        self.results = []

    def convertir(self, entrada, salida, *args, **kwargs):
        self.starts.append(entrada)
        marker = self.root / (Path(entrada).stem + ".ready")
        # A Windows venv launcher can outlive or mask the actual engine PID.
        python = getattr(sys, "_base_executable", sys.executable) if os.name == "nt" else sys.executable
        result = invocacion.ejecutar(
            [python, "-B", "-S", "-c", MOTOR, str(marker), str(self.root / "release")],
            timeout=60,
        )
        self.results.append(result)
        return Conversion(entrada, salida, ok=False, motivo=result.motivo)


class LoteEntreProcesos(unittest.TestCase):
    def test_cancelar_el_lote_detiene_ambos_motores_y_no_lanza_mas(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, FILEX_MANDO="1"))
        out = root / "out"
        out.mkdir()
        inputs = [str(root / f"{i}.png") for i in range(6)]
        for path in inputs:
            Path(path).touch()
        fx = MotorSintetico(root)
        directory = str(root / "jobs")
        service = Servicio(fx, Trabajos(directory), trabajadores_lote=2)
        jid = service.batch(inputs, str(out), "webp")["job_id"]
        thread = service.trabajos.get(jid).hilo
        try:
            deadline = time.monotonic() + 15
            while thread.is_alive() and time.monotonic() < deadline:
                if len(list(root.glob("*.ready"))) == 2 and invocacion.en_vuelo() >= 2:
                    break
                time.sleep(0.025)
            else:
                self.fail(f"Expected two concurrent synthetic engines, got {fx.starts}")

            # The child receives only the shared store and the parent id.
            reply = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", "-c", CANCELAR, directory, jid],
                cwd=Path(__file__).resolve().parents[1],
                env=dict(os.environ, FILEX_CERROJO_DIR=cerrojo.directorio()),
                capture_output=True, timeout=20, check=True,
            )
            self.assertEqual(json.loads(reply.stdout)["via"], "entre procesos")
            # Windows may fall back to proc.kill() after waiting on each child.
            thread.join(2 * invocacion.TIMEOUT_MATAR + 15)
            self.assertFalse(thread.is_alive(), "Cancellation did not finish the batch")
            self.assertEqual(len(fx.starts), 2, fx.starts)
            self.assertEqual(len(fx.results), 2)
            for result in fx.results:
                self.assertTrue(result.cancelado)
                self.assertFalse(result.agotado)
                self.assertNotIn(result.rc, (None, 0))
            saved = Servicio(object(), Trabajos(directory)).job(jid, "resultado")
            self.assertEqual(saved["estado"], "cancelled", saved)
            self.assertEqual(saved["convertidos"], 0)
            self.assertEqual(list(out.iterdir()), [])
        finally:
            (root / "release").touch()
            thread.join(10)
