"""Opciones locales de los servidores, sin abrir sockets ni requerir el SDK MCP."""

import io
import sys
import unittest
from contextlib import redirect_stderr
from types import SimpleNamespace
from unittest.mock import patch

from filex import api, mcp


class ServicioSolicitado(Exception):
    """Detiene el arranque cuando se han resuelto las opciones del servicio."""


class OpcionesLote(unittest.TestCase):
    def test_rechaza_limites_invalidos_antes_de_crear_filex(self):
        for servidor in (api, mcp):
            for valor in ("0", "5", "1.5"):
                with (
                    self.subTest(servidor=servidor.__name__, valor=valor),
                    patch.object(servidor, "FileX") as filex,
                    redirect_stderr(io.StringIO()) as error,
                ):
                    with self.assertRaises(SystemExit) as salida:
                        servidor.main(["--trabajadores-lote", valor])
                    self.assertEqual(salida.exception.code, 2)
                    self.assertIn("--trabajadores-lote", error.getvalue())
                    filex.assert_not_called()

    def test_arranque_pasa_el_limite_local_al_servicio(self):
        modulos = {
            # Avanza hasta construir el servicio, antes del primer await de E/S.
            "anyio": SimpleNamespace(run=lambda fn, *args: fn(*args).send(None)),
            "mcp": SimpleNamespace(types=None),
            "mcp.types": SimpleNamespace(),
            "mcp.server.lowlevel": SimpleNamespace(Server=None),
            "mcp.server.stdio": SimpleNamespace(stdio_server=None),
        }
        for servidor in (api, mcp):
            for valor in (None, 1, 2, 3, 4):
                args = [] if valor is None else ["--trabajadores-lote", str(valor)]
                with (
                    self.subTest(servidor=servidor.__name__, valor=valor),
                    patch.dict(sys.modules, modulos),
                    patch.object(servidor, "FileX"),
                    patch.object(servidor, "Servicio", side_effect=ServicioSolicitado) as servicio,
                    redirect_stderr(io.StringIO()),
                ):
                    with self.assertRaises(ServicioSolicitado):
                        servidor.main(args)
                    self.assertEqual(servicio.call_args.kwargs.get("trabajadores_lote"),
                                     1 if valor is None else valor)
