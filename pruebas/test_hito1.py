"""Pruebas del hito 1. Biblioteca estándar, sin dependencias.

    python -m unittest discover -s pruebas -v

Cada prueba cita la medición de la que sale. Las que comprueban una POLÍTICA y
no una medición lo dicen: no todo lo que hay que probar está medido, pero sí hay
que saber cuál es cuál.
"""

from __future__ import annotations

import os
import contextlib
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from filex import formatos, invocacion  # noqa: E402
from filex.confinamiento import (Confinamiento, Denegado, _norm,  # noqa: E402
                                 nombre_seguro)
from filex.grafo import REAL, Arista, Grafo  # noqa: E402
from filex.nucleo import FileX  # noqa: E402
from filex.trabajo import DirectorioDeTrabajo  # noqa: E402

#: `.github/workflows/suite.yml` no instala ningún motor externo -- el
#: runner de Linux puede llegar aquí sin `ffmpeg` (C42, `bench/ci-y-contrato.md`
#: §1: MEDIDO dentro de un contenedor `python:3.12-slim-bookworm` limpio, sin
#: red, `shutil.which("ffmpeg")` es `None`). `HAY_ALGUN_MOTOR` no es una
#: suposición: pregunta a `FileX()` lo mismo que la prueba de abajo.
HAY_ALGUN_MOTOR = len(FileX().disponibles) > 0
HAY_IMAGEMAGICK = shutil.which("magick") is not None


def _es_real(ruta: str) -> bool:
    """`os.path.exists()`/`isfile()` son `True` tambien para un puntero de Git
    LFS sin descargar --~130 B de texto que empiezan por
    `version https://git-lfs...`--: un guarda que comprueba EXISTENCIA no
    protege de nada (trampa 107). Se mira la CABECERA."""
    try:
        with open(ruta, "rb") as fh:
            return not fh.read(40).startswith(b"version https://git-lfs")
    except OSError:
        return False


class ArranqueCLI(unittest.TestCase):
    def test_conversion_directa_y_corta_con_raices(self):
        from filex import cli

        for orden in (["convertir"], []):
            with self.subTest(orden=orden), patch.object(cli, "FileX") as fx, \
                    patch.object(cli, "_convertir", return_value=0) as convertir, \
                    patch.object(cli, "construir_parser", wraps=cli.construir_parser) as parser:
                self.assertEqual(cli.main(["--raiz", "a", "--raiz=b", *orden,
                                           "a/in.png", "b/out.webp", "--json"]), 0)
                parser.assert_called_once_with(solo_conversion=True)
                fx.assert_called_once_with(raices_lectura=["a", "b"], entrada_unica="a/in.png")
                args = convertir.call_args.args[1]
                self.assertEqual((args.entrada, args.salida, args.json), ("a/in.png", "b/out.webp", True))

    def test_seleccion_y_exportacion_conservan_sus_opciones(self):
        from filex import cli

        parser = cli.construir_parser(solo_conversion=True)
        entrada = ["convertir", "a.pdf", "b.png", "--pagina", "2"]
        self.assertEqual(parser.parse_args(entrada).pagina, 2)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            parser.parse_args([*entrada, "--fotograma", "3"])
        self.assertEqual(exc.exception.code, 2)
        args = parser.parse_args(["exportar-paginas", "a.pdf", "b", "--formato", "jpg"])
        self.assertEqual(args.formato, "jpg")
        self.assertIs(args.func, cli._exportar_paginas)

    def test_error_de_raiz_conserva_la_ayuda_global(self):
        from filex import cli

        errores = io.StringIO()
        with contextlib.redirect_stderr(errores), self.assertRaises(SystemExit) as exc:
            cli.main(["--raiz", "--version", "convertir", "a.png", "b.webp"])
        self.assertEqual(exc.exception.code, 2)
        self.assertIn("certificar", errores.getvalue())


