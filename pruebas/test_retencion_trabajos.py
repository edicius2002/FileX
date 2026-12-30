"""Retención y recuperación de resultados sin invocar motores."""
import gc
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import weakref

from filex.nucleo import Conversion
from filex.servicio import CANCELADO, COMPLETADO, FALLIDO, Servicio, Trabajos


class Retencion(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.jobs = Trabajos(str(self.root))
        self.service = Servicio(None, self.jobs)

    def llenar(self):
        for _ in range(65):
            t = self.jobs.nuevo("watch")
            self.jobs.terminar(t, COMPLETADO, {"ok": True})
        return t

    def test_libera_finalizados_conservando_paginacion_y_resultado_completo(self):
        t = self.jobs.nuevo("batch")
        fallos = [{"indice": i, "motivo": "error"} for i in range(1, 42)]
        self.jobs.terminar(t, FALLIDO, {"fallidos": 41, "fallos": fallos})
        jid, ref = t.id, weakref.ref(t)
        del t
        ultimo = self.llenar()
        gc.collect()
        self.assertIsNone(ref())
        self.assertIs(self.jobs.get(ultimo.id), ultimo)
        for jobs in (self.jobs, Trabajos(str(self.root))):
            with self.subTest(reinicio=jobs is not self.jobs):
                self.assertEqual(jobs.get(jid).resultado["fallos"], fallos)
                pagina = Servicio(None, jobs).job(jid, "resultado", pagina_fallos=2)
                self.assertEqual(pagina["fallos"], fallos[20:40])
                self.assertEqual(pagina["siguiente_pagina_fallos"], 3)

    def test_no_pierde_la_unica_copia_si_se_corrompe_el_archivo(self):
        t = self.jobs.nuevo("convert")
        self.jobs.terminar(t, COMPLETADO, {"ok": True})
        (self.root / f"{t.id}.json").write_bytes(b'{"estado":')
        self.llenar()
        self.assertTrue(self.service.job(t.id, "resultado")["ok"])
        self.assertIsNone(Trabajos(str(self.root)).get(t.id))

    def test_conserva_resultado_si_no_se_pudo_actualizar_el_json(self):
        t = self.jobs.nuevo("watch")
        (self.root / f"{t.id}.json.tmp").mkdir()
        self.jobs.terminar(t, FALLIDO, {"motivo": "control"})
        self.llenar()
        res = self.service.job(t.id, "resultado")
        self.assertEqual((res["estado"], res["motivo"]), (FALLIDO, "control"))

    def test_un_lector_breve_no_impide_guardar_el_cierre(self):
        t = self.jobs.nuevo("batch")
        publicar = os.replace
        intentos = []

        def ocupado(tmp, destino):
            intentos.append(destino)
            if len(intentos) == 1:
                raise PermissionError("registro en lectura")
            publicar(tmp, destino)

        with patch("filex.servicio.os.replace", ocupado):
            self.jobs.terminar(t, CANCELADO, {"convertidos": 0})
        self.assertEqual(Trabajos(str(self.root)).get(t.id).estado, CANCELADO)
        self.assertEqual(len(intentos), 2)

    def test_relee_si_el_dueno_cierra_entre_la_consulta_y_el_candado(self):
        t = self.jobs.nuevo("batch")
        lector = Servicio(None, Trabajos(str(self.root)))

        def cerrar(_):
            self.jobs.terminar(t, COMPLETADO, {"convertidos": 1})
            return True

        with patch("filex.servicio._mando_activo", return_value=True), \
                patch.object(lector, "_es_huerfano", cerrar):
            r = lector.job(t.id, "resultado")
        self.assertEqual(r["estado"], COMPLETADO)
        self.assertEqual(r["convertidos"], 1)
        self.assertEqual(lector.trabajos.get(t.id).estado, COMPLETADO)

    def test_no_descarta_la_version_local_si_el_disco_tiene_una_anterior(self):
        t = self.jobs.nuevo("watch")
        path = self.root / f"{t.id}.json"
        anterior = path.read_bytes()
        self.jobs.terminar(t, COMPLETADO, {"ok": True})
        path.write_bytes(anterior)
        self.llenar()
        self.assertTrue(self.service.job(t.id, "resultado")["ok"])

    def test_trabajo_activo_sigue_siendo_cancelable(self):
        started, release = threading.Event(), threading.Event()

        def convertir(entrada, salida, *args, **kwargs):
            started.set()
            release.wait(15)
            return Conversion(entrada, salida, ok=True)

        service = Servicio(SimpleNamespace(convertir=convertir), self.jobs)
        jid = service.batch(["a.png", "b.png"], str(self.root), "webp")["job_id"]
        t = self.jobs.get(jid)
        try:
            self.assertTrue(started.wait(5))
            self.llenar()
            self.assertIs(self.jobs.get(jid), t)
            service.job(jid, "cancelar")
        finally:
            release.set()
            t.hilo.join(5)
        self.assertEqual(t.estado, CANCELADO)
        self.assertEqual(t.resultado["convertidos"], 1)

    def test_cierres_simultaneos_no_se_pierden_ni_rellenan_la_memoria(self):
        def cerrar(i):
            t = self.jobs.nuevo("watch")
            self.jobs.terminar(t, COMPLETADO, {"indice": i})
            return t.id, weakref.ref(t)

        with ThreadPoolExecutor(max_workers=3) as pool:
            refs = list(pool.map(cerrar, range(80)))
        for i, (jid, _) in enumerate(refs):
            self.assertEqual(self.service.job(jid, "resultado")["indice"], i)
        gc.collect()
        self.assertEqual(sum(ref() is not None for _, ref in refs), 64)

    def test_registro_danado_o_ajeno_no_revela_resultado(self):
        jid = "012345abcdef"
        path = self.root / f"{jid}.json"
        base = dict(job_id=jid, tipo="batch", estado=FALLIDO,
                    creado=1.0, fin=2.0, resultado={"fallos": []})
        for value in (None, [], {}, dict(base, job_id="abc123"), dict(base, estado=[]),
                      dict(base, fin="ayer"), dict(base, creado=True), dict(base, resultado=[]),
                      dict(base, resultado={"fallos": 10})):
            with self.subTest(value=value):
                path.write_text(json.dumps(value), encoding="utf8")
                self.assertEqual(self.service.job(jid, "resultado"), {"error": "job_id desconocido"})
