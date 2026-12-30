"""Quick migration checks without a production engine."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class Rapido(unittest.TestCase):
    def test_no_acepta_archivo_faltante_adicional_o_distinto(self):
        from bench.migracion.rapido import cotejar
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            expected = sha256(b"control").hexdigest()
            targets = [folder / "1.webp", folder / "2.webp"]
            targets[0].write_bytes(b"control")
            with self.assertRaises(ValueError):
                cotejar(folder, targets, expected)
            targets[1].write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                cotejar(folder, targets, expected)
            targets[1].write_bytes(b"control")
            cotejar(folder, targets, expected)
            (folder / "extra").touch()
            with self.assertRaises(ValueError):
                cotejar(folder, targets, expected)

    def test_comparacion_exige_mismos_controles_motor_y_carga(self):
        from bench.migracion.rapido import comparar
        from bench.migracion.latencia import CONTROLES
        base = dict(nivel="L1", lote=10, repeticiones=3, controles=list(CONTROLES),
                    entrada_sha256="in", salida_sha256="out", motor="imagemagick",
                    python="3.13", plataforma="Windows", mediana_ms={"lote": 10})
        candidate = dict(base, mediana_ms={"lote": 8})
        self.assertEqual(comparar(base, candidate)["lote"], -20)
        for field, value in (("nivel", "L0"), ("controles", []), ("lote", 50), ("motor", "v2"),
                             ("salida_sha256", "changed"), ("mediana_ms", {"lote": float("nan")})):
            with self.subTest(field=field), self.assertRaises(ValueError):
                comparar(base, dict(candidate, **{field: value}))

    def test_limites_de_cli_antes_de_crear_informe(self):
        import contextlib
        import io
        from bench.migracion.rapido import main
        with TemporaryDirectory() as tmp:
            report = Path(tmp) / "result.json"
            for options in (["--lote", "51"], ["--lote", "0"], ["--segundos", "601"],
                            ["--segundos", "0"]):
                with self.subTest(options=options), contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        main(["L1", "--salida", str(report), *options])
                    self.assertEqual(error.exception.code, 2)
                    self.assertFalse(report.exists())