class ElegirBien(unittest.TestCase):
    """El criterio de aceptación que de verdad demuestra la tesis del hito 1.

    «Explica por qué RECHAZA un camino que rasteriza cuando el destino admite
    texto.» Con los tres motores nativos de esta máquina **el caso no se puede
    montar**, porque ninguno escribe un formato con texto desde otro formato con
    texto salvo `pdf→pdf`, que es el mismo formato. Eso no es una excusa: es lo
    que midió `bench/fidelidad-caminos.md` §1.4 («dos de los tres ejemplos
    estrella son inalcanzables aquí»). Así que el mecanismo se prueba con un
    grafo sintético, y queda dicho que la prueba de integración necesita el
    motor documental del hito 5.
    """

    def setUp(self):
        # docx →(pandoc)→ pdf   conserva el texto
        # docx →(magick)→ png →(magick)→ pdf   lo rasteriza: mismo destino, un
        # salto MÁS, pero un grafo que cuente saltos elegiría el segundo si el
        # primero costara más.
        self.g = Grafo([
            Arista("docx", "pdf", "pandoc", estado=REAL, coste=5.0),
            Arista("docx", "png", "magick", estado=REAL, coste=1.0, rasteriza=True),
            Arista("png", "pdf", "magick", estado=REAL, coste=1.0),
        ])

    def test_prefiere_el_camino_que_conserva_el_texto_aunque_sea_mas_caro(self):
        d = self.g.camino("docx", "pdf")
        self.assertTrue(d.hay)
        self.assertEqual(d.camino.formatos, ["docx", "pdf"])
        self.assertFalse(d.camino.rasteriza)

    def test_y_dice_por_que_descarto_el_otro(self):
        d = self.g.camino("docx", "pdf")
        motivos = [m for _, m in d.rechazados]
        self.assertTrue(any("rasteriza" in m for m in motivos), motivos)
        self.assertTrue(any("admite texto" in m for m in motivos), motivos)

    def test_si_el_destino_NO_admite_texto_rasterizar_deja_de_ser_caro(self):
        # La penalización no es una fobia a rasterizar: es que el DESTINO admita
        # texto. Hacia png, el camino corto gana.
        d = self.g.camino("docx", "png")
        self.assertEqual(d.camino.formatos, ["docx", "png"])

    def test_si_el_unico_camino_rasteriza_no_se_calla(self):
        g = Grafo([
            Arista("svg", "png", "magick", estado=REAL, rasteriza=True),
            Arista("png", "pdf", "magick", estado=REAL),
        ])
        d = g.camino("svg", "pdf")
        self.assertTrue(d.hay)
        self.assertIn("ÚNICO camino", d.aviso)

    def test_una_transcodificacion_NO_es_una_recodificacion(self):
        """Regresión: la penalización por pérdida iba en la arista y estaba mal.

        `mkv→mp3` es UNA codificación con pérdida. Penalizarla por «origen con
        pérdida y destino con pérdida» hacía que el grafo prefiriera
        `mkv→flac→mp3`: un salto más, un intermedio enorme y exactamente la
        misma codificación al final. Lo que se cuenta son los saltos que
        ESCRIBEN con pérdida, y se perdona el primero.
        """
        g = Grafo([
            Arista("mkv", "mp3", "ffmpeg", estado=REAL),
            Arista("mkv", "flac", "ffmpeg", estado=REAL),
            Arista("flac", "mp3", "ffmpeg", estado=REAL),
        ])
        d = g.camino("mkv", "mp3")
        self.assertEqual(d.camino.formatos, ["mkv", "mp3"])

    def test_pero_dos_codificaciones_con_perdida_SI_se_penalizan(self):
        g = Grafo([
            Arista("wav", "mp3", "ffmpeg", estado=REAL, coste=1.0),
            Arista("wav", "opus", "ffmpeg", estado=REAL, coste=1.0),
            Arista("opus", "mp3", "ffmpeg", estado=REAL, coste=0.1),
        ])
        d = g.camino("wav", "mp3")
        self.assertEqual(d.camino.formatos, ["wav", "mp3"])

    def test_una_arista_sondeada_y_muerta_no_se_usa(self):
        # El 41,0 % de las aristas declaradas no existen. Marcarla `nominal` la
        # saca del grafo; no la deja «por si acaso».
        g = Grafo([
            Arista("a", "b", "m1", estado="nominal"),
            Arista("a", "c", "m2", estado=REAL),
            Arista("c", "b", "m2", estado=REAL),
        ])
        d = g.camino("a", "b")
        self.assertEqual(d.camino.formatos, ["a", "c", "b"])


