"""Cotejar los 19 avisos ICO de R4 en la instalación local, con muestras nuevas.

python -X utf8 scripts/validar_ico.py --salida ico.json
Opcionalmente, --matriz cadenas.json exige los mismos pasos que la medición R4.
Puede limitarse a un origen con --origen mp4.

La referencia usa el mismo lector y reescalado de ImageMagick que la conversión,
sin pasar por el escritor ICO. La lectura DIB32 es independiente. Se comprueban
el último salto, el orden y el alfa, sin certificar los saltos previos, la
legibilidad del documento reducido, audio ni tiempos de animación.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from filex.certificacion import _Muestras
from filex.nucleo import FileX
from scripts.matriz_rutas import plan, revision


ORIGENES = "avi azw3 csv docx epub html md mkv mobi mov mp4 odt pdf pptx rtf tex txt webm xlsx".split()


def decodificar(datos):
    """Perfil medido de ImageMagick, DIB32 sin compresión y con máscara AND."""
    if len(datos) < 6:
        raise ValueError("ICONDIR truncado")
    reservado, tipo, n = struct.unpack_from("<HHH", datos)
    fin = 6 + 16 * n
    if reservado or tipo != 1 or not n or fin > len(datos):
        raise ValueError("ICONDIR inválido")
    entradas = list(struct.iter_unpack("<4BHHII", datos[6:fin]))
    for *_, largo, inicio in sorted(entradas, key=lambda e: e[-1]):
        if inicio < fin or inicio + largo > len(datos) or largo < 40:
            raise ValueError("entrada ICO truncada o solapada")
        fin = inicio + largo
    for w, h, paleta, reservado, planos, bits, largo, inicio in entradas:
        w, h = w or 256, h or 256
        cab = struct.unpack_from("<IiiHHIIiiII", datos, inicio)
        fila = 4 * w
        paso = ((w + 31) // 32) * 4
        if (paleta or reservado or planos != 1 or bits != 32
                or cab[:6] != (40, w, 2 * h, 1, 32, 0) or cab[6] not in (0, fila * h)
                or cab[9] or largo != 40 + h * (fila + paso)):
            raise ValueError("directorio y DIB incompatibles o fuera del perfil DIB32")
        ini = inicio + 40
        mascara = ini + fila * h
        rgba = bytearray(fila * h)
        for y in range(h):
            i = ini + y * fila
            bgra = datos[i:i+fila]
            j = (h - y - 1) * fila
            for a, b in enumerate((2, 1, 0, 3)):
                rgba[j+a:j+fila:4] = bgra[b::4]
            m = mascara + y * paso
            and_bits = int.from_bytes(datos[m:m+paso], "big") >> (8 * paso - w)
            alfa = bgra[3::4]
            if and_bits or 0 in alfa:
                if any((a == 0) != bool(and_bits & (1 << (w-1-x))) for x, a in enumerate(alfa)):
                    raise ValueError("máscara AND y alfa contradictorios")
        yield (w, h), bytes(rgba)


def referencia(magick, ruta):
    """Leer todos los lienzos completos, también los de GIF optimizado."""
    opciones = ["-coalesce"] if ruta.suffix == ".gif" else []

    def leer(*args):
        return subprocess.check_output([magick, "-limit", "thread", "2", str(ruta),
                                        *opciones, *args], timeout=90, stdin=subprocess.DEVNULL)

    originales = [tuple(map(int, s.split(b"x"))) for s in
                  leer("-format", "%wx%h ", "info:").split()]
    bruto = leer("-resize", "256x256>", "-type", "TrueColorAlpha", "-depth", "8", "rgba:-")
    return originales, bruto


def cotejar(datos, originales, referencia_rgba):
    iconos = list(decodificar(datos))
    if len(originales) != len(iconos):
        raise ValueError("cambió el número de imágenes")
    offset = 0
    transparentes = parciales = 0
    for i, ((dim, rgba), medidas) in enumerate(zip(iconos, originales), 1):
        escala = min(1, 256 / max(medidas))
        if dim != tuple(max(1, int(v * escala + 0.5)) for v in medidas):
            raise ValueError(f"ajuste de tamaño incorrecto en imagen {i}")
        if rgba != referencia_rgba[offset:offset+len(rgba)]:
            raise ValueError(f"RGBA distinto en imagen {i}")
        offset += len(rgba)
        alfa = rgba[3::4]
        transparentes += alfa.count(0)
        parciales += len(alfa) - alfa.count(0) - alfa.count(255)
    if offset != len(referencia_rgba):
        raise ValueError("longitud RGBA incoherente")
    return dict(imagenes=len(iconos), pixeles=offset // 4, transparentes=transparentes,
                semitransparentes=parciales, originales=Counter(f"{w}x{h}" for w, h in originales),
                iconos=Counter(f"{w}x{h}" for (w, h), _ in iconos))


class Observador(FileX):
    def _un_salto(self, arista, entrada, *args, **kwargs):
        salto = super()._un_salto(arista, entrada, *args, **kwargs)
        if arista.destino == "ico" and salto.rc == 0:
            self.testigo = referencia(self.motores[arista.motor].binario, Path(entrada))
        return salto


def medir(fx, base, muestras, fila):
    origen = fila["origen"]
    pasos = fila["pasos"]
    if len(pasos) < 2 or pasos[-2]["destino"] not in ("gif", "png", "tif"):
        raise ValueError("falta la cadena ICO esperada")
    motor = pasos[0]["motor"]
    if motor not in muestras:
        carpeta = base / motor
        carpeta.mkdir()
        muestras[motor] = _Muestras(fx, motor, carpeta, 90)
    fuente, motivo = muestras[motor].obtener(origen)
    if not fuente:
        raise ValueError(motivo)
    salida = base / f"{origen}.ico"
    fx.testigo = None
    c = fx.convertir(str(fuente), str(salida), timeout=90)
    fila["veredicto"] = c.veredicto
    if not c.ok:
        raise ValueError(c.motivo)
    usados = [dict(motor=s.arista.motor, destino=s.arista.destino,
                   parametros=s.arista.parametrizacion) for s in c.saltos]
    if usados != pasos or fx.testigo is None:
        raise ValueError("recorrido distinto del previsto")
    avisos = [h for s in c.saltos for h in s.hallazgos if h["severidad"] == "aviso"]
    fila["avisos"] = Counter(h["mensaje"] for h in avisos)
    fila["contraste"] = cotejar(salida.read_bytes(), *fx.testigo)
    if c.veredicto != "aviso" or {h["regla"] for h in avisos} != {"I1"}:
        raise ValueError("avisos distintos de I1")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matriz", type=Path)
    parser.add_argument("--origen", choices=ORIGENES)
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    if args.salida and args.salida.exists():
        parser.error("la salida ya existe")
    anteriores = {}
    if args.matriz:
        pares = json.loads(args.matriz.read_text(encoding="utf-8"))["pares"]
        anteriores = {p["origen"]: p["pasos"] for p in pares
                      if p["destino"] == "ico" and p["resultado"]["veredicto"] == "aviso"}
        if anteriores.keys() != set(ORIGENES):
            parser.error("no coinciden los 19 avisos ICO de la ronda 4")
    os.environ["MAGICK_OCL_DEVICE"] = "OFF"
    filas = []
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        os.environ.setdefault("FILEX_CACHE_DIR", str(base / "cache"))
        fx = Observador()
        muestras = {}
        for origen in [args.origen] if args.origen else ORIGENES:
            fila = plan(fx.grafo, origen, "ico")
            filas.append(fila)
            try:
                if anteriores and anteriores[origen] != fila["pasos"]:
                    raise ValueError("el plan difiere de R4")
                medir(fx, base, muestras, fila)
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                fila["error"] = str(exc).replace(str(base), "<temporal>")
            print(origen, fila.get("error", "RGBA idéntico"), file=sys.stderr, flush=True)
    informe = dict(revision=revision(), motores=[m.build for m in fx.disponibles],
                   matriz_contrastada=bool(anteriores), pares=filas,
                   errores=sum("error" in f for f in filas))
    datos = json.dumps(informe, ensure_ascii=False, indent=2)
    if args.salida:
        with args.salida.open("x", encoding="utf-8") as archivo:
            archivo.write(datos + "\n")
    else:
        print(datos)
    return int(bool(informe["errores"]))


if __name__ == "__main__":
    raise SystemExit(main())
