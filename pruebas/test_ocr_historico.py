"""Integration contracts for regional OCR using synthetic worker messages."""

from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from filex import cli, nucleo, ocr, ocr_historico, ocr_pdf, sidecar
from filex.ocr_regional_worker import leer_tsv
from pruebas.test_ocr import png


def region(i):
    return dict(id=f"r{i:04d}", tipo="renglon", bbox=[0, 10*i, 200, 10*i + 10],
                tinta=True, fila=i, columna=None, giro=0, alertas=[])


def resultado(motor, texto, **datos):
    return dict(ok=True, motor=motor, dispositivo="cpu", texto=texto, chars=len(texto),
                proveedor="CPU" if motor == "tesseract" else "CPUExecutionProvider",
                version="demo", modelo=motor, idioma="spa" if motor == "tesseract" else "multilingüe",
                evidencia=datos)


class Regional(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.src = self.root / "original.png"
        self.src.write_bytes(png(320, 200))
        self.out = self.root / "lectura.txt"
        self.data = self.root / "lectura.json"
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = nucleo.FileX(raices_lectura=[str(self.root)])
        self.opciones = dict(perfil_documental="registro_historico", dispositivo="cpu",
                             salida_json=str(self.data), idioma="es")
        self.calls = []
        self.enterContext(patch.object(sidecar.Registro, "procesar", side_effect=self.procesar))

    def procesar(self, motor, ruta, **kw):
        self.calls.append(motor)
        self.assertTrue(kw["evidencia"])
        self.assertEqual(kw["dispositivo"], "cpu")
        if motor == "tesseract":
            return resultado(motor, "Nombre", cajas=[dict(bbox=[1, 11, 60, 17], texto="Nombre")])
        if "recortes" in kw:
            return resultado(motor, "", alternativas=[
                dict(id=r["id"], texto="0316", estado="ok") for r in kw["recortes"]])
        return resultado(motor, "Nombre", cajas=[dict(bbox=[1, 11, 60, 17], texto="Nombre")],
                         dimensiones=[320, 200], regiones=[region(i) for i in range(1, 19)])

    def test_regional_publication_and_private_replay(self):
        info = ocr.reconocer_trabajo(self.fx, str(self.src), str(self.out), self.opciones, 30)
        self.assertTrue(info["ok"], info)
        self.assertEqual(info["regiones_reintentadas"], 16)
        self.assertEqual(self.calls, ["rapidocr", "tesseract"] + ["rapidocr"]*4)
        self.assertNotIn("Nombre", json.dumps(info))
        self.assertNotIn("0316", json.dumps(info))
        doc = json.loads(self.data.read_bytes())
        self.assertEqual(ocr_historico.render(doc, original=True), "Nombre")
        self.assertEqual(ocr_historico.render(doc).encode(), self.out.read_bytes())
        self.assertIn("[Revisar r0002 · rapidocr] 0316", ocr_historico.render(doc))
        regiones = doc["pages"][0]["regiones"]
        self.assertIn("limite_de_reintentos", regiones[-1]["diagnostico"]["alertas"])
        regiones[0]["lecturas"][0]["texto"] = "otro"
        with self.assertRaises(ValueError):
            ocr_historico.render(doc)

    def test_all_profiles_and_no_optional_passes(self):
        for perfil in ocr.PERFILES_HISTORICOS:
            with self.subTest(perfil=perfil):
                args = cli.construir_parser().parse_args([
                    "ocr", "in.png", "out.txt", "--perfil-documental", perfil,
                    "--no-verificar-cobertura", "--no-recuperar-omisiones"])
                opciones = dict(self.opciones, perfil_documental=args.perfil_documental,
                                verificar_cobertura=args.verificar_cobertura,
                                recuperar_omisiones=args.recuperar_omisiones)
                info = ocr.reconocer(self.fx, str(self.src), str(self.out), **opciones)
                self.assertEqual(self.calls, ["rapidocr"])
                self.assertEqual(info["regiones_reintentadas"], 0)
                self.assertEqual(self.out.read_bytes(), b"Nombre")
                self.calls.clear()
                self.data.unlink()
                self.out.unlink()

    def test_native_text_and_color_request(self):
        self.src = self.root / "original.pdf"
        self.src.write_bytes(b"%PDF-1.4\n")
        with patch.object(ocr_pdf, "preparar", return_value=[ocr_pdf.Pagina(1, None, "Literal")]) as pdf:
            ocr.reconocer(self.fx, str(self.src), str(self.out), **self.opciones)
        self.assertTrue(pdf.call_args.kwargs["color"])
        self.assertEqual(self.calls, [])
        self.assertEqual(ocr_historico.render(json.loads(self.data.read_bytes())), "Literal")

    def test_incompatible_options(self):
        for cambios in (dict(perfil_documental=None, salida_json=None, verificar_cobertura=True),
                        dict(perfil_documental="chino_auto", recuperar_omisiones=True, idioma="auto"),
                        dict(chino_historico="v6"), dict(recuperar_omisiones=1),
                        dict(por_filas=True), dict(motor="tesseract")):
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                ocr.validar("in.png", "out.txt", **(self.opciones | cambios))

    def test_tsv_and_line_boundaries(self):
        tsv = ("level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
               "5\t1\t1\t1\t1\t1\t11\t12\t10\t9\t94.5\tUno\n"
               "5\t1\t1\t1\t2\t1\t11\t32\t10\t9\t89\tDos")
        datos = leer_tsv(tsv)
        self.assertEqual(datos["text"], "Uno\nDos")
        self.assertEqual(datos["cajas"][0]["bbox"], [11, 12, 21, 21])
        borde = "\n5\t1\t14\t1\t1\t1\t0\t0\t2765\t1727\t95.000000\t \n"
        self.assertEqual(leer_tsv(tsv + borde), datos)
        with self.assertRaises(ValueError):
            leer_tsv((tsv + borde).strip())
        with self.assertRaises(ValueError):
            leer_tsv("respuesta de texto simple")

    def test_worker_keeps_last_blank_tsv_field(self):
        tsv = ("level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
               "5\t1\t1\t1\t1\t1\t11\t12\t10\t9\t94.5\tUno\n"
               "5\t1\t14\t1\t1\t1\t0\t0\t2765\t1727\t95.000000\t \n")
        peticion = json.dumps(dict(orden="ocr", ruta="lectura.png", evidencia=True))
        respuesta = StringIO()
        with (patch("sys.stdin", StringIO(peticion)), patch("sys.stdout", respuesta),
              patch.object(sidecar, "buscar_tesseract", return_value="tesseract"),
              patch("subprocess.check_output", side_effect=["tesseract 5", "spa\neng\n", tsv])):
            sidecar._trabajador("tesseract", "cpu")
        resultado = json.loads(respuesta.getvalue().splitlines()[-1])
        self.assertTrue(resultado["ok"])
        self.assertEqual(resultado["texto"], "Uno")
        self.assertEqual(len(resultado["evidencia"]["cajas"]), 1)