class CuandoNoHayCamino(unittest.TestCase):
    """«Cuando no hay camino, explica por qué» — criterio de aceptación."""

    def test_nadie_escribe_el_destino(self):
        g = Grafo([Arista("png", "webp", "magick", estado=REAL)])
        d = g.camino("png", "docx")
        self.assertFalse(d.hay)
        self.assertIn("escribe", d.motivo)
        self.assertIn("docx", d.motivo)

    def test_nadie_lee_el_origen(self):
        g = Grafo([Arista("png", "webp", "magick", estado=REAL)])
        d = g.camino("psd", "webp")
        self.assertFalse(d.hay)
        self.assertIn("lee", d.motivo)

    def test_se_escribe_pero_desde_un_formato_inalcanzable(self):
        g = Grafo([
            Arista("png", "webp", "magick", estado=REAL),
            Arista("docx", "pdf", "pandoc", estado=REAL),
        ])
        d = g.camino("png", "pdf")
        self.assertFalse(d.hay)
        self.assertIn("docx", d.motivo)


class Confinar(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="filex-test-")
        self.addCleanup(shutil.rmtree, self.base)
        self.permitido = os.path.join(self.base, "permitido")
        self.vecino = os.path.join(self.base, "permitido_secreto")
        os.makedirs(self.permitido, exist_ok=True)
        os.makedirs(self.vecino, exist_ok=True)
        self.c = Confinamiento([self.permitido])

    @unittest.skipUnless(sys.platform == "win32", "alias NTFS 8.3")
    def test_raiz_corta_conserva_el_control_de_lectura_y_escritura(self):
        import ctypes
        buf = ctypes.create_unicode_buffer(4096)
        n = ctypes.windll.kernel32.GetShortPathNameW(self.permitido, buf, len(buf))
        if not 0 < n < len(buf) or "~" not in buf.value:
            self.skipTest("la unidad no proporciona un alias corto")
        c = Confinamiento([buf.value], [buf.value])
        entrada = os.path.join(buf.value, "x.txt")
        with open(entrada, "wb") as f:
            f.write(b"FileX")
        self.assertEqual(c.resolver(entrada), os.path.realpath(entrada))
        self.assertEqual(c.resolver(buf.value, escritura=True), os.path.realpath(buf.value))
        anclada = c.abrir_confinado(entrada)
        try:
            self.assertEqual(os.read(anclada.fd, 5), b"FileX")
        finally:
            anclada.cerrar()
        with self.assertRaises(Denegado):
            c.resolver(self.vecino, escritura=True)

    def test_R2_el_vecino_con_el_mismo_prefijo_NO_entra(self):
        # Sin el `+ os.sep`, la raíz `permitido` deja pasar `permitido_secreto`.
        f = os.path.join(self.vecino, "x.txt")
        open(f, "w").close()
        with self.assertRaises(Denegado):
            self.c.resolver(f)

    def test_lo_que_esta_dentro_si_entra(self):
        f = os.path.join(self.permitido, "x.txt")
        open(f, "w").close()
        self.assertTrue(self.c.puede_leer(f))

    def test_R4_prohibido_y_no_existe_dan_EL_MISMO_mensaje(self):
        # Distinguirlos convierte el conversor en un oráculo de existencia del
        # disco ajeno. Tres fugas distintas se midieron por no hacerlo.
        try:
            self.c.resolver(os.path.join(self.vecino, "existe_no.txt"))
        except Denegado as e:
            m1 = str(e)
        try:
            self.c.resolver(os.path.join(self.permitido, "..", "fuera.txt"))
        except Denegado as e:
            m2 = str(e)
        self.assertEqual(m1, m2)
        self.assertNotIn(self.base, m1)  # y no filtra la ruta

    def test_R17_una_ruta_absurdamente_larga_se_rechaza_SIN_tocar_el_disco(self):
        # `realpath` es un vector de DoS: ~6.000 componentes cuestan 5-16 s.
        larga = os.path.join(self.permitido, *(["a"] * 500))
        with self.assertRaises(Denegado):
            self.c.resolver(larga)

    def test_R6_sin_raices_no_se_arranca(self):
        with self.assertRaises(ValueError):
            Confinamiento([])

    def test_R12_nombres_de_salida(self):
        self.assertTrue(nombre_seguro("salida.webp"))
        self.assertFalse(nombre_seguro(".."))
        self.assertFalse(nombre_seguro("a/b.png"))
        if sys.platform == "win32":
            self.assertFalse(nombre_seguro("x.txt:oculto"))  # ADS: W9 lo concedió
            self.assertFalse(nombre_seguro("CON.txt"))
            self.assertFalse(nombre_seguro("x.png."))


