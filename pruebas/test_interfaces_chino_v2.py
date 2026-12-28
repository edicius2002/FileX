"""Chinese V2 options stay aligned across CLI, MCP catalog and job admission."""

import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from filex import cli, mcp, nucleo, ocr, servicio


class InterfacesV2(TestCase):
    def setUp(self):
        tmp = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.root = tmp / "allowed"
        self.root.mkdir()
        self.src = str(self.root / "scan.pdf")
        Path(self.src).touch()
        self.txt = str(self.root / "scan.txt")
        self.book = str(self.root / "scan.libro.txt")
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = nucleo.FileX(raices_lectura=[str(self.root)])
        self.jobs = servicio.Trabajos(str(tmp / "jobs"))
        self.api = servicio.Servicio(self.fx, self.jobs)

    def test_shared_options(self):
        parser = cli.construir_parser()
        args = ["ocr", self.src, self.txt]
        defaults = parser.parse_args(args)
        self.assertIsNone(defaults.chino_v2)
        self.assertIsNone(defaults.giro_chino)
        catalog = json.loads(mcp.catalogo_serializado(self.fx))
        spec = next(tool["inputSchema"] for tool in catalog if tool["name"] == "ocr")
        self.assertEqual(spec["required"], ["entrada", "salida"])
        for key, values in (
            ("chino_v2", ocr.CHINO_V2),
            ("giro_chino", ocr.GIROS_CHINO),
        ):
            self.assertEqual(spec["properties"][key]["enum"], list(values))
            self.assertEqual(spec["properties"][key]["type"], "string")
            for value in values:
                parsed = parser.parse_args([*args, "--" + key.replace("_", "-"), value])
                self.assertEqual(getattr(parsed, key), value)

    def test_cli_book_path_and_timeout(self):
        metadata = {
            "veredicto": "ok",
            "motor": "txtwrite",
            "dispositivo": "cpu",
            "paginas": [{}],
            "caracteres": 42,
            "aviso": "",
            "ruta_libro": self.book,
            "chino_v2": "libro",
            "giro_chino": "90",
        }
        for extra, expected in (([], 600.0), (["--timeout", "19"], 19.0)):
            with (
                patch.object(ocr, "reconocer", return_value=metadata) as reader,
                redirect_stdout(io.StringIO()) as output,
            ):
                status = cli.main(
                    [
                        "--raiz",
                        str(self.root),
                        "ocr",
                        self.src,
                        self.txt,
                        "--chino-v2",
                        "libro",
                        "--giro-chino",
                        "90",
                        *extra,
                    ]
                )
            self.assertEqual(status, 0)
            self.assertIn(self.book, output.getvalue())
            self.assertEqual(reader.call_args.kwargs["chino_v2"], "libro")
            self.assertEqual(reader.call_args.kwargs["giro_chino"], "90")
            self.assertEqual(reader.call_args.kwargs["timeout"], expected)

    def test_v2_job_only_publishes_metadata(self):
        metadata = {
            "veredicto": "ok",
            "motor": "v6",
            "dispositivo": "cpu",
            "paginas": [{"texto": "private-text"}],
            "caracteres": 12,
            "aviso": "",
            "motivo_alternativa": "",
            "chino_v2": "libro-medio",
            "giro_chino": "auto",
            "ruta_libro": self.book,
            "libro": "private-alternative",
        }
        with patch.object(ocr, "reconocer", return_value=metadata) as reader:
            ack = self.api.despachar(
                "ocr",
                {
                    "entrada": self.src,
                    "salida": self.txt,
                    "chino_v2": "libro-medio",
                    "giro_chino": "auto",
                },
            )
            self.jobs.get(ack["job_id"]).hilo.join(10)
        result = self.api.job(ack["job_id"], "resultado")
        self.assertEqual(result["estado"], servicio.COMPLETADO)
        self.assertEqual(reader.call_args.kwargs["timeout"], 600.0)
        for key in ("chino_v2", "giro_chino", "ruta_libro"):
            self.assertEqual(result[key], metadata[key])
        self.assertNotIn("private-", json.dumps(result))

    def test_invalid_requests_never_queue(self):
        bad = [
            {"chino_v2": "otro"},
            {"chino_v2": None},
            {"giro_chino": "0"},
            {"chino_v2": "medio", "giro_chino": 90},
            {"chino_v2": "rapido", "giro_chino": "45"},
            {"chino_v2": "medio", "revision_chino": True, "contrastar_chino": True},
            {"chino_v2": "libro", "chino_historico": "v6"},
            {"chino_v2": "libro", "perfil_documental": "chino_moderno"},
        ]
        with patch.object(self.jobs, "nuevo") as admit:
            for options in bad:
                with self.subTest(options=options):
                    self.assertIn("error", self.api.ocr(self.src, self.txt, **options))
            admit.assert_not_called()

    def test_book_confined_with_and_without_review(self):
        self.assertEqual(ocr.ruta_libro(self.txt), self.book)
        with patch.object(self.jobs, "nuevo") as admit:
            for mode in ("libro", "libro-medio"):
                for review in (False, True):
                    with patch.object(
                        self.fx,
                        "validar",
                        side_effect=lambda src, dst: dst != self.book,
                    ) as check:
                        error = self.api.ocr(
                            self.src, self.txt, chino_v2=mode, revision_chino=review
                        )
                    self.assertEqual(error, self.api._denegado())
                    self.assertEqual(check.call_args.args, (self.src, self.book))
                    self.assertEqual(check.call_count, 4 if review else 2)
            admit.assert_not_called()
