"""Mide las rutas de vídeo vía GIF con motores locales y muestra el JSON por stdout.

python -X utf8 scripts/medir_gif.py [--origen mp4] [--comparar-cuadros]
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


def miniaturas(archivos, cantidad, recomponer):
    """Una muestra RGB por cuadro de las fuentes sintéticas de este banco."""
    opciones = ["-coalesce"] if recomponer else []
    datos = ejecutar("magick", *map(str, archivos), *opciones, "-background", "white",
                     "-alpha", "remove", "-alpha", "off", "-colorspace", "sRGB",
                     "-resize", "32x18!", "-depth", "8", "rgb:-")
    n = 32 * 18 * 3
    if not cantidad or len(datos) != n * cantidad:
        raise ValueError("el número de miniaturas no coincide con el recuento")
    return [datos[i:i+n] for i in range(0, len(datos), n)]


def comparar_cuadros(referencia, salida):
    """Comparación de miniaturas, sin umbral de aceptación ni desempate arbitrario."""
    if not referencia or not salida or not referencia[0]:
        raise ValueError("faltan miniaturas")
    n = len(referencia[0])
    if any(len(f) != n for f in referencia + salida):
        raise ValueError("miniaturas de distinto tamaño")
    cercanos = []
    errores = []
    for i, cuadro in enumerate(salida):
        distancias = [sum(abs(x - y) for x, y in zip(cuadro, ref)) for ref in referencia]
        mejor = min(distancias)
        cercanos.append([j + 1 for j, d in enumerate(distancias) if d == mejor])
        if len(salida) == len(referencia):
            errores.append(distancias[i])
    return dict(cuadros_gif_mas_cercanos=cercanos,
                empates=sum(len(js) > 1 for js in cercanos),
                misma_posicion=sum(js == [i+1] for i, js in enumerate(cercanos)) if errores else None,
                error_medio_rgb=round(sum(errores) / (n * len(errores)), 3) if errores else None)


def imagenes(ruta, gs, referencia=None):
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
        if referencia is not None:
            cuadros = miniaturas(archivos, len(tamaños), recomponer=ruta.suffix == ".webp")
            datos["comparacion"] = comparar_cuadros(referencia, cuadros)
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

    comparar = False

    def _un_salto(self, *args, **kwargs):
        salto = super()._un_salto(*args, **kwargs)
        if salto.arista.destino == "gif" and salto.rc == 0:
            self.gif = video(salto.ruta)
            if self.comparar:
                self.referencia = miniaturas([salto.ruta], self.gif["cuadros"], recomponer=True)
        return salto

    def medir(self, fuente, salida):
        self.gif = None
        self.referencia = None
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
            fila["salida"] = imagenes(salida, self.motores["ghostscript"].binario, self.referencia)
        return fila


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origen", choices=motores.FFmpeg._VIDEO, action="append")
    parser.add_argument("--comparar-cuadros", action="store_true",
                        help="comparar miniaturas RGB de cada imagen con las del GIF intermedio")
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
        fx.comparar = args.comparar_cuadros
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
