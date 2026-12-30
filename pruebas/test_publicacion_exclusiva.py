"""Publicación de lotes entre volúmenes y compatibilidad de la conversión individual."""
import errno
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from filex import nucleo


class PublicacionExclusiva(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.origen = self.root / "motor.webp"
        self.origen.write_bytes(b"convertida")
        self.destino = self.root / "salidas/foto.webp"
        self.destino.parent.mkdir()
        with (
            patch("filex.motores.sondear_todos", return_value=[]),
            patch("filex.nucleo.barrer_huerfanos", return_value={}),
        ):
            self.fx = nucleo.FileX([str(self.root)], [str(self.destino.parent)])

    def publicar_entre_volumenes(self, *, carrera=False):
        # Solo el primer intento simula el cruce. El último usa el sistema real.
        primitiva = "rename" if os.name == "nt" else "link"
        publicar = getattr(os, primitiva)

        def cruzar(origen, destino):
            self.assertEqual(Path(destino), self.destino)
            if Path(origen) == self.origen:
                raise OSError(errno.EXDEV, "otro volumen")
            parcial = Path(origen)
            self.assertEqual(parcial.parent, self.destino.parent)
            self.assertEqual(parcial.read_bytes(), b"convertida")
            self.assertFalse(self.destino.exists())
            if carrera:
                self.destino.write_bytes(b"tercero")
            publicar(origen, destino)

        with patch.object(os, primitiva, side_effect=cruzar):
            return nucleo._publicar_exclusivo(str(self.origen), str(self.destino))

    def test_exdev_la_marca_identifica_el_archivo_publicado(self):
        marca = self.publicar_entre_volumenes()
        self.assertEqual(list(self.destino.parent.iterdir()), [self.destino])
        self.assertEqual(self.destino.read_bytes(), b"convertida")
        self.assertTrue(self.fx.conserva_publicacion(str(self.destino), marca))
        self.destino.write_bytes(b"modificada por un tercero")
        self.assertFalse(self.fx.conserva_publicacion(str(self.destino), marca))

    def test_exdev_otro_escritor_gana_despues_de_copiar(self):
        with self.assertRaises(nucleo.DestinoOcupado):
            self.publicar_entre_volumenes(carrera=True)
        self.assertEqual(list(self.destino.parent.iterdir()), [self.destino])
        self.assertEqual(self.destino.read_bytes(), b"tercero")

    def test_exdev_no_deja_parcial_si_se_agota_el_espacio(self):
        def sin_espacio(src, dst):
            dst.write(src.read(2))
            raise OSError(errno.ENOSPC, "sin espacio")

        with patch("filex.nucleo.shutil.copyfileobj", side_effect=sin_espacio):
            with self.assertRaises(OSError) as error:
                self.publicar_entre_volumenes()
        self.assertEqual(error.exception.errno, errno.ENOSPC)
        self.assertEqual(list(self.destino.parent.iterdir()), [])
        self.assertNotIsInstance(error.exception, nucleo.DestinoOcupado)

    def test_fuera_de_lote_se_conserva_el_reemplazo_de_mover_a_destino(self):
        self.destino.write_bytes(b"anterior")
        with patch("filex.nucleo.mover_a_destino", wraps=nucleo.mover_a_destino) as mover:
            self.fx._publicar_archivo(str(self.origen), str(self.destino))
        mover.assert_called_once_with(str(self.origen), str(self.destino))
        self.assertEqual(self.destino.read_bytes(), b"convertida")
        self.assertFalse(self.origen.exists())
