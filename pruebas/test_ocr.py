"""Pruebas del comando OCR sin instalar modelos ni utilizar una GPU."""

import io
import json
import os
import subprocess
import threading
import time
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from filex import cli, gpu, invocacion, mcp, ocr, ocr_pdf, ocr_perfil, servicio, sidecar, watcher
from filex.nucleo import FileX


def png(ancho=320, alto=200):
    # Basta una cabecera para el doble de OCR.
    return (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + ancho.to_bytes(4, "big")
            + alto.to_bytes(4, "big") + b"\x08\x00\x00\x00\x00")


def lectura(texto="Línea privada", dispositivo="cpu"):
    return dict(ok=True, texto=texto, chars=len(texto), dispositivo=dispositivo,
                proveedor="CUDAExecutionProvider" if dispositivo == "cuda" else "simulado",
                modelo="prueba", version="1.0", idioma="es", ms=4.4)


class SuperficiesOCR(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))
        self.raiz = self.base / "permitida"
        self.raiz.mkdir()
        self.entrada = self.raiz / "pagina.png"
        self.entrada.write_bytes(png())
        self.salida = self.raiz / "salida.txt"
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = FileX(raices_lectura=[str(self.raiz)])
        self.trabajos = servicio.Trabajos(str(self.base / "trabajos"))
        self.sv = servicio.Servicio(self.fx, self.trabajos)
        self.reg = self.enterContext(patch.object(sidecar, "Registro")).return_value.__enter__.return_value
        self.reg.residentes = {}
        self.reg.procesar.return_value = lectura("privada 99012")

    def solicitar(self, **kw):
        campos = dict(entrada=str(self.entrada), salida=str(self.salida), dispositivo="cpu")
        return self.sv.despachar("ocr", campos | kw)

    def resultado(self, inicio):
        self.assertIn("job_id", inicio)
        for _ in range(200):
            dato = self.sv.despachar("job", dict(job_id=inicio["job_id"], accion="resultado"))
            if dato["estado"] != servicio.TRABAJANDO:
                return dato
            time.sleep(0.025)
        self.fail("no terminó el trabajo")

    def test_mcp_ocr_es_un_trabajo_sin_transcripcion_en_el_registro(self):
        catalogo = json.loads(mcp.catalogo_serializado(self.fx))
        herramienta, = [h for h in catalogo if h["name"] == "ocr"]
        self.assertEqual(herramienta["inputSchema"]["required"], ["entrada", "salida"])
        dato = self.resultado(self.solicitar(por_filas=True))
        self.assertEqual(dato["estado"], servicio.COMPLETADO)
        self.assertEqual(dato["veredicto"], "aviso")
        self.assertEqual(dato["paginas"], 1)
        self.assertEqual(dato["caracteres"], 13)
        self.assertEqual(self.salida.read_text("utf8"), "privada 99012")
        self.assertNotIn("privada", json.dumps(dato))
        for registro in (self.base / "trabajos").glob("*.json"):
            self.assertNotIn("privada", registro.read_text("utf8"))

    def test_opciones_y_raices_se_rechazan_antes_de_arrancar(self):
        with patch.object(self.trabajos, "nuevo") as alta:
            for kw in (dict(salida=str(self.base / "fuera.txt")), dict(motor="otro"),
                       dict(ppp=True), dict(por_filas="false"), dict(paginas="1"),
                       dict(salida=str(self.raiz / "salida.pdf")), dict(python="otro")):
                with self.subTest(kw=kw):
                    self.assertIn("error", self.solicitar(**kw))
            alta.assert_not_called()
        self.assertFalse(self.salida.exists())

    def test_fallo_opaco_y_destino_existente(self):
        for excepcion in (ValueError, RuntimeError):
            self.reg.procesar.side_effect = excepcion("privada")
            dato = self.resultado(self.solicitar())
            self.assertEqual(dato["estado"], servicio.FALLIDO)
            self.assertNotIn("privada", json.dumps(dato))
        self.assertFalse(self.salida.exists())
        self.salida.write_text("anterior")
        self.assertEqual(self.resultado(self.solicitar())["estado"], servicio.FALLIDO)
        self.assertEqual(self.salida.read_text(), "anterior")

    def test_cancelacion_durante_el_reconocimiento_impide_publicar(self):
        leyendo, continuar = threading.Event(), threading.Event()

        def leer(*args, **kwargs):
            leyendo.set()
            continuar.wait(10)
            return lectura()

        self.reg.procesar.side_effect = leer
        inicio = self.solicitar()
        try:
            self.assertTrue(leyendo.wait(5))
            self.sv.job(inicio["job_id"], "cancelar")
        finally:
            continuar.set()
        self.assertEqual(self.resultado(inicio)["estado"], servicio.CANCELADO)
        self.assertFalse(self.salida.exists())

    def test_tesseract_no_busca_en_rutas_relativas(self):
        exe = self.base / ("tesseract.exe" if os.name == "nt" else "tesseract")
        exe.touch(mode=0o755)
        with patch.dict(os.environ, {"PATH": os.pathsep.join(["", ".", str(self.base)])}):
            self.assertEqual(sidecar.buscar_tesseract(), exe)
        with patch.dict(os.environ, {"PATH": ".", "ProgramFiles": ""}):
            self.assertIsNone(sidecar.buscar_tesseract())

    def test_vigilante_ocr_filtra_y_no_reprocesa_sus_salidas(self):
        carpeta = self.raiz / "salidas"
        carpeta.mkdir()
        (self.raiz / "ignorar.docx").write_bytes(b"no es una imagen")
        v = watcher.Vigilante(self.fx, [self.raiz], carpeta, "txt", motor_ocr="rapidocr",
                              parametros={"dispositivo": "cpu"}, trabajos=self.trabajos,
                              estables=1, cerrojo=False, coherencia=False, recursivo=True)
        atendido, = v.paso()
        self.assertEqual(atendido.estado, "convertido")
        self.assertEqual((carpeta / "pagina.txt").read_text("utf8"), "privada 99012")
        self.assertEqual(v.paso(), [])
        self.assertNotIn("privada", json.dumps(self.sv.job(atendido.job_id, "resultado")))
        (carpeta / "generado.pdf").write_bytes(b"%PDF-1.4")
        v = watcher.Vigilante(self.fx, [self.raiz], carpeta, "pdf", motor_ocr="tesseract",
                              estables=1, cerrojo=False, coherencia=False, recursivo=True)
        self.assertEqual([h.ruta for h in v.maduros()], [str(self.entrada)])
        with self.assertRaises(ValueError):
            watcher.Vigilante(self.fx, [self.raiz], self.raiz, "pdf", motor_ocr="tesseract")