class RaicesMixtasN35(unittest.TestCase):
    """N35 (`bench/raices-mixtas.md`): una raíz que no confina se PODA.

    Antes, `_preparar` lanzaba `ValueError` en cuanto UNA raíz no confinaba,
    así que un cliente que declarase `["C:\\", <un directorio legítimo>]`
    perdía **también** el legítimo. Es el reverso exacto de la fuga de N7
    —aquélla abría de más, ésta cerraba de más— y el mismo `except ValueError`
    de `mcp.py` tapaba las dos, así que arreglar una sin reabrir la otra es
    todo el asunto.
    """

    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="filex-n35-")
        self.addCleanup(shutil.rmtree, self.base, ignore_errors=True)
        self.legit = os.path.join(self.base, "legit")
        self.escr = os.path.join(self.base, "escr")
        self.hermano = os.path.join(self.base, "hermano")
        for d in (self.legit, self.escr, self.hermano):
            os.makedirs(d, exist_ok=True)
        self.dentro = os.path.join(self.legit, "dentro.txt")
        self.fuera = os.path.join(self.hermano, "fuera.txt")
        for p in (self.dentro, self.fuera):
            open(p, "w").close()
        #: La raíz que no confina. En POSIX no existe una «raíz de unidad»
        #: distinta de `/`, y `/` es exactamente el caso: `dirname('/') == '/'`.
        self.inerte = "C:\\" if sys.platform == "win32" else "/"

    # ------------------------------------------------ el defecto que se cierra

    def test_una_raiz_que_no_confina_NO_se_lleva_por_delante_a_las_demas(self):
        """MEDIDO: antes esto era `ValueError` y la sesión perdía el acceso."""
        for orden in (["A", "B"], ["B", "A"]):
            raices = [self.inerte if o == "A" else self.legit for o in orden]
            with self.subTest(orden="".join(orden)):
                c = Confinamiento(raices)
                self.assertEqual(c.lectura, [_norm(os.path.abspath(self.legit))],
                                 "la raíz inerte se poda y la legítima se queda")
                self.assertTrue(c.puede_leer(self.dentro))

    # ------------------------- y las tres cosas que NO puede hacer el arreglo

    def test_podar_NO_reabre_N7_sin_ninguna_raiz_util_sigue_sin_arrancar(self):
        """R6 intacta: es la celda que demuestra que no se reabrió la fuga.

        Si la poda se lleva TODAS las raíces de lectura, el constructor tiene
        que lanzar igual que antes de N35 — `mcp.py` lo traduce a
        `sin_acceso = True`, y lo que la fuga de N7 producía era justo lo
        contrario, `confinamiento = None` con `sin_acceso = False`.
        """
        with self.assertRaises(ValueError):
            Confinamiento([self.inerte])
        with self.assertRaises(ValueError):
            Confinamiento([self.inerte, self.inerte])

    def test_que_concede_de_verdad_una_raiz_de_unidad_SIN_podarla(self):
        """Qué concede la raíz podada, ejercitando `_dentro` con ella PRESENTE.

        **Esta prueba nació vacua y se reescribió** (trampa 109). La primera
        versión construía `Confinamiento([legit, inerte])` y afirmaba que nada
        bajo la raíz de unidad se leía — cierto, **pero porque `_preparar` ya
        la había podado**, no porque fuera inerte. El `assert` no podía
        distinguir las dos cosas, así que no probaba la afirmación de la que
        colgaba su nombre. La única forma de ejercitarla es **saltarse
        `_preparar`** y poner la raíz en `lectura` a mano.

        Y hecho así, la afirmación de la que colgaba resulta FALSA: `_dentro`
        es `c == r or c.startswith(r + os.sep)`, y aunque la barra doble mata
        la segunda rama, **la primera acepta la propia raíz**.
        """
        c = Confinamiento([self.legit])
        raiz = _norm(os.path.abspath(self.inerte))
        c.lectura = [raiz]                       # como si NO se hubiera podado

        # Lo que sí concede: exactamente un camino, ella misma.
        self.assertTrue(c._dentro(raiz, [raiz]),
                        "la rama `c == r` de `_dentro` acepta la propia raíz")
        # Y ningún descendiente, que es la mitad que la barra doble sí mata.
        for hijo in (os.path.join(self.inerte, "Windows"),
                     os.path.join(self.inerte, "Windows", "win.ini"),
                     self.legit):
            self.assertFalse(c._dentro(_norm(os.path.abspath(hijo)), [raiz]),
                             "%s no debería casar con la raíz de unidad" % hijo)

    def test_podar_no_puede_conceder_porque_ese_acceso_NUNCA_existio(self):
        """El motivo bueno, y no depende de qué conceda la raíz podada.

        Con el código anterior, `_preparar` lanzaba **antes de devolver**, así
        que un `Confinamiento` construido no pudo contener jamás una raíz de
        unidad. La poda no quita un acceso que nunca llegó a existir. Lo que
        se afirma aquí es esa imposibilidad, sobre el objeto ya construido.
        """
        c = Confinamiento([self.legit, self.inerte])
        raiz = _norm(os.path.abspath(self.inerte))
        self.assertNotIn(raiz, c.lectura)
        self.assertNotIn(raiz, c.escritura)
        # Y por tanto tampoco se puede alcanzar el único camino que concedía.
        with self.assertRaises(Denegado):
            c.resolver(self.inerte)

    def test_podar_solo_QUITA_el_resultado_es_subconjunto_de_lo_declarado(self):
        """No hay forma de que la poda AÑADA una raíz: la propiedad, afirmada."""
        declaradas = [self.inerte, self.legit, self.escr]
        c = Confinamiento(declaradas)
        norm = {_norm(os.path.abspath(r)) for r in declaradas}
        self.assertTrue(set(c.lectura) <= norm)
        self.assertEqual(len(c.lectura), 2)

    # ------------------------------------------------------ el eje ESCRITURA

    def test_declarar_escritura_y_que_ninguna_confine_es_un_ERROR_no_un_silencio(self):
        """Trampa 43/44: separar «no declaré» de «declaré y ninguna sirve».

        La guarda R6 mira sólo la lectura, así que al podar aparecía un camino
        nuevo hasta `escritura == []`: toda la escritura denegada en silencio
        donde antes había un error.

        **Y se comprueba de qué guarda sale el error, no sólo que salga**: con
        el código de antes de N35 esto también lanzaba `ValueError`, pero desde
        `_preparar` —o sea por el motivo viejo—, así que un `assertRaises` a
        secas pasa en las dos versiones y no demuestra nada (trampa 109). Lo
        que sólo puede ocurrir con la guarda nueva es que el mensaje hable de
        la ESCRITURA.
        """
        with self.assertRaises(ValueError) as ctx:
            Confinamiento([self.legit], [self.inerte])
        self.assertIn("escritura", str(ctx.exception),
                      "el error tiene que venir de la guarda de escritura (N35), "
                      "no del rechazo global que `_preparar` hacía antes")

    def test_no_declarar_escritura_sigue_siendo_legitimo(self):
        """El otro lado de la misma moneda: `[]` y `None` no son un error."""
        c = Confinamiento([self.legit], [])          # solo lectura, a propósito
        self.assertEqual(c.escritura, [])
        with self.assertRaises(Denegado):
            c.resolver(self.escr, escritura=True)
        d = Confinamiento([self.legit], None)        # hereda la de lectura
        self.assertEqual(d.escritura, d.lectura)

    def test_la_escritura_MIXTA_conserva_la_raiz_util(self):
        c = Confinamiento([self.legit], [self.inerte, self.escr])
        self.assertEqual(c.escritura, [_norm(os.path.abspath(self.escr))])
        self.assertTrue(c.resolver(self.escr, escritura=True))
        with self.assertRaises(Denegado):
            c.resolver(self.hermano, escritura=True)

    # -------------------------------------------- la superficie del NÚCLEO

    def test_por_el_NUCLEO_una_raiz_mixta_resuelve_su_propia_raiz(self):
        """La validación vive en el núcleo, así que se comprueba por ahí.

        `FileX._resolver()` es la vía de la CLI, el watcher y la API HTTP —
        tres de las cuatro superficies—, y con `confinamiento is None` devuelve
        la ruta tal cual, que es como se veía la fuga de N7.
        """
        fx = FileX.__new__(FileX)                    # sin sondear motores
        fx.confinamiento = Confinamiento([self.inerte, self.legit])
        ent, _sal = fx._resolver(self.dentro, os.path.join(self.legit, "s.txt"))
        self.assertEqual(_norm(ent), _norm(os.path.realpath(self.dentro)))
        with self.assertRaises(Denegado):
            fx._resolver(self.fuera, os.path.join(self.legit, "s.txt"))


