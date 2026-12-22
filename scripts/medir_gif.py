"""Mide las rutas de vídeo vía GIF con motores locales y muestra el JSON por stdout.

python -X utf8 scripts/medir_gif.py [--origen mp4]
Requiere ffmpeg, ffprobe, magick y Ghostscript. El recuento de imágenes no
acredita su fidelidad, el orden ni la duración visible de la animación.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from filex import motores
from filex.certificacion import _fuente_ffmpeg
from filex.nucleo import FileX


DESTINOS = ("avif", "ico", "jpg", "pdf", "tif", "webp")


def ejecutar(*argv):
    return subprocess.check_output(argv, stdin=subprocess.DEVNULL, timeout=90)


def video(ruta):
    # En AVIF el segundo flujo puede ser una imagen de portada independiente.
    datos = ejecutar("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                     "-show_entries", "stream=width,height,nb_read_frames,duration", "-of",
                     "json", str(ruta))
    pista, = json.loads(datos)["streams"]
    return dict(cuadros=int(pista["nb_read_frames"]), ancho=pista["width"],
                alto=pista["height"], segundos=pista.get("duration"))


def imagenes(ruta, gs):
    datos = {"bytes": ruta.stat().st_size}
    with TemporaryDirectory() as tmp:
        archivos = [ruta]
        if ruta.suffix == ".pdf":
            # Volver a rasterizar con la densidad del adaptador de escritura.
            ejecutar(gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=png16m",
                     "-r150", f"-sOutputFile={tmp}/pagina-%03d.png", str(ruta))
            archivos = sorted(Path(tmp).glob("pagina-*.png"))
            if not archivos:
                raise ValueError("Ghostscript no generó páginas")
        bruto = ejecutar("magick", "identify", "-format", "%wx%h %Wx%H\n", *map(str, archivos))
        # Los rectángulos de una animación pueden ocupar solo parte del lienzo.
        tamaños, lienzos = zip(*(fila.split() for fila in bruto.decode("ascii").splitlines()))
        datos.update(imagenes=len(tamaños), dimensiones=Counter(tamaños), lienzos=Counter(lienzos))
    if ruta.suffix == ".avif":
        datos["video"] = video(ruta)
    if ruta.suffix == ".ico":
        with ruta.open("rb") as f:
            n = int.from_bytes(f.read(6)[4:], "little")
            entradas = [f.read(16) for _ in range(n)]
        declaradas = [f"{e[0] or 256}x{e[1] or 256}" for e in entradas]
        datos.update(directorio=Counter(declaradas),
                     coincide_directorio=declaradas == list(tamaños))
    return datos


class Observador(FileX):
    """Contar el GIF real mientras sigue vivo el temporal de la conversión."""

    def _un_salto(self, *args, **kwargs):
        salto = super()._un_salto(*args, **kwargs)
        if salto.arista.destino == "gif" and salto.rc == 0:
            self.gif = video(salto.ruta)
        return salto

    def medir(self, fuente, salida):
        self.gif = None
        plan = self.planificar(str(fuente), str(salida))
        if not plan.hay or plan.camino.formatos != [fuente.suffix[1:], "gif", salida.suffix[1:]]:
            raise ValueError("el plan actual no usa la cadena prevista")
        c = self.convertir(str(fuente), str(salida), timeout=90)
        fila = dict(veredicto=c.veredicto, motivo=c.motivo, gif=self.gif,
                    publicada=salida.is_file(), pasos=[
                        dict(motor=s.arista.motor, rc=s.rc, veredicto=s.veredicto,
                             reglas=[h["regla"] for h in s.hallazgos], sobrantes=s.sobrantes)
                        for s in c.saltos])
        if c.ok:
            fila["salida"] = imagenes(salida, self.motores["ghostscript"].binario)
        return fila


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origen", choices=motores.FFmpeg._VIDEO, action="append")
    args = parser.parse_args()
    filas = []
    with TemporaryDirectory() as tmp, patch.dict(os.environ, FILEX_CACHE_DIR=tmp,
                                                 MAGICK_OCL_DEVICE="OFF"):
        nativos = [motores.FFmpeg(), motores.ImageMagick(), motores.Ghostscript()]
        for motor in nativos:
            motor.sondear()
            if not motor.disponible:
                parser.error(f"falta {motor.nombre}")
            motor.aristas = motor._aristas()
        with patch.object(motores, "sondear_todos", return_value=nativos):
            fx = Observador()
        informe = dict(motores=[m.build for m in nativos], fuentes={}, rutas=filas)
        for ext in args.origen or motores.FFmpeg._VIDEO:
            fuente = Path(tmp) / f"fuente.{ext}"
            ejecutar(*_fuente_ffmpeg("ffmpeg", fuente))
            informe["fuentes"][ext] = video(fuente)
            for destino in DESTINOS:
                fila = dict(origen=ext, destino=destino)
                try:
                    fila.update(fx.medir(fuente, Path(tmp) / f"{ext}.{destino}"))
                except (OSError, ValueError, subprocess.SubprocessError) as exc:
                    fila["error"] = str(exc)
                filas.append(fila)
                print(ext, destino, fila.get("veredicto", "error"), file=sys.stderr, flush=True)
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    return int(any("error" in f or not f["publicada"] for f in filas))


if __name__ == "__main__":
    sys.exit(main())
