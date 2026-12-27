"""Audit a trusted local FileX commit offline, using synthetic data only."""

import argparse
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from itertools import combinations
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
TEST = ROOT / "pruebas/test_auditoria_chino.py"
REGRESSION = (
    "chino_historico",
    "chino_pp",
    "chino_vlm",
    "consenso_chino",
    "diagnostico_mcp_chino",
    "alineacion_chino",
    "banco_chino_reserva",
    "evidencia_chino",
    "importes_chino",
    "orden_chino_columnas",
)
VISION = ("orientacion_chino", "revision_chino", "segmentacion_chino_guji")
PHASES = ("regression", "vision", "installed", "cost")


def run(argv, cwd, *, env=None, timeout=90):
    return subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        check=True,
        timeout=timeout,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ).stdout


def snapshot(revision, work):
    if not re.fullmatch("[0-9a-f]{7,40}", revision):
        raise ValueError("Expected a commit hash")
    commit = run(["git", "rev-parse", "--verify", revision + "^{commit}"], ROOT).decode().strip()
    # Export only the build inputs, pilots and synthetic regression modules.
    paths = [
        "pyproject.toml",
        "README.md",
        "LICENSE",
        "filex",
        "bench/scripts",
        "scripts/revisar_consenso_chino.py",
        "pruebas/test_ocr.py",
        *(f"pruebas/test_{name}.py" for name in REGRESSION + VISION),
    ]
    archive = run(["git", "archive", "--format=zip", commit, "--", *paths], ROOT)
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        source.extractall(work / "source")
    return commit


def environment(work):
    # Use a fresh cache for each run. No discovery of external conversion engines.
    env = {k: os.environ[k] for k in ("SystemRoot", "COMSPEC") if k in os.environ}
    tmp = str(work)
    env.update(
        PATH=tmp,
        TMP=tmp,
        TEMP=tmp,
        TMPDIR=tmp,
        HOME=tmp,
        USERPROFILE=tmp,
        FILEX_CACHE_DIR=tmp,
        PYTHONNOUSERSITE="1",
        PYTHONDONTWRITEBYTECODE="1",
        CUDA_VISIBLE_DEVICES="",
        HF_HUB_OFFLINE="1",
        PIP_CONFIG_FILE=os.devnull,
        PYTHONUTF8="1",
        PIP_DISABLE_PIP_VERSION_CHECK="1",
        COLUMNS="200",
    )
    return env


def suite(names):
    tests = unittest.TestLoader().loadTestsFromNames(names)
    result = unittest.TestResult()
    tests.run(result)
    # Never include subtest parameters, assertion messages or tracebacks.
    problems = [test.id().split(" ", 1)[0] for test, _ in result.failures + result.errors]
    return {
        "tests": result.testsRun,
        "skipped": len(result.skipped),
        "failures": problems,
        "ok": bool(result.testsRun and result.wasSuccessful() and not result.skipped),
    }


def witness():
    start = time.perf_counter_ns()
    sum(i * i for i in range(250_000))
    loop = (time.perf_counter_ns() - start) / 1e6
    start = time.perf_counter_ns()
    try:
        run(["ffprobe", "-version"], Path.cwd(), timeout=20)
        launch = (time.perf_counter_ns() - start) / 1e6
    except (OSError, subprocess.SubprocessError):
        launch = None
    return {"loop_ms": round(loop, 2), "ffprobe_ms": None if launch is None else round(launch, 2)}


def positions(order, expected):
    if (
        not expected
        or len(set(expected)) != len(expected)
        or any(type(i) is not int for i in order)
        or sorted(order) != sorted(expected)
    ):
        raise ValueError("Source identities lost or duplicated")
    ranks = [expected.index(i) for i in order]
    return {
        "correct": sum(i == rank for i, rank in enumerate(ranks)),
        "total": len(order),
        "inversions": sum(a > b for a, b in combinations(ranks, 2)),
        "pairs": len(order) * (len(order) - 1) // 2,
    }


def cost(*, numeric):
    from test_auditoria_chino import page, rect

    from bench.scripts.orden_chino_columnas import orden_columnas
    from bench.scripts.orientacion_chino import render, select_region
    from filex.ocr_chino_pp import vertical

    boxes = [rect(12 * x + y % 2, 34 * y) for y in range(4) for x in range(8)]
    lines = ["風雪" + (str(i) if numeric else chr(0x4E10 + i)) for i in range(len(boxes))]
    data = page(lines, boxes)
    plan = select_region(data)
    calls = {
        "legacy_txt": lambda: vertical(lines, boxes),
        "columns_indices": lambda: orden_columnas(boxes),
        "region_txt": lambda: render(data, select_region(data)),
    }
    samples = {key: [] for key in calls}
    batch = 128
    expected = [8 * row + col for col in reversed(range(8)) for row in range(4)]
    quality = {}
    for key, call in calls.items():
        result = call()
        order = [lines.index(line) for line in result.split("\n")] if isinstance(result, str) else result
        quality[key] = positions(order, expected)
    for turn in range(9):
        keys = list(calls)
        for key in keys[turn % 3 :] + keys[: turn % 3]:
            start = time.perf_counter_ns()
            for _ in range(batch):
                calls[key]()
            samples[key].append((time.perf_counter_ns() - start) / batch / 1000)
    return {
        "label": "SUCIA",
        "profile": plan["profile"],
        "reason": plan["reason"],
        "boxes": len(boxes),
        "repetitions": 9,
        "batch": batch,
        "order": quality,
        "median_us": {key: round(median(values), 2) for key, values in samples.items()},
    }