class OraculoTemporalN9(unittest.TestCase):
    """N9 (`bench/oraculo-y-gotenberg.md` §1): trampa 28 dice que «prohibido»
    corta en R1 sin tocar disco y es ×12-20 más rápido que «no existe»/«existe»,
    que sí pagan `realpath`. Es un PARÁMETRO de `Confinamiento`, no el
    comportamiento por defecto: sólo la API HTTP lo activa.
    """

    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="filex-test-n9-")
        self.permitido = os.path.join(self.base, "permitido")
        os.makedirs(self.permitido, exist_ok=True)
        self.existe = os.path.join(self.permitido, "x.txt")
        open(self.existe, "w").close()
        self.no_existe = os.path.join(self.permitido, "no_existe.txt")
        self.prohibido = os.path.join(self.base, "fuera", "x.txt")
        self.addCleanup(shutil.rmtree, self.base, ignore_errors=True)

    def test_por_defecto_NO_ecualiza(self):
        # Regresión: si esto se activara solo, CLI/watcher/MCP pagarían un
        # suelo que no les hace falta sin que nadie lo haya decidido.
        c = Confinamiento([self.permitido])
        self.assertFalse(c.ecualizar_temporal)

    def test_ecualizado_el_prohibido_deja_de_ser_instantaneo(self):
        import time
        from filex.confinamiento import PISO_TEMPORAL_S
        c = Confinamiento([self.permitido], ecualizar_temporal=True)
        ini = time.perf_counter()
        with self.assertRaises(Denegado):
            c.resolver(self.prohibido)
        transcurrido = time.perf_counter() - ini
        self.assertGreaterEqual(transcurrido, PISO_TEMPORAL_S)

    def test_ecualizado_las_tres_vias_convergen_al_mismo_suelo(self):
        # `resolver()` NO comprueba existencia — sólo que la ruta resuelva
        # dentro de la raíz (`realpath` no exige que el fichero exista) —, así
        # que `no_existe` no lanza `Denegado` aquí: quien distingue «no
        # existe» es `FileX.convertir()`, un paso más arriba, con su propio
        # `os.path.isfile()`. Esta prueba no exige que las tres tarden IGUAL
        # (una vía lenta por carga real puede superar el suelo, y eso es
        # correcto: el suelo es un MÍNIMO, no un tope). Exige que NINGUNA
        # quede por debajo.
        import time
        from filex.confinamiento import PISO_TEMPORAL_S
        c = Confinamiento([self.permitido], ecualizar_temporal=True)
        for ruta, se_deniega in ((self.prohibido, True), (self.no_existe, False),
                                 (self.existe, False)):
            with self.subTest(ruta=os.path.basename(ruta)):
                ini = time.perf_counter()
                if se_deniega:
                    with self.assertRaises(Denegado):
                        c.resolver(ruta)
                else:
                    c.resolver(ruta)
                self.assertGreaterEqual(time.perf_counter() - ini, PISO_TEMPORAL_S)


