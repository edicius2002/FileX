"""CLI batch experiment invariants, independent of psutil and ImageMagick."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class Lotes(unittest.TestCase):
    def test_posiciones_equilibradas_sin_calentamiento(self):
        from bench.migracion.lotes import calendario
        entries = list(calendario())
        self.assertEqual(len(entries), 21)
        self.assertEqual(entries[:3], [(4, 0, 1), (4, 0, 2), (4, 0, 4)])
        for n in (10, 50):
            turns = [[w for size, r, w in entries if size == n and r == i] for i in (1, 2, 3)]
            for group in turns + list(zip(*turns)):
                self.assertCountEqual(group, (1, 2, 4))

    def test_exige_estado_orden_y_todos_los_archivos(self):
        from bench.migracion.lotes import validar
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            targets = [out / f"{i}.webp" for i in reversed(range(10))]
            for path in targets:
                path.write_bytes(b"control")
            digest = sha256(b"control").hexdigest()
            first = list(map(str, targets[:5]))
            data = dict(n=10, convertidos=10, fallidos=0, fallos=[], veredictos={"ok": 10},
                        estado="completed", ms=123, primeras_rutas=first, directorio_salida=tmp)
            validar(data, out, targets, digest)
            for bad in (dict(n=9), dict(estado="failed"), dict(fallidos=1), dict(ms=-1),
                        dict(primeras_rutas=first[::-1]), dict(veredictos={"ok": 10, "aviso": 1})):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    validar({**data, **bad}, out, targets, digest)
            targets[-1].write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                validar(data, out, targets, digest)
            targets[-1].unlink()
            with self.assertRaises(ValueError):
                validar(data, out, targets, digest)

    def test_informe_excluye_calentamientos_y_conserva_picos(self):
        from bench.migracion.lotes import calendario, resumen
        rows = [dict(n=n, ronda=i, trabajadores=w, pared_ms=i*10 if i else 500, trabajo_ms=i*5,
                     rss_bytes=i*100, ram_libre_bytes=4*2**30, cpu_libre_pct=10, muestras=5)
                for n, i, w in calendario()]
        result = resumen(rows)
        self.assertEqual(len(result), 6)
        self.assertEqual(result[0]["pared_ms"], 20)
        self.assertEqual(result[0]["trabajo_ms"], 10)
        self.assertEqual(result[0]["rss_bytes"], 300)
        for bad in (rows[1:], rows[::-1], rows[:-1] + [dict(rows[-1], ram_libre_bytes=1024)]):
            with self.assertRaises(ValueError):
                resumen(bad)

    def test_no_sobrescribe_informe_existente(self):
        from bench.migracion.lotes import main
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.json"
            path.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                main(["--salida", str(path)])
            self.assertEqual(path.read_bytes(), b"keep")

    def test_no_lanza_cli_sin_tiempo_o_reserva_de_ram(self):
        from types import SimpleNamespace
        from bench.migracion.lotes import ejecutar
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for gb, deadline in ((2, float("inf")), (4, 0)):
                telemetry = SimpleNamespace(virtual_memory=lambda: SimpleNamespace(available=gb * 2**30))
                with self.subTest(gb=gb), self.assertRaises(RuntimeError):
                    ejecutar(telemetry, root, root / str(gb), [], deadline)
