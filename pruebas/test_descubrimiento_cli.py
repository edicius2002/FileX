"""Discovery for a single CLI conversion must keep all possible paths."""
import unittest
from unittest.mock import patch

from filex import motores


class Seleccion(unittest.TestCase):
    def setUp(self):
        self.classes = list(motores.MOTORES) + motores._descubrir()

    def nombres(self, ext):
        return {cls().nombre for cls in motores._para_entrada(self.classes, ext)}

    def test_raster_skips_unrelated_processes(self):
        self.assertEqual(self.nombres("png"), {"imagemagick", "ghostscript"})
        self.assertEqual(self.nombres("gif"), {"imagemagick", "ghostscript", "ffmpeg"})

    def test_plugins_and_unknown_formats_keep_full_discovery(self):
        class Extra(motores.Motor):
            pass

        classes = [*self.classes, Extra]
        self.assertEqual(motores._para_entrada(classes, "png"), classes)
        self.assertEqual(motores._para_entrada(self.classes, "unknown"), self.classes)
        with patch.object(motores.ImageMagick, "_aristas", side_effect=ValueError):
            self.assertEqual(motores._para_entrada(self.classes, "png"), self.classes)

    def test_every_reachable_edge_and_engine_order_are_preserved(self):
        edges = [(cls, edge) for cls in self.classes for edge in cls()._aristas()]
        for origin in {edge.origen for _, edge in edges}:
            selected = motores._para_entrada(self.classes, origin)
            self.assertEqual(selected, [c for c in self.classes if c in selected])
            pending, visited = [origin], set()
            while pending:
                fmt = pending.pop()
                if fmt in visited:
                    continue
                visited.add(fmt)
                for cls, edge in edges:
                    if edge.origen == fmt:
                        self.assertIn(cls, selected, (origin, edge))
                        pending.append(edge.destino)