class ComandoOCR(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))
        self.raiz = self.base / "mis archivos"
        self.raiz.mkdir()
        self.entrada = self.raiz / "página.png"
        self.entrada.write_bytes(png())
        self.salida = self.raiz / "texto.txt"
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.enterContext(patch.dict(os.environ, FILEX_CERROJO_DESTINO="proceso",
                                     FILEX_PY_OCR="python-ocr"))
        self.clase = self.enterContext(patch.object(sidecar, "Registro"))
        self.reg = self.clase.return_value.__enter__.return_value
        self.reg.residentes = {}
        self.reg.procesar.return_value = lectura()
        self.lock = self.enterContext(patch.object(gpu, "Lock")).return_value
        self.lock.tomar.return_value = True
        self.guardia = self.enterContext(patch.object(gpu, "guardia", return_value=""))
        self.vram = self.enterContext(patch.object(gpu, "vram_libre_mib", return_value=8000))

    def ejecutar(self, *args, dispositivo="cpu", rc=0):
        salida = io.StringIO()
        with redirect_stdout(salida), redirect_stderr(io.StringIO()):
            codigo = cli.main(["--raiz", str(self.raiz), "ocr", str(self.entrada),
                               str(self.salida), "--json", "--dispositivo", dispositivo, *args])
        self.assertEqual(codigo, rc, salida.getvalue())
        self.assertNotIn("privada", salida.getvalue())
        return json.loads(salida.getvalue())

    def test_filas_es_explicito_y_solo_para_motores_con_cajas(self):
        datos = self.ejecutar("--por-filas")
        self.assertTrue(self.reg.procesar.call_args.kwargs["por_filas"])
        self.assertIn("filas", datos["aviso"])
        self.salida.unlink()
        self.ejecutar("--motor", "tesseract", "--por-filas", rc=2)
        self.assertFalse(self.salida.exists())

    def test_pdf_buscable_no_descarta_texto_nativo_sin_permiso(self):
        self.entrada = self.raiz / "mixto.pdf"
        self.entrada.write_bytes(b"%PDF-1.4")
        self.salida = self.raiz / "buscable.pdf"
        with patch("filex.ocr_pdf.preparar", return_value=[ocr_pdf.Pagina(1, None, "Texto nativo")]):
            datos = self.ejecutar("--motor", "tesseract", rc=1)
        self.assertIn("--forzar-ocr", datos["motivo"])
        self.assertFalse(self.salida.exists())

    def test_imagen_usa_copia_privada_y_entrega_solo_metadatos(self):
        def procesar(motor, ruta, **kw):
            self.assertEqual(motor, "rapidocr")
            self.assertEqual(kw["timeout"], 8)
            self.copia = Path(ruta)
            self.assertNotEqual(self.copia, self.entrada)
            self.assertEqual(self.copia.read_bytes(), png())
            self.assertFalse(self.salida.exists())
            return lectura()

        self.reg.procesar.side_effect = procesar
        with patch.object(ocr_perfil, "validar") as validar:
            datos = self.ejecutar("--timeout", "8")
            validar.assert_not_called()
        self.assertNotIn("perfil_local", datos)
        self.assertTrue(datos["ok"])
        self.assertEqual(datos["veredicto"], "ok")
        self.assertEqual(datos["paginas"][0]["proveedor"], "simulado")
        self.assertEqual(datos["modelo"], "prueba")
        self.assertEqual(datos["version"], "1.0")
        self.assertEqual(self.salida.read_bytes(), "Línea privada".encode())
        self.assertFalse(self.copia.exists())
        self.clase.assert_called_once_with(python=str(Path("python-ocr").absolute()))
        self.lock.tomar.assert_not_called()

    def test_rechaza_entrada_o_salida_fuera_de_la_raiz(self):
        inicial = self.entrada
        self.entrada = self.base / "fuera.png"
        self.entrada.write_bytes(png())
        for entrada, salida in ((self.entrada, self.salida), (inicial, self.base / "fuera.txt")):
            self.entrada, self.salida = entrada, salida
            self.assertFalse(self.ejecutar(rc=1)["ok"])
            self.assertFalse(salida.exists())
        self.clase.assert_not_called()

    def preparar_control(self):
        self.cache = self.base / "cache"
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.cache)))
        self.control = self.enterContext(patch.object(
            ocr_perfil, "_control", return_value=(self.base / "control.png",
                                                 {"sha256": "a" * 64, "version": "10"})))
        self.instalacion = dict(pesos={"rec": "b" * 64}, paquetes={"rapidocr": "3.9"})
        self.reg.meta = {"instalacion": self.instalacion}
        self.reg.residentes = {("rapidocr", "cpu"): self.reg}
        self.reg.sobrantes.return_value = []
        self.correcta = dict(lectura("TEXTO 2026"), motor="rapidocr", proveedor="CPUExecutionProvider")
        self.documento = dict(lectura(), motor="rapidocr", proveedor="CPUExecutionProvider")

    def test_perfil_local_exige_lectura_incluso_para_reutilizar(self):
        self.preparar_control()
        claves = []
        for i, estado in enumerate(("creado", "reutilizado", "creado", "creado", "creado")):
            if i == 2:
                self.instalacion["pesos"]["rec"] = "c" * 64
            if i == 3:
                self.instalacion["paquetes"]["rapidocr"] = "4"
            if i == 4:
                self.control.return_value[1]["sha256"] = "d" * 64
            self.reg.procesar.side_effect = [self.correcta, self.documento]
            datos = self.ejecutar("--perfil-local")
            self.assertEqual(datos["perfil_local"]["estado"], estado)
            claves.append(datos["perfil_local"]["huella"])
            self.assertEqual(self.salida.read_text("utf-8"), "Línea privada")
            self.assertEqual(len(datos["paginas"]), 1)
            self.salida.unlink()
        self.assertTrue(self.clase.call_args.kwargs["fabrica"]("rapidocr", "cpu").perfil_local)
        self.assertEqual(claves[0], claves[1])
        self.assertEqual(len(set(claves)), 4)
        archivo = self.cache / "ocr" / (claves[-1] + ".json")
        self.assertNotIn("privada", archivo.read_text("utf-8"))
        archivo.write_text("{}")
        self.reg.procesar.side_effect = [self.correcta]
        self.ejecutar("--perfil-local", rc=1)
        self.assertFalse(self.salida.exists())
        self.assertEqual(self.reg.procesar.call_count, 11)

    def test_perfil_local_falla_antes_del_documento_y_no_crea_cache(self):
        self.preparar_control()
        for cambios in (dict(ok=False), dict(texto="TEXTO 2025"), dict(chars=1),
                        dict(dispositivo="cuda"), dict(proveedor="otro"), dict(modelo=None)):
            self.reg.procesar.side_effect = [dict(self.correcta, **cambios)]
            self.ejecutar("--perfil-local", rc=1)
            self.assertFalse(self.salida.exists())
            self.assertFalse((self.cache / "ocr").exists())

    def test_perfil_local_rechaza_cambio_de_trabajador_tras_control(self):
        self.preparar_control()

        def procesar(motor, ruta, **kw):
            if Path(ruta).name == "control.png":
                return self.correcta
            self.reg.meta = {"instalacion": {"pesos": {"rec": "0" * 64}}}
            return self.documento

        self.reg.procesar.side_effect = procesar
        self.ejecutar("--perfil-local", rc=1)
        self.assertFalse(self.salida.exists())

    def test_perfil_local_bloquea_conexiones_solo_en_el_hijo(self):
        import sys
        programa = """
import socket, sys
from filex import sidecar
sys.addaudithook(sidecar._sin_red)
try:
    socket.getaddrinfo('127.0.0.1', 80)
except PermissionError:
    sys.exit(0)
sys.exit(1)
"""
        subprocess.run([sys.executable, "-X", "utf8", "-c", programa],
                       cwd=Path(__file__).resolve().parents[1], check=True, timeout=20)
        for evento in ("socket.connect", "socket.sendto", "socket.sendmsg"):
            with self.assertRaises(PermissionError):
                sidecar._sin_red(evento, ())

    def test_perfil_local_huella_de_pesos_sin_rutas(self):
        perfil = sidecar._instalacion({"modelo": self.entrada}, [])
        self.assertNotIn(str(self.entrada), str(perfil))
        self.entrada.write_bytes(png(321))
        nuevo = sidecar._instalacion({"modelo": self.entrada}, [])
        self.assertNotEqual(perfil["pesos"], nuevo["pesos"])

    def test_no_sobrescribe_antes_ni_durante_el_trabajo(self):
        self.salida.write_text("original")
        self.ejecutar(rc=1)
        self.clase.assert_not_called()
        self.salida.unlink()

        def tercero(*args, **kw):
            self.salida.write_text("tercero")
            return lectura()

        self.reg.procesar.side_effect = tercero
        self.ejecutar(rc=1)
        self.assertEqual(self.salida.read_text(), "tercero")
        self.assertEqual(set(self.raiz.iterdir()), {self.entrada, self.salida})

    def test_firma_equivocada_y_geometria_invalida(self):
        for contenido in (b"%PDF-1.4", png(0), png(90_000, 90_000)):
            self.entrada.write_bytes(contenido)
            self.assertFalse(self.ejecutar(rc=1)["ok"])
        self.reg.procesar.assert_not_called()

    def test_sin_texto_genera_aviso(self):
        self.reg.procesar.return_value = lectura("")
        self.assertEqual(self.ejecutar()["veredicto"], "aviso")
        self.assertEqual(self.salida.read_bytes(), b"")

    def test_valida_opciones_antes_de_iniciar_el_motor(self):
        for opcion, valor in (("--timeout", "nan"), ("--timeout", "0"),
                              ("--ppp", "71"), ("--ppp", "401")):
            self.assertFalse(self.ejecutar(opcion, valor, rc=2)["ok"])
        self.clase.assert_not_called()
        self.assertFalse(self.salida.exists())

    def test_motor_no_disponible_identifica_configuracion(self):
        self.clase.side_effect = FileNotFoundError("privada")
        datos = self.ejecutar(rc=1)
        self.assertIn("FILEX_PY_OCR", datos["motivo"])
        self.assertFalse(self.salida.exists())

    def test_interprete_del_clon_y_prioridad_de_la_variable(self):
        (self.base / "pyproject.toml").touch()
        with patch.object(ocr, "__file__", str(self.base / "filex" / "ocr.py")):
            for motor, nombre in ocr.ENTORNOS.items():
                ruta = self.base / nombre / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
                ruta.parent.mkdir(parents=True)
                ruta.touch()
                self.assertEqual(ocr.python_ocr(motor), str(Path("python-ocr").absolute()))
                with patch.dict(os.environ, FILEX_PY_OCR=""):
                    self.assertEqual(ocr.python_ocr(motor), str(ruta.resolve()))

    def test_sin_salida_si_la_respuesta_se_trunco_o_hubo_archivos_extra(self):
        self.reg.procesar.return_value = dict(lectura(), chars=3)
        self.ejecutar(rc=1)
        self.reg.procesar.return_value = lectura()
        self.reg.residentes = {"motor": self.reg}
        self.reg.sobrantes.return_value = ["privada"]
        self.ejecutar(rc=1)
        self.assertFalse(self.salida.exists())

    def test_cuda_estricto_falla_sin_proveedor_o_memoria(self):
        self.vram.return_value = None
        self.ejecutar(dispositivo="cuda", rc=1)
        self.vram.return_value = 1000
        self.ejecutar(dispositivo="cuda", rc=1)
        self.reg.procesar.assert_not_called()
        self.vram.return_value = 8000
        self.ejecutar(dispositivo="cuda", rc=1)  # el doble responde CPU
        self.assertFalse(self.salida.exists())
        self.assertEqual(self.reg.procesar.call_count, 1)

    def test_cuda_mantiene_exclusion_hasta_cerrar_el_registro(self):
        def cerrar(*args):
            self.lock.soltar.assert_not_called()

        self.clase.return_value.__exit__.side_effect = cerrar
        self.reg.procesar.return_value = lectura(dispositivo="cuda")
        datos = self.ejecutar(dispositivo="cuda")
        self.assertEqual(datos["dispositivo"], "cuda")
        self.guardia.assert_called_once()
        self.lock.soltar.assert_called_once()

    def test_auto_sin_gpu_explica_alternativa_y_no_suelta_un_lock_ajeno(self):
        self.lock.tomar.return_value = False
        datos = self.ejecutar(dispositivo="auto")
        self.lock.soltar.assert_not_called()
        self.assertEqual(datos["dispositivo"], "cpu")
        self.assertEqual(datos["veredicto"], "aviso")
        self.assertTrue(datos["aviso"])
        self.assertEqual(datos["paginas"][0]["dispositivo_pedido"], "auto")
        self.assertEqual(datos["paginas"][0]["motivo_alternativa"], datos["aviso"])

    def test_auto_cierra_cuda_antes_de_reintentar_cpu(self):
        self.reg.procesar.side_effect = [sidecar.ErrorTrabajador("fallo CUDA"), lectura()]
        datos = self.ejecutar(dispositivo="auto")
        self.assertEqual(datos["dispositivo"], "cpu")
        self.assertTrue(datos["aviso"])
        self.assertEqual([c.kwargs["dispositivo"] for c in self.reg.procesar.call_args_list],
                         ["cuda", "cpu"])
        self.lock.soltar.assert_called_once()

    def test_auto_respeta_el_timeout_sin_reiniciar_en_cpu(self):
        self.reg.procesar.side_effect = sidecar.TiempoAgotado("plazo agotado")
        self.ejecutar(dispositivo="auto", rc=1)
        self.reg.procesar.assert_called_once()
        self.lock.soltar.assert_called_once()
        self.assertFalse(self.salida.exists())

    def test_tesseract_y_comparadores_en_auto_no_toman_la_gpu(self):
        self.ejecutar("--motor", "tesseract", dispositivo="cuda", rc=1)
        for motor in ("paddleocr", "easyocr", "tesseract"):
            self.assertEqual(self.ejecutar("--motor", motor, dispositivo="auto")["dispositivo"],
                             "cpu")
            self.salida.unlink()
        self.lock.tomar.assert_not_called()

    def test_cuda_explicita_exige_proveedor_y_entorno_del_motor(self):
        (self.base / "pyproject.toml").touch()
        with patch.dict(os.environ, FILEX_PY_OCR=""), \
                patch.object(ocr, "__file__", str(self.base / "filex" / "ocr.py")):
            for motor, proveedor in (("paddleocr", "gpu:0"), ("easyocr", "cuda")):
                py = self.base / (ocr.ENTORNOS[motor] + "-gpu") / (
                    "Scripts/python.exe" if os.name == "nt" else "bin/python")
                py.parent.mkdir(parents=True)
                py.touch()
                self.reg.procesar.return_value = dict(lectura(dispositivo="cuda"), proveedor="cpu")
                self.ejecutar("--motor", motor, dispositivo="cuda", rc=1)
                self.assertFalse(self.salida.exists())
                self.reg.procesar.return_value["proveedor"] = proveedor
                datos = self.ejecutar("--motor", motor, dispositivo="cuda")
                self.assertEqual(datos["proveedor"], proveedor)
                self.assertEqual(self.clase.call_args.kwargs["python"], str(py.resolve()))
                self.salida.unlink()

    def test_pdf_mantiene_orden_y_no_publica_resultados_parciales(self):
        self.entrada = self.raiz / "dos.pdf"
        self.entrada.write_bytes(b"%PDF-1.4")

        def rasterizar(entrada, carpeta, **kw):
            self.assertEqual(kw["ppp"], 200)
            self.assertNotEqual(entrada, self.entrada)
            self.paginas = [carpeta / "1.png", carpeta / "2.png"]
            for i, p in enumerate(self.paginas):
                p.write_bytes(png(100 + i))
            return [ocr_pdf.Pagina(i, ruta) for i, ruta in enumerate(self.paginas, 1)]

        with patch("filex.ocr_pdf.preparar", side_effect=rasterizar):
            self.reg.procesar.side_effect = [lectura(), {"ok": False, "error": "privada"}]
            self.ejecutar(rc=1)
            self.assertFalse(self.salida.exists())
            self.reg.procesar.side_effect = [lectura("primera"), lectura("segunda")]
            datos = self.ejecutar()
            self.assertEqual(len(datos["paginas"]), 2)
            self.assertEqual(self.salida.read_text(encoding="utf-8"), "primera\n\f\nsegunda")
            self.assertFalse(any(p.exists() for p in self.paginas))

    def test_paginas_exige_pdf_y_un_intervalo_positivo_de_hasta_cien(self):
        self.ejecutar("--paginas", "3", rc=2)
        self.entrada = self.raiz / "entrada.pdf"
        self.entrada.write_bytes(b"%PDF-1.4")
        with patch.object(ocr_pdf, "preparar") as rasterizar:
            for valor in ("", "0", "-1", "1-0", "5-3", "2-102", "1,2", "3-", "1-2-3",
                          "+1", " 1", "1.0", "٠١", "9999999999"):
                with self.subTest(valor=valor):
                    self.ejecutar("--paginas", valor, rc=2)
            rasterizar.assert_not_called()
        self.clase.assert_not_called()
        self.assertFalse(self.salida.exists())

    def test_paginas_delimita_ghostscript_y_rechaza_un_intervalo_incompleto(self):
        self.entrada = self.raiz / "entrada.pdf"
        self.entrada.write_bytes(b"%PDF-1.4")

        def generar(orden, cwd, timeout):
            self.assertIn("-dFirstPage=51", orden)
            self.assertIn("-dLastPage=150", orden)
            self.assertIn("-dNODISPLAY", orden)
            return invocacion.Resultado(orden, 0, 1, salida_txt="149\n")

        with patch.object(ocr_pdf, "_ghostscript", return_value="gs"), \
                patch.object(invocacion, "ejecutar", side_effect=generar) as ejecutar:
            datos = self.ejecutar("--paginas", "51-150", rc=1)
            ejecutar.assert_called_once()
        self.assertIn("intervalo", datos["motivo"])
        self.clase.assert_not_called()
        self.assertFalse(self.salida.exists())

    def test_paginas_con_ghostscript_real_usa_la_numeracion_del_documento(self):
        gs = ocr_pdf._ghostscript()
        if not gs:
            self.skipTest("falta Ghostscript")
        self.entrada = self.raiz / "cuatro.pdf"
        # A 72 ppp el ancho en píxeles identifica la página sin necesitar un modelo OCR.
        paginas = " ".join(f"<< /PageSize [{n * 100} 200] >> setpagedevice showpage"
                           for n in range(1, 5))
        subprocess.run([gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
                        f"-sOutputFile={self.entrada}", "-c", paginas], check=True, timeout=30)

        def leer(motor, ruta, **kw):
            with open(ruta, "rb") as imagen:
                ancho = int.from_bytes(imagen.read(20)[16:20], "big")
            return lectura(str(ancho))

        self.reg.procesar.side_effect = leer
        for rango in ("4-5", "5"):
            self.ejecutar("--paginas", rango, rc=1)
            self.assertFalse(self.salida.exists())
        self.clase.assert_not_called()
        for rango, numeros in (("2-4", [2, 3, 4]), ("3", [3])):
            datos = self.ejecutar("--paginas", rango, "--ppp", "72")
            self.assertEqual([p["pagina"] for p in datos["paginas"]], numeros)
            self.assertEqual(self.salida.read_text(encoding="utf-8"),
                             "\n\f\n".join(str(n * 100) for n in numeros))
            self.salida.unlink()

    def test_mixto_con_ghostscript_conserva_texto_y_solo_lee_los_escaneos(self):
        gs = ocr_pdf._ghostscript()
        if not gs:
            self.skipTest("falta Ghostscript")
        self.entrada = self.raiz / "mixto.pdf"
        paginas = " ".join(
            f"<< /PageSize [{n * 100} 200] >> setpagedevice "
            f"/Helvetica 10 selectfont 5 100 moveto ({texto}) show showpage"
            for n, texto in enumerate(["", "Linea privada exacta", "", "42", "Final privado"], 1))
        subprocess.run([gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
                        f"-sOutputFile={self.entrada}", "-c", paginas], check=True, timeout=30)
        anchos = []

        def leer(motor, ruta, **kw):
            ancho = int.from_bytes(Path(ruta).read_bytes()[16:20], "big")
            anchos.append(ancho)
            return lectura("42\ncuarta" if ancho == 400 else str(ancho))

        self.reg.procesar.side_effect = leer
        datos = self.ejecutar("--paginas", "2", dispositivo="auto")
        self.assertEqual(datos["motor"], "txtwrite")
        self.assertEqual(self.salida.read_text("utf-8"), "Linea privada exacta")
        self.clase.assert_not_called()
        self.lock.tomar.assert_not_called()
        self.salida.unlink()
        datos = self.ejecutar("--paginas", "2-5", "--ppp", "72")
        self.assertEqual(anchos, [300, 400])
        self.assertEqual([p["pagina"] for p in datos["paginas"]], [2, 3, 4, 5])
        self.assertEqual([p["origen"] for p in datos["paginas"]], ["nativo", "ocr", "ocr", "nativo"])
        self.assertEqual(datos["motor"], "rapidocr")
        self.assertEqual(self.salida.read_text("utf-8"),
                         "Linea privada exacta\n\f\n300\n\f\n42\ncuarta\n\f\nFinal privado")
        self.salida.unlink()
        self.ejecutar("--paginas", "2", "--ppp", "72", "--forzar-ocr")
        self.assertEqual(self.salida.read_text("utf-8"), "200")
        self.salida.unlink()
        datos = self.ejecutar("--paginas", "2", "--ppp", "72", "--completar-texto")
        self.assertEqual(datos["paginas"][0]["origen"], "mixto")
        self.assertEqual(self.salida.read_text("utf-8"), "Linea privada exacta\n200")
        self.salida.unlink()
        self.reg.procesar.side_effect = [lectura("Linea privada exacta\nImagen 45")]
        self.ejecutar("--paginas", "2", "--ppp", "72", "--completar-texto")
        self.assertEqual(self.salida.read_text("utf-8"), "Linea privada exacta\nImagen 45")
        self.salida.unlink()
        self.ejecutar("--forzar-ocr", "--completar-texto", rc=2)

    def test_capa_corta_no_oculta_el_escaneo_y_no_hay_salida_parcial(self):
        self.ejecutar("--forzar-ocr", rc=2)
        self.entrada = self.raiz / "entrada.pdf"
        self.entrada.write_bytes(b"%PDF-1.4")
        hojas = [ocr_pdf.Pagina(1, None, "Linea privada exacta"),
                 ocr_pdf.Pagina(2, self.entrada, "42")]
        with patch.object(ocr_pdf, "preparar", return_value=hojas):
            self.reg.procesar.side_effect = [{"ok": False}, lectura("escaneo")]
            self.ejecutar(rc=1)
            self.assertFalse(self.salida.exists())
            datos = self.ejecutar()
        self.assertEqual(datos["paginas"][1]["origen"], "mixto")
        self.assertEqual(self.salida.read_text("utf-8"), "Linea privada exacta\n\f\n42\nescaneo")

    def test_escala_herencia_y_seleccion_antes_de_rasterizar(self):
        if not ocr_pdf._ghostscript():
            self.skipTest("falta Ghostscript")
        from pruebas.test_pdf_r7 import clasico
        self.entrada = self.raiz / "escala.pdf"
        self.entrada.write_bytes(clasico(
            b"<</Type/Catalog/Pages 2 0 R>>",
            b"<</Type/Pages/Count 2/Kids [3 0 R 4 0 R]/Resources<<>>/MediaBox[-10 5 100 200]>>",
            b"<</Type/Page/Parent 2 0 R>>",
            b"<</Type/Page/Parent 2 0 R/UserUnit 50/Rotate 90>>"))
        with patch.object(invocacion, "ejecutar", wraps=invocacion.ejecutar) as lanzar:
            datos = self.ejecutar("--ppp", "72", rc=1)
            lanzar.assert_called_once()
            self.assertIn("página 2", datos["motivo"])
            self.assertFalse(self.salida.exists())
            self.clase.assert_not_called()
        self.ejecutar("--ppp", "72", "--paginas", "1")
        self.reg.procesar.assert_called_once()

    def test_cancelacion_y_error_no_publican_ni_retienen_destino(self):
        with patch.object(invocacion, "hilo_cancelado", return_value=True):
            self.ejecutar(rc=130)
            self.reg.procesar.assert_not_called()
        self.reg.procesar.side_effect = [KeyboardInterrupt, sidecar.ErrorTrabajador("timeout"),
                                        lectura()]
        self.ejecutar(rc=130)
        self.ejecutar(rc=1)
        self.assertTrue(self.ejecutar()["ok"])
