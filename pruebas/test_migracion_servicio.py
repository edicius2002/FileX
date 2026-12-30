"""Compatibilidad de las interfaces y del registro de trabajos durante la migración."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from filex import api, escritorio, mcp, watcher
from filex.grafo import Arista, Camino, Decision, Paso
from filex.nucleo import Conversion, Salto
from filex.servicio import (COMPLETADO, FALLIDO, FALLOS_POR_PAGINA, MAX_REINTENTOS,
                            ErrorLote, Servicio, Trabajo, Trabajos)


class CompatibilidadServicio(unittest.TestCase):
    def setUp(self):
        self.dir = self.enterContext(tempfile.TemporaryDirectory())

    def test_interfaces_comparten_registro_y_error_de_lote(self):
        for interfaz in (api, escritorio, mcp):
            self.assertIs(interfaz.Servicio, Servicio)
            self.assertIs(interfaz.Trabajos, Trabajos)
        self.assertIs(watcher.Trabajos, Trabajos)
        self.assertTrue(issubclass(escritorio.Registro, Trabajos))
        self.assertEqual((watcher.COMPLETADO, watcher.FALLIDO), (COMPLETADO, FALLIDO))
        self.assertEqual((mcp.FALLOS_POR_PAGINA, mcp.MAX_REINTENTOS),
                         (FALLOS_POR_PAGINA, MAX_REINTENTOS))

        # La CLI captura ErrorLote y usa el índice de la entrada original.
        servicio = Servicio(Mock(), Trabajos(self.dir))
        with self.assertRaises(ErrorLote) as error:
            servicio.validar_destinos(["a.png", "a.jpg"], self.dir, "webp")
        self.assertIsInstance(error.exception, escritorio.ErrorLote)
        self.assertEqual((error.exception.codigo, error.exception.indice), ("destino_repetido", 2))

    def test_recupera_registro_anterior_sin_exponer_metadatos(self):
        # Independiente del escritor actual para detectar cambios de formato.
        jid = "123abc456def"
        registro = {"job_id": jid, "tipo": "convert", "estado": "completed",
                    "creado": 10, "fin": 10.125, "resultado": {"ok": True, "ms_motor": 45.5},
                    "sesion": "privada"}
        Path(self.dir, f"{jid}.json").write_text(json.dumps(registro), encoding="utf8")
        servicio = Servicio(None, Trabajos(self.dir))
        trabajo = servicio.trabajos.get(jid)
        self.assertIsInstance(trabajo, Trabajo)
        self.assertIsNone(trabajo.hilo)
        estado = {"job_id": jid, "estado": "completed", "ms": 125.0}
        self.assertEqual(servicio.despachar("job", {"job_id": jid}), estado)
        self.assertEqual(servicio.job(jid, "resultado"), {**estado, "ok": True, "ms_motor": 45.5})

    def test_paginas_lotes_y_grupos_conservan_los_cuatro_veredictos(self):
        fx = Mock()
        fx.convertir.side_effect = lambda entrada, salida, parametros, **kw: Conversion(
            entrada, salida, ok=True)
        entradas = ["uno.png", "dos.png"]
        esperado = {"ok": 2, "aviso": 0, "ok_parcial": 0, "fallo": 0}
        for hilos in (1, 2):
            servicio = Servicio(fx, Trabajos(self.dir), trabajadores_lote=hilos)
            inicio = servicio.batch(entradas, self.dir, "webp")
            t = servicio.trabajos.get(inicio["job_id"])
            t.hilo.join(10)
            self.assertFalse(t.hilo.is_alive())
            self.assertEqual(servicio.job(t.id, "resultado")["veredictos"], esperado)

        servicio = Servicio(fx, Trabajos(self.dir))
        pdf = Arista("pptx", "pdf", "office")
        png = Arista("pdf", "png", "ghostscript")
        camino = Camino([Paso(pdf), Paso(png)])
        fx.planificar.return_value = Decision(camino)
        fx.validar.return_value = True
        fx.exportar_paginas.return_value = Conversion(
            "original.pptx", self.dir, camino,
            [Salto(pdf, rc=0, veredicto="aviso"), Salto(png, rc=0, veredicto="ok"),
             Salto(png, rc=0, veredicto="ok")], ok=True)
        servicio._arrancar = lambda trabajo, ejecutar: ejecutar()
        jid = servicio.convert("original.pptx", self.dir, "png", todas_las_paginas=True)["job_id"]
        resultado = servicio.job(jid, "resultado")
        self.assertEqual(resultado["pdf_intermedio"], "aviso")
        self.assertEqual(resultado["veredictos"], esperado)

    def test_conversion_persiste_solo_el_resumen_publico(self):
        salida = Path(self.dir, "final.webp")
        salida.write_bytes(b"abc")
        arista = Arista("png", "webp", "imagen", build="privado")
        camino = Camino([Paso(arista)])
        salto = Salto(arista, rc=0, ms=2.25, veredicto="aviso", err="privado",
                      ruta="privado.tmp", publicacion=("privado",),
                      hallazgos=[{"severidad": "informativo", "mensaje": "privado"}] + [
                          {"severidad": "aviso", "regla": f"R{i}", "mensaje": "x" * 110 + "privado"}
                          for i in range(4)])
        fx = Mock()
        fx.planificar.return_value = Decision(camino)
        fx.validar.return_value = True
        fx.convertir.return_value = Conversion("privado.png", str(salida), camino, [salto], ok=True)
        servicio = Servicio(fx, Trabajos(self.dir))
        servicio._arrancar = lambda trabajo, ejecutar: ejecutar()
        jid = servicio.convert("privado.png", str(salida))["job_id"]
        esperado = {"ok": True, "veredicto": "aviso", "camino": ["png", "webp"],
                    "motores": ["imagen"], "ms_motor": 2.2, "bytes": 3, "ruta_salida": str(salida),
                    "hallazgos": [f"aviso/R{i}: " + "x" * 110 for i in range(3)]}
        registro = json.loads(Path(self.dir, f"{jid}.json").read_text(encoding="utf8"))
        self.assertEqual(set(registro), {"job_id", "tipo", "estado", "creado", "fin", "resultado"})
        self.assertEqual(registro["resultado"], esperado)
        lector = Servicio(None, Trabajos(self.dir))
        self.assertEqual(lector.job(jid, "resultado"),
                         {"job_id": jid, "estado": COMPLETADO, "ms": lector.job(jid)["ms"], **esperado})
