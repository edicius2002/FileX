"""Opt in to the tested Windows FFmpeg build for one local FileX video job."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

BIN = Path(__file__).resolve().parents[1] / ".venv-nvperf/ffmpeg-8.0.1-full_build/bin"
CHECKSUMS = {
    "ffmpeg.exe": "74db6c184a03dba2bdfe23e1a1f41cf5a8385bc1de6a7a1b26db1dc541abef93",
    "ffprobe.exe": "55bb6c6289367ae2383efa86b26bf2596f8adb72ac747360eb13df162354161c",
}


def _check(folder):
    for name, expected in CHECKSUMS.items():
        with (folder / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"SHA-256 incorrecto para {name}")


def locate():
    """Prefer the private build. Only accept another copy with both pinned hashes."""
    if BIN.exists():
        _check(BIN)
        return BIN
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        folder = Path(directory)
        if not folder.is_absolute():
            continue
        try:
            _check(folder)
        except (OSError, ValueError):
            continue
        return folder
    raise ValueError("No se encontró la pareja verificada FFmpeg y FFprobe 8.0.1 Full")


def configure(folder=None):
    if folder is None:
        folder = locate()
    else:
        _check(folder)
    os.environ["PATH"] = str(folder) + os.pathsep + os.environ.get("PATH", "")
    os.environ["FILEX_FFMPEG"] = str(folder / "ffmpeg.exe")
    os.environ["GPU_LIBRE_MIN_MIB"] = "4096"
    os.environ["GPU_GUARD"] = "abortar"
    return folder


def selected_encoder(output, folder=BIN):
    raw = subprocess.check_output(
        [
            str(folder / "ffprobe.exe"),
            "-v",
            "error",
            "-show_entries",
            "format_tags=comment",
            "-of",
            "json",
            str(Path(output).resolve()),
        ],
        stdin=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=30,
    )
    tag = json.loads(raw)["format"]["tags"]["comment"].partition(";")[0]
    name = tag.removeprefix("filex.codec=")
    if tag == name or name not in {
        "h264_nvenc",
        "hevc_nvenc",
        "av1_nvenc",
        "libx264",
        "libx265",
        "libsvtav1",
    }:
        raise ValueError("codificador sin identificar")
    return name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", nargs="?")
    parser.add_argument("salida", nargs="?")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--codec", choices=("h264", "hevc", "av1"))
    parser.add_argument("--perfil", choices=("calidad", "equilibrio", "reduccion"))
    mode.add_argument("--comprobar", metavar="INFORME", type=Path)
    parser.add_argument("--raiz", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("este perfil requiere Windows")
    if args.comprobar and (args.entrada or args.salida or args.json or args.perfil):
        parser.error("--comprobar solo recibe la ruta del informe")
    if args.codec and not (args.entrada and args.salida):
        parser.error("indica entrada y salida")
    if args.codec and Path(args.salida).suffix.lower() != ".mp4":
        parser.error("este perfil se ha probado con salida MP4")
    try:
        folder = configure()
    except (OSError, ValueError) as exc:
        parser.error(f"{exc}. Consulta GUIA-DE-USO.md para preparar el perfil NVENC")
    # The GPU module reads the threshold when first imported.
    if args.comprobar:
        from scripts.medir_nvenc import main as probe

        return probe(["--exigir-nvenc", str(args.comprobar)])

    from filex.cli import main as convert

    params = {"codec_video": args.codec}
    if args.perfil:
        params["perfil_video"] = args.perfil
    command = [
        "--raiz",
        args.raiz,
        "convertir",
        args.entrada,
        args.salida,
        "--params",
        json.dumps(params),
    ]
    if args.json:
        command.append("--json")
    result = convert(command)
    if not result:
        try:
            name = selected_encoder(args.salida, folder)
        except (KeyError, ValueError, OSError, subprocess.SubprocessError):
            print("No se pudo confirmar el codificador de salida.", file=sys.stderr)
        else:
            via = "NVENC" if name.endswith("_nvenc") else "CPU"
            print(f"Codificador de salida ({via}) {name}", file=sys.stderr)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
