"""La caché es prescindible. El informe de confianza nunca amplía el catálogo."""

import contextlib
import copy
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from filex import cli, perfiles
from filex.grafo import Arista, NOMINAL, REAL, SIN_SONDEAR
from filex.motores import FFmpeg
from filex.nucleo import FileX


def _medir(fx, motor, *, timeout, pares):
    puntos = ("1_firma", "2_flujos", "3_propiedades", "4_pedido", "4_alfa", "5_escritura")
    return {p: dict(veredicto="ok", motivo="", cobertura=dict.fromkeys(puntos, True),
                    ms=20.0, bytes=512, rc=0, muestra="muestra.wav") for p in pares}


class Perfiles(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.base)))
        binario = self.base / "ffmpeg"
        binario.write_bytes(b"version 1")
        self.motor = m = FFmpeg()
        m.ruta = str(binario)
        m.version = "1"
        m.aristas = [Arista("wav", d, m.nombre, build=m.build) for d in ("mp3", "flac")]
        with patch("filex.nucleo._motores.sondear_todos", return_value=[m]), \
                patch("filex.nucleo.barrer_huerfanos"):
            self.fx = FileX()
        self.medir = self.enterContext(patch("filex.certificacion.certificar", side_effect=_medir))

    def procesar(self, **kwargs):
        return perfiles.procesar(self.fx, [self.motor], **kwargs)

    def test_segunda_ejecucion_reutiliza_y_repetir_fuerza(self):
        self.procesar()
        r = self.procesar()["motores"]["ffmpeg"]
        self.assertEqual((r["evaluadas"], r["reutilizadas"]), (0, 2))
        self.medir.assert_called_once()
        self.procesar(repetir=True)
        self.assertEqual(self.medir.call_count, 2)
        perfiles.aplicar(self.motor)
        self.assertEqual([a.estado for a in self.motor.aristas], [REAL, REAL])

    def test_solo_se_reintenta_el_fallo_y_un_error_no_inhabilita(self):
        for veredicto, estado in [("fallo", NOMINAL), ("error", SIN_SONDEAR)]:
            with self.subTest(veredicto=veredicto):
                m = copy.deepcopy(self.motor)
                datos = self.procesar(repetir=True)
                datos["motores"]["ffmpeg"]["aristas"]["wav>mp3"].update(
                    veredicto=veredicto, bytes=0, motivo="prueba", rc=1, cobertura={})
                self.procesar(importar=datos)
                perfiles.aplicar(m)
                self.assertEqual(m.aristas[0].estado, estado)
                self.assertEqual(m.aristas[1].estado, REAL)
                self.procesar()
                self.assertEqual(self.medir.call_args.kwargs["pares"], {"wav>mp3"})

    def test_importar_sin_ejecutar_solo_si_coincide_todo(self):
        base = self.procesar()
        self.medir.reset_mock()
        perfil = base["motores"]["ffmpeg"]
        for k in perfil["entorno"]:
            con_cambios = copy.deepcopy(base)
            con_cambios["motores"]["ffmpeg"]["entorno"][k] = "distinto"
            with self.subTest(k=k), self.assertRaises(ValueError):
                self.procesar(importar=con_cambios)
        r = self.procesar(importar=base)["motores"]["ffmpeg"]
        self.assertTrue(all(f["importada"] for f in r["aristas"].values()))
        self.medir.assert_not_called()

    def test_cambio_de_ejecutable_sin_cambio_de_version(self):
        self.procesar()
        Path(self.motor.ruta).write_bytes(b"binario recompilado")
        perfiles.aplicar(self.motor)
        self.assertFalse(self.motor.certificados)
        self.assertEqual(self.procesar()["motores"]["ffmpeg"]["evaluadas"], 2)

    def test_un_perfil_del_grafo_anterior_no_se_aplica_ni_se_sobrescribe(self):
        actual = perfiles._comunes()
        with patch.object(perfiles, "_comunes", return_value={**actual, "grafo": "anterior"}):
            self.procesar()
        perfiles.aplicar(self.motor)
        self.assertFalse(self.motor.certificados)
        self.assertEqual([a.estado for a in self.motor.aristas], [SIN_SONDEAR] * 2)
        self.assertEqual(self.procesar()["motores"]["ffmpeg"]["evaluadas"], 2)
        perfiles.aplicar(self.motor)
        self.assertEqual([a.estado for a in self.motor.aristas], [REAL] * 2)
        self.assertEqual(len(list(self.base.glob("ffmpeg-*.json"))), 2)

    def test_completar_solo_mide_los_motores_incompatibles(self):
        otro = copy.deepcopy(self.motor)
        otro.nombre = "otro"
        motores = [self.motor, otro]
        datos = perfiles.procesar(self.fx, motores)
        otro.version = "2"
        self.medir.reset_mock()
        with tempfile.TemporaryDirectory() as otra, patch.dict(os.environ, FILEX_CACHE_DIR=otra):
            with self.assertRaises(ValueError):
                perfiles.procesar(self.fx, motores, importar=datos)
            self.assertFalse(list(Path(otra).glob("*.json")))
            r = perfiles.procesar(self.fx, motores, importar=datos, completar=True)["motores"]
        self.medir.assert_called_once()
        self.assertEqual(self.medir.call_args.args[1], "otro")
        self.assertEqual(r["ffmpeg"]["evaluadas"], 0)
        self.assertEqual(r["otro"]["evaluadas"], 2)
        self.assertTrue(r["ffmpeg"]["aristas"]["wav>flac"]["importada"])
        self.assertFalse(r["otro"]["aristas"]["wav>flac"]["importada"])

    def test_informe_truncado_o_ajeno_no_sustituye_una_medicion(self):
        for caso in ("par", "bytes", "omitida", "sin_contrato"):
            datos = self.procesar()
            filas = datos["motores"]["ffmpeg"]["aristas"]
            if caso == "par":
                filas["wav>exe"] = filas.pop("wav>mp3")
            elif caso == "bytes":
                filas["wav>mp3"]["bytes"] = 0
            elif caso == "omitida":
                filas["wav>mp3"]["veredicto"] = "omitida"
            else:
                filas["wav>mp3"]["cobertura"] = {}
            with self.subTest(caso=caso), self.assertRaises(ValueError):
                self.procesar(importar=datos)
        self.medir.assert_called_once()

    def test_cache_corrupta_o_sin_permisos_no_rompe_registro(self):
        (self.base / "otro-abc.json").write_text("{}", encoding="utf-8")
        with patch.object(perfiles, "entorno") as entorno:
            perfiles.aplicar(self.motor)
            entorno.assert_not_called()
        self.procesar()
        ruta = next(self.base.glob("ffmpeg-*.json"))
        ruta.write_bytes(b"{{")
        perfiles.aplicar(self.motor)
        self.assertFalse(self.motor.certificados)
        with patch.object(perfiles, "leer", side_effect=PermissionError):
            perfiles.aplicar(self.motor)
            self.assertFalse(self.motor.certificados)

    def test_rechaza_mediciones_contradictorias_sin_sustituir_la_cache(self):
        original = self.procesar()
        ruta = next(self.base.glob("*.json"))
        previa = ruta.read_bytes()
        cobertura = original["motores"]["ffmpeg"]["aristas"]["wav>mp3"]["cobertura"]
        for cambio in ({"rc": False}, {"rc": 0.0}, {"fecha": "sin fecha"},
                       {"fecha": "2026-12-22"}, {"muestra": "muestra.mp4"},
                       {"veredicto": "ok_parcial"}, {"veredicto": "aviso", "motivo": ""},
                       {"veredicto": "fallo"}, {"motivo": "\ud800"},
                       {"cobertura": {"1_firma": True}},
                       {"cobertura": cobertura | {"4_pedido": "false"}},
                       {"cobertura": cobertura | {"4_alfa": False}}):
            datos = copy.deepcopy(original)
            datos["motores"]["ffmpeg"]["aristas"]["wav>mp3"].update(cambio)
            with self.subTest(cambio=cambio):
                with self.assertRaises(ValueError):
                    self.procesar(importar=datos)
                self.assertEqual(ruta.read_bytes(), previa)
        self.medir.assert_called_once()

    def test_acepta_parciales_y_avisos_con_cobertura_real(self):
        datos = self.procesar()
        filas = datos["motores"]["ffmpeg"]["aristas"]
        filas["wav>mp3"]["veredicto"] = "ok_parcial"
        filas["wav>mp3"]["cobertura"]["4_pedido"] = False
        filas["wav>flac"].update(veredicto="aviso", motivo="A6")
        r = self.procesar(importar=datos)["motores"]["ffmpeg"]
        self.assertEqual(r["resumen"], {"ok_parcial": 1, "aviso": 1})
        self.medir.assert_called_once()

    def test_rechaza_json_ambiguo_y_numero_de_esquema_booleano(self):
        ruta = self.base / "ambiguo.json"
        for raw in ('{"a":{"b":1,"b":2}}', '{"a":NaN}', '{"a":Infinity}', '{"a":1e999}'):
            ruta.write_text(raw, encoding="utf-8")
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                perfiles.leer(ruta)
        datos = self.procesar()
        for campo in (datos, datos["motores"]["ffmpeg"]["entorno"]):
            with patch.dict(campo, esquema=True), self.assertRaises(ValueError):
                self.procesar(importar=datos)

    def test_raiz_no_se_confunde_con_el_primer_nombre_de_la_forma_corta(self):
        with patch.object(cli, "FileX", return_value=self.fx), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["--raiz", ".", "certificar"]), 2)
            self.assertIn("no admite --raiz", err.getvalue())
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(["--raiz", ".", "motores", "--json"]), 0)
                self.assertIn("motores", json.loads(out.getvalue()))

    def test_cli_exporta_importa_y_muestra_procedencia(self):
        destino = str(self.base / "informe.json")
        with patch.object(cli, "FileX", return_value=self.fx):
            for opcion in ("--exportar", "--importar"):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    rc = cli.main(["certificar", opcion, destino, "--json"])
                    self.assertEqual(rc, 0)
                    self.assertIn("ffmpeg", json.loads(out.getvalue())["motores"])
            perfiles.aplicar(self.motor)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(["motores", "--json"]), 0)
                self.assertEqual(json.loads(out.getvalue())["motores"]["ffmpeg"]["importadas"], 2)
        self.medir.assert_called_once()

    def test_cli_rechaza_motor_inexistente_y_timeout_invalido(self):
        with patch.object(cli, "FileX", return_value=self.fx), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["certificar", "--motor", "otro"]), 2)
            self.assertEqual(cli.main(["certificar", "--timeout", "nan"]), 2)
            self.assertEqual(cli.main(["certificar", "--completar"]), 2)
        self.medir.assert_not_called()
