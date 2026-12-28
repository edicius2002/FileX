"""Compare verified CPU and NVENC encodes in a single, sequential FileX process."""

import argparse
import csv
import json
import re
import subprocess
import time
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from filex import gpu, motores
from filex.nucleo import FileX
from scripts.medir_nvenc import convertir


def run(*args):
    return subprocess.check_output(
        args, stdin=subprocess.DEVNULL, stderr=subprocess.STDOUT, timeout=90
    )


def verify(src, dst, codec, expected):
    data = json.loads(
        run(
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=codec_name,width,height,pix_fmt,nb_read_frames:format_tags=comment",
            "-of",
            "json",
            dst,
        )
    )
    (stream,) = data["streams"]
    encoder = data["format"]["tags"]["comment"].split(";")[0]
    if encoder != f"filex.codec={expected}" or stream != {
        "codec_name": codec,
        "width": 1920,
        "height": 1080,
        "pix_fmt": "yuv420p",
        "nb_read_frames": "48",
    }:
        raise ValueError((encoder, stream))
    metrics = run(
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-i",
        src,
        "-i",
        dst,
        "-lavfi",
        "ssim",
        "-f",
        "null",
        "-",
    )
    return float(re.findall(rb"All:([0-9.]+)", metrics)[-1])


def measure(fx, src, codec, arm, index):
    nvenc, cpu = motores.CODECS_VIDEO[codec]
    dst = src.with_name(f"{codec}-{arm}-{index}.mp4")
    free = gpu.vram_libre_mib()
    if arm == "gpu" and (free is None or free < gpu.LIBRE_MIN_MIB):
        raise RuntimeError(f"Insufficient free memory for this trial ({free} MiB)")
    # Restrict only the CPU control. The GPU arm retains all guards and locks.
    mode = (
        patch.dict(motores.CODECS_VIDEO, {codec: (cpu,)})
        if arm == "cpu"
        else nullcontext()
    )
    with mode:
        selection = {}
        start = time.perf_counter()
        result = convertir(fx, fx.motores["ffmpeg"], src, dst, codec, selection)
        ms = (time.perf_counter() - start) * 1000
    if not result.ok:
        raise ValueError(result.motivo)
    (step,) = result.saltos
    expected = nvenc if arm == "gpu" else cpu
    if selection["codec_video_real"] != expected:
        print("Unexpected fallback", selection, flush=True)
        return None
    similarity = verify(src, dst, codec, expected)
    return [
        codec,
        arm,
        expected,
        index,
        free,
        round(ms, 2),
        round(step.ms, 2),
        result.veredicto,
        dst.stat().st_size,
        similarity,
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pairs", type=int, default=10)
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error("--pairs must be positive")
    with (
        TemporaryDirectory() as tmp,
        args.output.open("x", newline="", encoding="utf8") as out,
    ):
        src = Path(tmp).resolve() / "video.mkv"
        run(
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc2=size=1920x1080:rate=24:duration=2",
            "-c:v",
            "ffv1",
            src,
        )
        fx = FileX(raices_lectura=[tmp], raices_escritura=[tmp], entrada_unica=str(src))
        print(fx.motores["ffmpeg"].build, gpu.LIBRE_MIN_MIB, flush=True)
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "codec",
                "arm",
                "encoder",
                "iteration",
                "free_mib",
                "ms",
                "engine_ms",
                "verdict",
                "bytes",
                "ssim",
            ]
        )
        for i in range(args.pairs):
            for codec in ("h264", "hevc", "av1"):
                for arm in ("cpu", "gpu") if i % 2 == 0 else ("gpu", "cpu"):
                    row = measure(fx, src, codec, arm, i)
                    if row is None:
                        raise RuntimeError("Fallback during a hardware measurement")
                    writer.writerow(row)
                    out.flush()
                    print(*row, flush=True)


if __name__ == "__main__":
    main()