class Invocar(unittest.TestCase):
    def test_una_cadena_no_es_argv(self):
        # Aceptarla implicaría shell. morphos usa `bash -c` y tiene RCE.
        with self.assertRaises(TypeError):
            invocacion.ejecutar("echo hola")

    def test_un_binario_que_no_existe_no_revienta_se_informa(self):
        r = invocacion.ejecutar(["binario-que-no-existe-jamas"])
        self.assertFalse(r.ok)
        self.assertFalse(r.arrancado)
        self.assertEqual(r.motivo, "motor_no_disponible")

    def test_el_motivo_no_lleva_stderr(self):
        # «Nunca devolver stderr crudo al modelo»: el error de un motor puede
        # dirigir la siguiente acción del agente.
        r = invocacion.ejecutar([sys.executable, "-c",
                                 "import sys; sys.stderr.write('RUTA/SECRETA'); sys.exit(3)"])
        self.assertEqual(r.rc, 3)
        self.assertIn("RUTA/SECRETA", r.err)      # está, para el log
        self.assertNotIn("SECRETA", r.motivo)     # no está, para el modelo

    def test_hay_timeout_y_mata(self):
        r = invocacion.ejecutar([sys.executable, "-c", "import time; time.sleep(30)"],
                                timeout=1.5)
        self.assertTrue(r.agotado)
        self.assertFalse(r.ok)
        self.assertEqual(r.motivo, "tiempo_agotado")

    def test_stdin_esta_cerrado(self):
        # La defensa real. MEDIDO: con `-y` y ruta nueva, 2 de 5 se colgaron
        # heredando la tubería; con DEVNULL, 0 de 5.
        r = invocacion.ejecutar([sys.executable, "-c",
                                 "import sys; print(repr(sys.stdin.read()))"],
                                timeout=10)
        self.assertTrue(r.ok)
        self.assertIn("''", r.salida_txt)


