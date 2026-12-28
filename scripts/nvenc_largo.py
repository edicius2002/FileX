"""Bounded synthetic GPU checks for the optional FileX Windows profile."""

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from scripts.nvenc_windows import BIN, configure, selected_encoder

WORK = Path(__file__).resolve().parents[1] / ".venv-nvlong"
FPS = 24


def run(*args):
    return subprocess.check_output(
        args, stdin=subprocess.DEVNULL, stderr=subprocess.STDOUT, timeout=45
    )


def sample():
    data = subprocess.check_output(
        [
            "nvidia-smi",
            "-i",
            "0",
            "--query-gpu=memory.free,temperature.gpu,utilization.encoder",
            "--format=csv,noheader,nounits",
        ],
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    free, temp, load = map(int, data.split(b","))
    if free < 4096 or temp >= 82:
        raise RuntimeError(f"Stopping GPU check at {free} MiB free, {temp} C")
    return free, temp, load


def source(folder, width, seconds):
    path = folder / f"{width}-{seconds}.mkv"
    if seconds == 60:
        segment = folder / f"{width}-5.mkv"
        run(
            BIN / "ffmpeg.exe",
            "-v",
            "error",
            "-nostdin",
            "-stream_loop",
            "11",
            "-i",
            segment,
            "-c",
            "copy",
            "-fs",
            "300M",
            path,
        )
    else:
        pattern = (
            f"testsrc2=size={width}x{width * 9 // 16}:rate={FPS}:duration={seconds}"
        )
        run(
            BIN / "ffmpeg.exe",
            "-v",
            "error",
            "-nostdin",
            "-f",
            "lavfi",
            "-i",
            pattern,
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "16",
            "-threads",
            "4",
            "-fs",
            "300M",
            path,
        )
    return path


def verify(path, codec, width, frames):
    data = json.loads(
        run(
            BIN / "ffprobe.exe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-count_frames",
            "-show_entries",
            "stream=width,height,pix_fmt,nb_read_frames,codec_name",
            "-of",
            "json",
            path,
        )
    )
    (stream,) = data["streams"]
    if stream != {
        "codec_name": codec,
        "width": width,
        "height": width * 9 // 16,
        "pix_fmt": "yuv420p",
        "nb_read_frames": str(frames),
    }:
        raise ValueError(stream)


def similarity(src, dst):
    data = run(
        BIN / "ffmpeg.exe",
        "-hide_banner",
        "-nostdin",
        "-nostats",
        "-xerror",
        "-threads",
        "4",
        "-i",
        src,
        "-threads",
        "4",
        "-i",
        dst,
        "-lavfi",
        f"[0:v]settb=AVTB,setpts=N/({FPS}*TB)[a];[1:v]settb=AVTB,setpts=N/({FPS}*TB)[b];[a][b]ssim",
        "-f",
        "null",
        "-",
    )
    return float(re.findall(rb"All:([0-9.]+)", data)[-1])


def convert(fx, src, dst, codec, cq, profile=None):
    from filex import gpu, invocacion

    stop = threading.Event()
    failure = []
    ident = threading.get_ident()
    samples = []

    def monitor():
        while not stop.wait(0.25):
            try:
                samples.append(sample())
            except (
                ValueError,
                RuntimeError,
                OSError,
                subprocess.SubprocessError,
            ) as exc:
                failure.append(exc)
                invocacion.cancelar_hilo(ident)
                return

    with gpu.Lock("filex-nvenc-long"), invocacion.hilo_de():
        samples.append(sample())
        job = threading.Thread(target=monitor)
        job.start()
        try:
            start = time.perf_counter()
            request = {"codec_video": codec}
            if profile:
                request["perfil_video"] = profile
            else:
                request["crf"] = cq
            result = fx.convertir(str(src), str(dst), request, timeout=45)
            elapsed = time.perf_counter() - start
        finally:
            stop.set()
            job.join()
        if failure:
            raise failure[0]
        samples.append(sample())
    if not result.ok or selected_encoder(dst) != f"{codec}_nvenc":
        raise ValueError(
            f"Expected a verified NVENC output for {codec}: {result.motivo}"
        )
    if profile:
        decision = result.saltos[0].video
        if (
            decision.get("perfil_video") != profile
            or decision.get("calidad_constante") != cq
        ):
            raise ValueError(f"Unexpected profile decision: {decision}")
    return result, elapsed, samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument(
        "--perfiles",
        action="store_true",
        help="Compare three named quality settings on short clips",
    )
    args = parser.parse_args()
    configure(BIN)
    os.environ["FILEX_GPU_ESPERA"] = "8"
    os.environ["FILEX_CACHE_DIR"] = str(WORK / "cache")
    from filex import gpu
    from filex.nucleo import FileX

    if gpu.LIBRE_MIN_MIB != 4096 or gpu.GUARD != "abortar":
        parser.error("Use a new interpreter with the 4096 MiB guard enabled")
    WORK.mkdir(exist_ok=True)
    if (
        min(shutil.disk_usage(d).free for d in (WORK, tempfile.gettempdir()))
        < 2 * 1024**3
    ):
        parser.error("Needs 2 GiB free")
    sample()
    with (
        tempfile.TemporaryDirectory(dir=WORK) as tmp,
        args.csv.open("x", encoding="utf8", newline="") as out,
    ):
        folder = Path(tmp).resolve()
        fx = FileX(raices_lectura=[str(folder)], entrada_unica="src.mkv")
        print(fx.motores["ffmpeg"].build, flush=True)
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "width",
                "seconds",
                "frames",
                "encoder",
                "cq",
                "verdict",
                "ms",
                "engine_ms",
                "bytes",
                "ssim",
                "samples",
                "free_start_mib",
                "free_min_mib",
                "temp_start_c",
                "temp_max_c",
                "temp_end_c",
                "encoder_peak_pct",
                *(["profile"] if args.perfiles else []),
            ]
        )
        start = time.monotonic()
        for width, seconds, codecs in (
            (1920, 5, ("h264", "hevc", "av1")),
            (3840, 5, ("hevc",)),
            (1920, 60, ("hevc",)),
        ):
            if args.perfiles and seconds == 60:
                continue
            src = source(folder, width, seconds)
            verify(src, "h264", width, seconds * FPS)
            for codec in codecs:
                default = 28 if codec == "hevc" else 30
                if args.perfiles:
                    cases = [
                        (default - 4, "calidad"),
                        (default, "equilibrio"),
                        (default + 4, "reduccion"),
                    ]
                else:
                    cases = [(default, None)]
                    if seconds != 60:
                        cases.append((default + 4, None))
                previous = None
                for cq, profile in cases:
                    if time.monotonic() - start > 140:
                        raise TimeoutError("Time budget reached")
                    dst = src.with_suffix(f".{codec}.{cq}.mp4")
                    result, elapsed, samples = convert(fx, src, dst, codec, cq, profile)
                    verify(dst, codec, width, seconds * FPS)
                    ssim = similarity(src, dst)
                    free, temp, load = zip(*samples, strict=True)
                    row = [
                        width,
                        seconds,
                        seconds * FPS,
                        codec + "_nvenc",
                        cq,
                        result.veredicto,
                        round(elapsed * 1000, 1),
                        round(result.saltos[0].ms, 1),
                        dst.stat().st_size,
                        ssim,
                        len(samples),
                        free[0],
                        min(free),
                        temp[0],
                        max(temp),
                        temp[-1],
                        max(load),
                        *([profile] if args.perfiles else []),
                    ]
                    writer.writerow(row)
                    out.flush()
                    print(*row, flush=True)
                    if args.perfiles:
                        current = dst.stat().st_size, ssim
                        if previous and not (
                            current[0] < previous[0] and current[1] < previous[1]
                        ):
                            raise ValueError(
                                f"Unexpected size or SSIM order for {codec} at {width}px"
                            )
                        previous = current


if __name__ == "__main__":
    main()
