"""Comprueba el codificador elegido y los cuadros realmente decodificables.

Ejecutar con python -m scripts.medir_nvenc informe.json. Acepta la vía CPU
cuando la memoria o el controlador impiden usar NVENC. No cambia su umbral.
"""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

from filex import gpu
from filex.nucleo import FileX


def correcto(resultados, *, exigir_nvenc=False):
    esperados = {("yuv420p", c) for c in ("h264", "hevc", "av1")}
    esperados.add(("yuv420p10le", "av1"))
    if (
        len(resultados) != len(esperados)
        or {(r["entrada"], r["pedido"]) for r in resultados} != esperados
    ):
        return False
    return all(
        r["coincide"]
        and (not exigir_nvenc or r.get("codificador") == r["pedido"] + "_nvenc")
        for r in resultados
    )


def convertir(fx, ff, fuente, salida, codec, fila):
    # Record the actual selection, without making a second hardware probe.
    elegir = ff.elegir_codec

    def registrar(familia):
        decision = elegir(familia)
        for key in (
            "codec_video_real",
            "degradado_de",
            "degradado_rc",
            "degradado_motivo",
        ):
            fila[key] = decision[key]
        return decision

    with patch.object(ff, "elegir_codec", registrar):
        return fx.convertir(
            str(fuente), str(salida), {"codec_video": codec}, timeout=90
        )


def medir(base):
    fx = FileX(raices_lectura=[str(base)], raices_escritura=[str(base)])
    ff = fx.motores["ffmpeg"]
    resultados = []
    for formato in ("yuv420p", "yuv420p10le"):
        fuente = base / (formato + ".mkv")
        subprocess.run(
            [
                ff.binario,
                "-v",
                "error",
                "-nostdin",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=320x180:rate=24:duration=1,format=" + formato,
                "-c:v",
                "ffv1",
                str(fuente),
            ],
            timeout=30,
            check=True,
        )
        for codec in ("h264", "hevc", "av1") if formato == "yuv420p" else ("av1",):
            salida = base / (formato + "-" + codec + ".mp4")
            fila = {
                "entrada": formato,
                "pedido": codec,
                "libre_mib": gpu.vram_libre_mib(),
            }
            c = convertir(fx, ff, fuente, salida, codec, fila)
            fila.update(veredicto=c.veredicto, coincide=False)
            if c.ok:
                lectura = json.loads(
                    subprocess.check_output(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            "-count_frames",
                            "-select_streams",
                            "v:0",
                            "-show_entries",
                            "stream=codec_name,pix_fmt,nb_read_frames:format_tags=comment",
                            "-of",
                            "json",
                            str(salida),
                        ],
                        timeout=30,
                    )
                )
                (pista,) = lectura["streams"]
                comentario = lectura["format"].get("tags", {}).get("comment", "")
                real = comentario.partition(";")[0].removeprefix("filex.codec=")
                cpu = {"av1": "libsvtav1", "h264": "libx264", "hevc": "libx265"}[codec]
                fila.update(
                    codificador=real,
                    comentario=comentario,
                    pista=pista,
                    coincide=(
                        real == fila.get("codec_video_real")
                        and real in (codec + "_nvenc", cpu)
                        and pista["codec_name"] == codec
                        and pista["pix_fmt"] == formato
                        and pista["nb_read_frames"] == "24"
                    ),
                )
            resultados.append(fila)
    return {
        "version": ff.build,
        "minimo_mib": gpu.LIBRE_MIN_MIB,
        "nvenc_verificado": correcto(resultados, exigir_nvenc=True),
        "resultados": resultados,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("informe", type=Path)
    parser.add_argument(
        "--exigir-nvenc",
        action="store_true",
        help="fallar si alguna muestra no usó NVENC",
    )
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        datos = medir(Path(tmp).resolve())
    args.informe.write_text(json.dumps(datos, indent=2) + "\n", encoding="utf-8")
    for r in datos["resultados"]:
        print(
            r["entrada"],
            r["pedido"],
            r.get("codificador"),
            r["veredicto"],
            r["coincide"],
        )
        if r.get("degradado_motivo"):
            print("  ", r["degradado_motivo"])
    print("NVENC verificado" if datos["nvenc_verificado"] else "NVENC no verificado")
    return int(not correcto(datos["resultados"], exigir_nvenc=args.exigir_nvenc))


if __name__ == "__main__":
    raise SystemExit(main())