class PuntoCinco(unittest.TestCase):
    """Lo que ningún competidor comprueba: ¿escribió el motor fuera de lo declarado?"""

    def test_el_censo_ve_lo_que_nadie_pidio(self):
        with DirectorioDeTrabajo() as t:
            Path(t.destino("salida.webp")).write_bytes(b"x")
            Path(t.destino("chunk-stream0-00001.m4s")).write_bytes(b"y" * 100)
            sobra = t.sobrantes(["salida.webp"])
        self.assertIn("chunk-stream0-00001.m4s", sobra)
        self.assertEqual(sobra["chunk-stream0-00001.m4s"], 100)

    def test_el_desechable_se_borra_entero(self):
        t = DirectorioDeTrabajo()
        ruta = t.ruta
        Path(t.destino("basura.bin")).write_bytes(b"x")
        t.__exit__(None, None, None)
        self.assertFalse(os.path.exists(ruta))

    def test_el_censo_sobrevive_al_borrado(self):
        # El punto 5 no se puede verificar a posteriori: si el censo muriera con
        # el directorio, no habría punto 5.
        t = DirectorioDeTrabajo()
        Path(t.destino("a.png")).write_bytes(b"x")
        c = t.censo()
        t.cerrar()
        clave = os.path.abspath(t.ruta)
        self.assertIn("a.png", c["despues"][clave])


