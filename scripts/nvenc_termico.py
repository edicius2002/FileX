"""Run a bounded, monitored HEVC NVENC encoder load using FFmpeg on Windows."""

import argparse
import csv
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from statistics import median

from scripts.nvenc_largo import BIN, WORK, configure, sample


def frames(path):
    values = re.findall(rb"(?m)^frame=(\d+)", path.read_bytes())
    return int(values[-1]) if values else 0


def load(writer, folder, seconds):
    progress = folder / "progress.txt"
    # The inner limits also bound the process if the monitor disappears.
    cmd = [
        BIN / "ffmpeg.exe",
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-nostats",
        "-stats_period",
        "0.5",
        "-progress",
        "pipe:1",
        "-re",
        "-f",
        "lavfi",
        "-i",
        f"testsrc2=size=3840x2160:rate=60:duration={seconds}",
        "-frames:v",
        str(seconds * 60),
        "-c:v",
        "hevc_nvenc",
        "-rc",
        "vbr",
        "-cq",
        "28",
        "-b:v",
        "0",
        "-f",
        "null",
        "-",
    ]
    free, temp, utilisation = sample()
    writer.writerow([0, "before", 0, free, temp, utilisation])
    start = time.monotonic()
    first = None
    loads = []
    with (
        progress.open("wb") as stdout,
        subprocess.Popen(
            cmd, stdin=subprocess.DEVNULL, stdout=stdout, stderr=subprocess.PIPE
        ) as process,
    ):
        try:
            while process.poll() is None:
                free, temp, utilisation = sample()
                count = frames(progress)
                now = time.monotonic()
                if count and first is None:
                    first = now
                if first is not None:
                    loads.append(utilisation)
                writer.writerow(
                    [round(now - start, 3), "running", count, free, temp, utilisation]
                )
                if now - start >= seconds + 42:
                    raise TimeoutError(
                        "No sustained hardware throughput within the time limit"
                    )
                time.sleep(0.25)
            _, err = process.communicate(timeout=5)
            if (
                process.returncode
                or first is None
                or time.monotonic() - start < seconds - 1
            ):
                raise RuntimeError(f"Encoder ended early: {err[-300:]!r}")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
    final = frames(progress)
    if final != seconds * 60 or b"progress=end" not in progress.read_bytes():
        raise RuntimeError("Missing final hardware progress")
    writer.writerow([round(time.monotonic() - start, 3), "after", final, *sample()])
    print(f"{final} reported frames, {median(loads)}% median encoder utilization")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--seconds", type=int, choices=(46, 180), default=46)
    args = parser.parse_args()
    configure(BIN)
    os.environ["FILEX_GPU_ESPERA"] = "8"
    from filex import gpu

    if gpu.LIBRE_MIN_MIB != 4096 or gpu.GUARD != "abortar":
        parser.error("Use a fresh interpreter with the 4096 MiB guard enabled")
    WORK.mkdir(exist_ok=True)
    with (
        tempfile.TemporaryDirectory(dir=WORK) as tmp,
        args.csv.open("x", encoding="utf8", newline="") as out,
        gpu.Lock("filex-nvenc-thermal"),
    ):
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "elapsed_s",
                "phase",
                "reported_frames",
                "free_mib",
                "temp_c",
                "encoder_pct",
            ]
        )
        load(writer, Path(tmp), args.seconds)


if __name__ == "__main__":
    main()
