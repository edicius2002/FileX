"""Check the CPU fallback of each video profile using the pinned local FFmpeg."""

import argparse
import csv
import os
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

from scripts.nvenc_largo import (
    BIN,
    FPS,
    WORK,
    configure,
    selected_encoder,
    similarity,
    source,
    verify,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    configure(BIN)
    WORK.mkdir(exist_ok=True)
    os.environ["FILEX_CACHE_DIR"] = str(WORK / "cpu-cache")
    from filex.nucleo import FileX

    with (
        tempfile.TemporaryDirectory(dir=WORK) as tmp,
        args.csv.open("x", encoding="utf8", newline="") as out,
        patch("filex.gpu.capacidad", return_value=(False, 0, "CPU benchmark")),
    ):
        root = Path(tmp).resolve()
        fx = FileX(raices_lectura=[str(root)], entrada_unica="src.mkv")
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "encoder",
                "profile",
                "crf",
                "width",
                "height",
                "frames",
                "verdict",
                "ms",
                "bytes",
                "ssim",
            ]
        )
        src = source(root, 640, 5)
        verify(src, "h264", 640, 5 * FPS)
        for codec, encoder, base in (
            ("h264", "libx264", 30),
            ("hevc", "libx265", 28),
            ("av1", "libsvtav1", 30),
        ):
            previous = None
            for profile, crf in (
                ("calidad", base - 4),
                ("equilibrio", base),
                ("reduccion", base + 4),
            ):
                dst = root / f"{codec}-{profile}.mp4"
                start = time.perf_counter()
                result = fx.convertir(
                    str(src),
                    str(dst),
                    {"codec_video": codec, "perfil_video": profile},
                    timeout=45,
                )
                elapsed = round(1000 * (time.perf_counter() - start), 1)
                if not result.ok or selected_encoder(dst) != encoder:
                    raise ValueError((result.veredicto, result.motivo, encoder))
                (step,) = result.saltos
                decision = step.video
                if (
                    decision.get("nvenc") is not False
                    or decision.get("perfil_video") != profile
                    or decision.get("calidad_constante") != crf
                    or decision.get("codec_video_real") != encoder
                    or decision.get("degradado_motivo") != "CPU benchmark"
                ):
                    raise ValueError(decision)
                verify(dst, codec, 640, 5 * FPS)
                size = dst.stat().st_size
                score = similarity(src, dst)
                row = [
                    encoder,
                    profile,
                    crf,
                    640,
                    360,
                    5 * FPS,
                    result.veredicto,
                    elapsed,
                    size,
                    score,
                ]
                writer.writerow(row)
                out.flush()
                print(*row, flush=True)
                if previous and not (size < previous[0] and score < previous[1]):
                    raise ValueError(f"Unexpected size or SSIM order for {encoder}")
                previous = size, score


if __name__ == "__main__":
    main()