def installed(work):
    from importlib.metadata import version

    import filex
    from filex import ocr

    site = work / "site"
    if not Path(filex.__file__).resolve().is_relative_to(site):
        raise RuntimeError("Unexpected package location")
    python = [sys.executable, "-B", "-X", "utf8", "-m"]
    env = dict(os.environ, PYTHONPATH=str(site))
    catalog = json.loads(run([*python, "filex.mcp", "--catalogo"], work, env=env))
    (schema,) = [tool["inputSchema"] for tool in catalog if tool["name"] == "ocr"]
    cli = run([*python, "filex", "ocr", "--help"], work, env=env).decode()
    watcher = run([*python, "filex.watcher", "--help"], work, env=env).decode()
    fields = {}
    for key in ("chino_historico", "perfil_documental", "salida_json"):
        option = "--" + key.replace("_", "-")
        fields[key] = {
            "core": key in ocr.OPCIONES,
            "cli": option in cli,
            "mcp": key in schema["properties"],
            "watcher": option in watcher,
        }
    checks = suite(["test_auditoria_chino.Installed"])
    checks["ok"] &= all(fields["chino_historico"].values())
    return dict(checks, filex=version("filex"), sdk=version("mcp"), fields=fields)


def phase(name):
    # Each phase is a fresh isolated interpreter. The installed checks have no
    # source tree on sys.path, even when the launcher runs from a checkout.
    work = Path.cwd()
    base = work / ("site" if name == "installed" else "source")
    sys.path[:0] = [str(base), str(work)]
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        if name == "installed":
            report = installed(work)
        elif name == "cost":
            report = {"han": cost(numeric=False), "numeric_suffix": cost(numeric=True)}
            # A conservative abstention is a coverage gap. Score it even when
            # the integrity checks pass. Require the unambiguous Han control.
            report["ok"] = all(
                report["han"]["order"][key]["correct"] == report["han"]["boxes"]
                for key in ("columns_indices", "region_txt")
            )
        else:
            modules = VISION if name == "vision" else REGRESSION
            group = "Vision" if name == "vision" else "Pilots"
            report = {
                "previous": suite(["pruebas.test_" + m for m in modules]),
                "independent": suite(["test_auditoria_chino." + group]),
            }
            report["ok"] = all(entry["ok"] for entry in report.values())
    print(json.dumps(dict(report, python=platform.python_version())))


def audit(revision, vision_python):
    cache = ROOT / ".filex-cache"
    cache.mkdir(mode=0o700, exist_ok=True)
    if cache.resolve() != cache:
        raise ValueError("Redirected cache")
    with tempfile.TemporaryDirectory(dir=cache, prefix="audit-") as tmp:
        work = Path(tmp)
        commit = snapshot(revision, work)
        harness = work / "runner.py"
        controls = work / TEST.name
        shutil.copyfile(__file__, harness)
        shutil.copyfile(TEST, controls)
        report = {
            "commit": commit,
            "holdout": "closed",
            "blind_metrics": None,
            "harness_sha256": hashlib.sha256(harness.read_bytes()).hexdigest(),
            "controls_sha256": hashlib.sha256(controls.read_bytes()).hexdigest(),
        }
        env = environment(work)
        for name in PHASES:
            python = vision_python if name == "vision" else sys.executable
            try:
                if name == "installed":
                    run(
                        [
                            python,
                            "-B",
                            "-m",
                            "pip",
                            "install",
                            "--no-index",
                            "--no-deps",
                            "--no-cache-dir",
                            "--no-build-isolation",
                            "--no-compile",
                            "--target",
                            "site",
                            "./source",
                        ],
                        work,
                        env=env,
                    )
                if name == "cost":
                    witness()  # Warm the process witness.
                    report["before"] = witness()
                output = run(
                    [python, "-I", "-B", "-X", "utf8", str(harness), "--phase", name],
                    work,
                    env=env,
                    timeout=180,
                )
                report[name] = json.loads(output)
                if name == "cost":
                    report["after"] = witness()
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                report[name] = {"ok": False, "error": type(exc).__name__}
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--vision-python", type=Path, default=Path(sys.executable))
    args = parser.parse_args()
    try:
        report = audit(args.revision, args.vision_python.resolve())
    except (OSError, ValueError, subprocess.SubprocessError, zipfile.BadZipFile):
        print("Cannot export the requested commit or prepare local storage.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0 if all(report[name]["ok"] for name in PHASES) else 1


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--phase" and sys.argv[2] in PHASES:
        phase(sys.argv[2])
    else:
        sys.exit(main())
