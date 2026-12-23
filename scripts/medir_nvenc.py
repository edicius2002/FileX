"""Comprueba el codificador elegido y los cuadros realmente decodificables.

Ejecutar con python -m scripts.medir_nvenc informe.json. Acepta la vía CPU
cuando la memoria o el controlador impiden usar NVENC. No cambia su umbral.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from filex import gpu
from filex.nucleo import FileX


def medir(base):
    fx = FileX(raices_lectura=[str(base)], raices_escritura=[str(base)])
    ff = fx.motores["ffmpeg"]
    resultados = []
    for formato in ("yuv420p", "yuv420p10le"):
        fuente = base / (formato + ".mkv")
        subprocess.run([
            ff.binario, "-v", "error", "-nostdin", "-f", "lavfi", "-i",
            "testsrc2=size=320x180:rate=24:duration=1,format=" + formato,
            "-c:v", "ffv1", str(fuente)], timeout=30, check=True)
        for codec in (("h264", "hevc", "av1") if formato == "yuv420p" else ("av1",)):
            salida = base / (formato + "-" + codec + ".mp4")
            fila = dict(entrada=formato, pedido=codec, libre_mib=gpu.vram_libre_mib())
            c = fx.convertir(str(fuente), str(salida), {"codec_video": codec}, timeout=90)
            fila.update(veredicto=c.veredicto, coincide=False)
            if c.ok:
                lectura = json.loads(subprocess.check_output([
                    "ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                    "-show_entries", "stream=codec_name,pix_fmt,nb_read_frames:format_tags=comment",
                    "-of", "json", str(salida)], timeout=30))
                pista, = lectura["streams"]
                comentario = lectura["format"].get("tags", {}).get("comment", "")
                real = comentario.partition(";")[0].removeprefix("filex.codec=")
                cpu = {"av1": "libsvtav1", "h264": "libx264", "hevc": "libx265"}[codec]
                fila.update(codificador=real, comentario=comentario, pista=pista,
                            coincide=(real in (codec + "_nvenc", cpu)
                                      and pista["codec_name"] == codec
                                      and pista["pix_fmt"] == formato
                                      and pista["nb_read_frames"] == "24"))
            resultados.append(fila)
    return dict(version=ff.build, resultados=resultados)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("informe", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        datos = medir(Path(tmp).resolve())
    args.informe.write_text(json.dumps(datos, indent=2) + "\n", encoding="utf-8")
    for r in datos["resultados"]:
        print(r["entrada"], r["pedido"], r.get("codificador"), r["veredicto"], r["coincide"])
    return int(not all(r["coincide"] for r in datos["resultados"]))


if __name__ == "__main__":
    raise SystemExit(main())
