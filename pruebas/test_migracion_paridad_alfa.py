"""Contrato I2 de referencia y paridad del experimento R4 cuando está instalado."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
import zlib

from bench.migracion.casos_alfa import WEBP, WEBP_GRADIENTE, WEBP_VP8L, _bloque, png
from filex import contrato, verificador as v

try:
    import filex_r4
except ModuleNotFoundError as exc:
    if exc.name != "filex_r4":
        raise
    filex_r4 = None
else:
    from bench.migracion.r4_native import activar


def _riff(trozos):
    return b"RIFF" + struct.pack("<I", len(trozos) + 4) + b"WEBP" + trozos


def _trozo(tipo, cuerpo):
    return tipo + struct.pack("<I", len(cuerpo)) + cuerpo + bytes(len(cuerpo) % 2)


# VP8 real de 16×16, con y sin el plano ALPH.
_VP8 = WEBP[WEBP.index(b"VP8 "):]
_OPACO = _riff(_VP8)


def _con_alph(cuerpo):
    return _riff(WEBP[12:30] + _trozo(b"ALPH", cuerpo) + _VP8)


def _lectura(ruta, formato, exacto):
    lector = v._alfa_min_png if formato == "png" else v._alfa_min_webp
    try:
        directo = lector(ruta, exacto=exacto, acotado=True)
    except (ValueError, OSError, IndexError, struct.error, zlib.error) as exc:
        directo = (type(exc), str(exc))
    sonda = {"firma": formato, "categoria": "imagen"}
    medida = v._medir_alfa_i2(ruta, sonda, lector, exacto=exacto)
    return directo, medida, sonda


def _verificar(entrada, salida, censo):
    resultado = contrato.verificar(str(salida), str(entrada), {"destino": "webp"}, censo)
    del resultado["ms"]
    return resultado


class ParidadAlfa(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory()))

    def comparar(self, funcion, *args):
        referencia = funcion(*args)
        if filex_r4 is not None:
            with activar():
                self.assertEqual(funcion(*args), referencia)
        return referencia

    def leer(self, formato, datos, exacto=False):
        ruta = self.raiz / ("imagen." + formato)
        ruta.write_bytes(datos)
        directo, medida, original = self.comparar(_lectura, str(ruta), formato, exacto)
        self.assertEqual(original, {"firma": formato, "categoria": "imagen"})
        if isinstance(directo, tuple):
            esperado = dict(original, alfa_no_evaluable=directo[1])
        elif not directo["evaluable"]:
            esperado = dict(original, alfa_no_evaluable=directo["motivo"])
        else:
            esperado = dict(original, alfa_no_evaluable=None, tiene_alfa=directo["tiene_alfa"],
                            alfa_min=directo["alfa_min"], alfa_no_trivial=directo["alfa_min"] < .999)
        self.assertEqual(medida, esperado)
        return directo

    def test_png_corte_anticipado_y_exacto(self):
        for ancho, alto in ((1, 1), (9, 1), (1, 8), (17, 15), (256, 256)):
            for tipo, alfa in (("opaco", 255), ("parcial", 128), ("transparente", 0)):
                datos = png(ancho, alto, tipo)
                for exacto in (False, True):
                    with self.subTest(ancho=ancho, alto=alto, tipo=tipo, exacto=exacto):
                        r = self.leer("png", datos, exacto)
                        self.assertEqual(r["alfa_min"], alfa / 255)
                        self.assertEqual(r["primer_transparente"],
                                         None if alfa == 255 else (ancho // 2, alto // 2))
                        self.assertEqual(r["exacto"], exacto or alfa != 128)
                        completo = alfa == 255 or (alfa == 128 and exacto)
                        self.assertEqual(r["filas_leidas"], alto if completo else alto // 2 + 1)

    def test_webp_con_y_sin_compresion(self):
        for datos, minimo, posicion, via in (
            (_OPACO, 1., None, "cabecera"),
            (WEBP, 128 / 255, (8, 8), "ALPH comprimido sin perdida (VP8L)"),
            (WEBP_VP8L, 128 / 255, (8, 8), "VP8L"),
            (WEBP_GRADIENTE, 0., (0, 0), "ALPH comprimido sin perdida (VP8L)"),
        ):
            with self.subTest(via=via, minimo=minimo):
                r = self.leer("webp", datos)
                self.assertEqual((r["alfa_min"], r["primer_transparente"], r["via"]),
                                 (minimo, posicion, via))
        for filtro in range(4):
            with self.subTest(filtro=filtro):
                datos = _con_alph(bytes([filtro << 2]) + bytes(range(256)))
                self.assertEqual(self.leer("webp", datos)["via"], f"ALPH crudo (filtro {filtro})")

    def test_presupuesto_pixeles(self):
        # magick png:- -define webp:lossless=true webp:- sobre png(ancho, 256, "opaco").
        dentro = bytes.fromhex("5249464624000000574542505650384c180000002fffc03f00"
                               "07d0b08e14b5ff010045faff9f22fa9ffadf7f")
        fuera = bytes.fromhex("5249464628000000574542505650384c1b0000002f00c13f00"
                              "07d0b08e14b5ff012141e2fff53622fa9ff19fff030000")
        self.assertEqual(self.leer("webp", dentro)["alfa_min"], 1.)
        self.assertEqual(self.leer("webp", fuera),
                         (ValueError, "WebP fuera del presupuesto de píxeles"))
        self.assertEqual(self.leer("png", png(257, 256, "parcial")),
                         (ValueError, "PNG fuera de la comprobación automática de alfa"))

    def test_presupuesto_bytes(self):
        limite = 1 << 20
        base = png(16, 16, "parcial")
        for extra in (0, 1):
            relleno = _bloque(b"ruSt", bytes(limite + extra - len(base) - 12))
            datos = base[:-12] + relleno + base[-12:]
            r = self.leer("png", datos)
            if extra:
                self.assertEqual(r, (ValueError, "PNG fuera de la comprobación automática de alfa"))
            else:
                self.assertEqual(r["alfa_min"], 128 / 255)
        for extra in (0, 2):  # RIFF rellena a número par de bytes.
            relleno = _trozo(b"JUNK", bytes(limite + extra - len(WEBP) - 8))
            r = self.leer("webp", _riff(WEBP[12:] + relleno))
            if extra:
                self.assertEqual(r, (ValueError, "WebP demasiado grande o incompleto"))
            else:
                self.assertEqual(r["alfa_min"], 128 / 255)

    def test_png_truncado_corrupto_o_incoherente(self):
        base = png(2, 2, "transparente")
        def con_idat(flujo):
            return base[:33] + _bloque(b"IDAT", flujo) + base[-12:]

        self.assertEqual(self.leer("png", base[:-1]),
                         (ValueError, "PNG fuera de la comprobación automática de alfa"))
        self.assertEqual(self.leer("png", b"")["motivo"], "IHDR ilegible")
        self.assertIs(self.leer("png", con_idat(b"corrupto"))[0], zlib.error)
        self.assertEqual(self.leer("png", con_idat(zlib.compress(b"\x05" + bytes(17))))["motivo"],
                         "filtro PNG 5 desconocido")
        # Incluso una primera fila transparente exige validar el flujo completo.
        valido = zlib.compress(bytes(18))
        for flujo in (valido[:-1], valido + b"x", zlib.compress(bytes(19))):
            with self.subTest(flujo=flujo):
                self.assertEqual(self.leer("png", con_idat(flujo)),
                                 (ValueError, "IDAT incompleto o de tamaño incoherente"))

    def test_webp_truncado_corrupto_o_incoherente(self):
        self.assertEqual(self.leer("webp", b"")["motivo"], "no es un RIFF/WEBP")
        for datos, motivo in (
            (WEBP[:-1], "WebP demasiado grande o incompleto"),
            (_riff(WEBP[12:-2]), "WebP incompleto o ambiguo"),
            (_con_alph(b"\x40"), "bits reservados de ALPH"),
            (_con_alph(bytes(256)), "plano ALPH de tamaño incoherente"),
            (_riff(WEBP_VP8L[12:] * 2), "VP8L repetido"),
        ):
            with self.subTest(motivo=motivo):
                self.assertEqual(self.leer("webp", datos), (ValueError, motivo))
        self.assertEqual(self.leer("webp", _con_alph(b"\x02"))["motivo"],
                         "compresion ALPH 2 desconocida")
        # RIFF completo, pero corte dentro de los símbolos VP8L del plano.
        truncado = _con_alph(WEBP_GRADIENTE[38:150])
        self.assertIn("VP8L del plano alfa ilegible", self.leer("webp", truncado)["motivo"])

    def test_contrato_hallazgos_y_seis_controles(self):
        entrada, salida = self.raiz / "a.png", self.raiz / "b.webp"
        entrada.write_bytes(png(16, 16, "parcial"))
        for datos, veredicto, severidad in (
            (WEBP, "ok", []), (_OPACO, "fallo", ["fallo"]),
            (WEBP[:-1], "ok_parcial", ["informativo"]),
        ):
            with self.subTest(veredicto=veredicto):
                salida.write_bytes(datos)
                antes = {entrada.name: entrada.stat().st_size}
                censo = {"antes": {str(self.raiz): antes},
                         "despues": {str(self.raiz): {**antes, salida.name: len(datos)}}}
                r = self.comparar(_verificar, entrada, salida, censo)
                self.assertEqual(r["veredicto"], veredicto)
                self.assertEqual(len(r["cobertura"]), 6)
                faltan = {k for k, valor in r["cobertura"].items() if not valor}
                self.assertEqual(faltan, {"4_alfa"} if veredicto == "ok_parcial" else set())
                self.assertEqual([h["severidad"] for h in r["hallazgos"] if h["regla"] == "I2"],
                                 severidad)

    @unittest.skipIf(filex_r4 is None, "Extensión experimental filex_r4 ausente")
    def test_cruces_nativos_y_planos_completos(self):
        # El mínimo por sí solo no detectaría un error en los otros píxeles.
        residuos = bytes((i * 71 + 11) % 256 for i in range(256))
        previo = bytearray(reversed(residuos))

        def planos():
            return ([v._desfiltrar_carril(f, residuos, previo) for f in range(1, 5)],
                    [v._alph_desfiltrar(residuos, 16, 16, f) for f in range(1, 4)],
                    v._vp8l_decodificar(WEBP_GRADIENTE[39:186], 16, 16, plano_alfa=True))

        referencia = planos()
        with activar() as stats:
            self.assertEqual(planos(), referencia)
        self.assertGreater(stats["llamadas_png"], 0)
        self.assertGreater(stats["llamadas_alph"], 0)
        self.assertGreater(stats["llamadas_vp8l"], 0)
        self.assertEqual(stats["bytes_copiados_png"], 4 * len(previo))
        self.assertGreater(stats["bytes_copiados_webp"], 0)
        self.assertEqual(stats["bytes_copiados"],
                         stats["bytes_copiados_png"] + stats["bytes_copiados_webp"])

    @unittest.skipIf(filex_r4 is None, "Extensión experimental filex_r4 ausente")
    def test_vp8l_rgba_y_retorno_a_python(self):
        # El mismo flujo sin transformaciones, ahora con cabecera VP8L.
        datos = b"\x2f" + struct.pack("<I", 15 | (15 << 14) | (1 << 28)) + WEBP_GRADIENTE[39:186]
        con_paleta = WEBP_VP8L[20:]
        original = v._vp8l_decodificar
        with activar() as stats:
            for flujo in (datos, con_paleta):
                self.assertEqual(v._vp8l_decodificar(flujo, None, None), original(flujo, None, None))
        self.assertIs(v._vp8l_decodificar, original)
        self.assertEqual(stats["llamadas_vp8l"], 1)
        self.assertEqual(stats["fallback_vp8l"], 1)
