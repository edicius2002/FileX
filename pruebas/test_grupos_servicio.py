"""One public, cancellable batch with private, interleaved workers."""
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import patch

from filex.nucleo import Conversion, Salto
from filex.servicio import CANCELADO, COMPLETADO, FALLIDO, Servicio, Trabajos


class Grupos(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.jobs = Trabajos(str(self.root / "jobs"))
        self.sv = Servicio(self, self.jobs, trabajadores_lote=2)
        self.names = [f"{i}.png" for i in range(1, 52)]
        self.calls = []

    def convertir(self, entrada, salida, *args, **kwargs):
        self.calls.append(entrada)
        return Conversion(entrada, salida, ok=True)

    def start(self, names):
        args = dict(entradas=names, directorio_salida=str(self.root), formato_destino="webp")
        reply = self.sv.despachar("batch", args)
        self.assertEqual(reply.get("estado"), "working", reply)
        return self.jobs.get(reply["job_id"])

    def finish(self, t):
        t.hilo.join(10)
        self.assertFalse(t.hilo.is_alive())
        return self.sv.job(t.id, "resultado")

    def test_indices_paginados_y_una_sola_reserva(self):
        barrier = threading.Barrier(2, timeout=5)

        def convert(name, out, *args, **kwargs):
            if name in self.names[:2]:
                barrier.wait()
            return Conversion(name, out, ok=name in self.names[::2])

        with patch.object(self, "convertir", convert):
            t = self.start(self.names)
            result = self.finish(t)
        self.assertEqual(result["estado"], FALLIDO)
        self.assertEqual((result["convertidos"], result["fallidos"]), (26, 25))
        self.assertEqual([f["indice"] for f in result["fallos"]], list(range(2, 41, 2)))
        self.assertEqual([Path(p).stem for p in result["primeras_rutas"]], ["1", "3", "5", "7", "9"])
        other = Servicio(None, Trabajos(self.jobs.dir))
        rest = other.job(t.id, "resultado", pagina_fallos=2)
        self.assertEqual([f["indice"] for f in rest["fallos"]], list(range(42, 51, 2)))
        self.assertEqual(list(self.jobs._t), [t.id])

    def test_cancelar_activos_y_en_espera(self):
        ready = threading.Barrier(3, timeout=5)
        release = threading.Event()

        def convert(name, out, *args, **kwargs):
            self.calls.append(name)
            ready.wait()
            if not release.wait(6):
                raise RuntimeError()
            return Conversion(name, out, ok=True)

        with patch.object(self, "convertir", convert):
            first = self.start(self.names[:10])
            try:
                ready.wait()
                other = self.start(self.names[10:20])
                self.sv.job(other.id, "cancelar")
                self.assertEqual(self.finish(other)["estado"], CANCELADO)
                self.sv.job(first.id, "cancelar")
            finally:
                release.set()
            data = self.finish(first)
        self.assertEqual(data["estado"], CANCELADO)
        self.assertEqual(data["convertidos"], 2)
        self.assertCountEqual(self.calls, self.names[:2])
        self.assertEqual(self.finish(self.start(self.names[:2]))["estado"], COMPLETADO)

    def test_no_divide_destinos_repetidos_o_formatos_mixtos_no_admitidos(self):
        for names in (["a/foto.png", "b/foto.jpg"], ["a.png", "b.pdf"], ["a.webp", "b.bmp"]):
            self.calls.clear()
            with patch.object(Servicio, "grupos", side_effect=AssertionError()):
                self.assertEqual(self.finish(self.start(names))["estado"], COMPLETADO)
            self.assertEqual(self.calls, names)

    def test_revalida_el_grupo_temprano_al_cierre_publico(self):
        cerrado = threading.Event()
        disponible = threading.Event()
        disponible.set()

        def convert(name, out, *args, **kwargs):
            if name == "2.png":
                self.assertTrue(cerrado.wait(5))
                disponible.clear()
            paso = Salto(None, veredicto="ok", publicacion=(name,))
            return Conversion(name, out, saltos=[paso], ok=True)

        def conserva(ruta, marca):
            if marca != ("1.png",):
                return True
            ok = disponible.is_set()
            cerrado.set()
            return ok

        with patch.object(self, "convertir", convert), \
                patch.object(self, "conserva_publicacion", conserva, create=True):
            r = self.finish(self.start(self.names[:2]))
        self.assertEqual(r["estado"], FALLIDO)
        self.assertEqual(r["convertidos"], 1)
        self.assertEqual(r["fallos"], [{"indice": 1, "motivo": "salida_no_disponible"}])
        self.assertEqual([Path(p).name for p in r["primeras_rutas"]], ["2.webp"])

    def test_fallo_al_arrancar_el_segundo_grupo_libera_el_turno(self):
        arrancar = Servicio._arrancar
        hijos = []

        def fallo(sv, job, fn):
            if sv is not self.sv:
                if hijos:
                    raise OSError("temporal privado")
                hijos.append(job)
            return arrancar(sv, job, fn)

        with patch.object(Servicio, "_arrancar", fallo):
            r = self.finish(self.start(self.names[:4]))
        self.assertEqual((r["estado"], r["motivo"]), (FALLIDO, "error_interno"))
        self.assertFalse(hijos[0].hilo.is_alive())
        self.assertEqual(self.finish(self.start(self.names[:2]))["estado"], COMPLETADO)

    def test_no_admite_limites_invalidos(self):
        for n in (None, True, 1.0, -1, 0, 5):
            with self.assertRaises(ValueError):
                Servicio(self, self.jobs, trabajadores_lote=n)