class Formatos(unittest.TestCase):
    def test_los_que_admiten_texto_estan_marcados(self):
        for e in ("pdf", "docx", "svg", "html", "csv"):
            self.assertTrue(formatos.formato(e).texto, e)
        for e in ("png", "jpg", "mp4", "mp3"):
            self.assertFalse(formatos.formato(e).texto, e)

    def test_jpeg_no_tiene_alfa_ni_mas_de_8_bits(self):
        f = formatos.formato("jpg")
        self.assertFalse(f.alfa)
        self.assertEqual(f.prof_max, 8)

    def test_png_conserva_16_bits(self):
        # MEDIDO: RMSE 0 frente al TIFF. Si un conversor entrega 8 bits es un
        # FALLO del motor, no una limitación del formato.
        self.assertEqual(formatos.formato("png").prof_max, 16)

    def test_alias(self):
        self.assertEqual(formatos.normaliza(".JPEG"), "jpg")
        self.assertEqual(formatos.normaliza("TIFF"), "tif")


class Integracion(unittest.TestCase):
    """Contra los motores reales de esta máquina. Se salta lo que no haya."""

    @classmethod
    def setUpClass(cls):
        cls.fx = FileX()
        cls.raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def test_se_sondean_los_motores_en_ejecucion(self):
        # «Sondear capacidades en ejecución, no deducirlas.»
        for m in self.fx.disponibles:
            self.assertTrue(m.version, f"{m.nombre} sin versión sondeada")

    @unittest.skipUnless(HAY_ALGUN_MOTOR,
                         "ningún motor disponible (ni ffmpeg): "
                         "`.github/workflows/suite.yml` no instala ninguno, "
                         "C42 bench/ci-y-contrato.md §1")
    def test_un_motor_ausente_no_tumba_nada(self):
        self.assertIsInstance(self.fx.ausentes, list)
        self.assertGreater(len(self.fx.disponibles), 0)

    @unittest.skipUnless(HAY_IMAGEMAGICK,
                         "no hay ImageMagick (`magick`): ningún motor lee "
                         "png (C42, bench/ci-y-contrato.md §1)")
    def test_conversion_real_con_contrato(self):
        ent = os.path.join(self.raiz, "corpus", "imagen", "tipico.png")
        if not _es_real(ent):
            # MEDIDO en la ejecucion 33826410849 (`windows-latest`): con
            # `lfs: false` este `isfile()` decia `True` sobre un puntero de
            # 130 B, la prueba NO se saltaba y ImageMagick devolvia
            # `el_motor_rechazo_la_conversion`. El guarda nombraba su causa y
            # no protegia de ella: trampa 107.
            self.skipTest("falta el corpus REAL (¿punteros de Git LFS? "
                          "`git lfs checkout`)")
        d = tempfile.mkdtemp(prefix="filex-test-")
        sal = os.path.join(d, "salida.webp")
        c = self.fx.convertir(ent, sal)
        self.assertTrue(c.ok, c.motivo)
        self.assertTrue(os.path.isfile(sal))
        self.assertIn(c.veredicto, ("ok", "ok_parcial"))
        # Y el punto 5 tiene que estar CUBIERTO, no dado por bueno.
        self.assertTrue(c.saltos[-1].cobertura.get("5_escritura"))

    def test_ruta_inexistente_da_el_mensaje_opaco(self):
        c = self.fx.convertir("no_existe_jamas.png", "x.webp")
        self.assertFalse(c.ok)
        self.assertEqual(c.motivo, "ruta no accesible")


if __name__ == "__main__":
    unittest.main(verbosity=2)
