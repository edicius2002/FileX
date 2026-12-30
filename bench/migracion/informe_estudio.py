"""Read-only progress and checks for the full A2 protocol."""
import argparse
from contextlib import redirect_stdout
import csv
import json
import time
from pathlib import Path

from .estudio import evaluar, exclusivo

SIZES = (1, 100, 1000)
SYSTEMS = ("windows", "linux")
SESSIONS = (1, 2)


def comparar(series):
    expected = {f"{s}-{i}-{n}" for s in SYSTEMS for i in SESSIONS for n in SIZES}
    if set(series) != expected:
        return []
    result = []
    for n in SIZES:
        time_ok = memory_ok = tail_ok = True
        for system in SYSTEMS:
            for session in SESSIONS:
                metrics = series[f"{system}-{session}-{n}"]["metrics"]
                py, probe = metrics["python"], metrics["rust"]
                if py["count"] != 30 or probe["count"] != 30:
                    return []
                time_ok &= probe["p50"] <= .80 * py["p50"]
                memory_ok &= probe["peak_bytes"] <= .80 * py["peak_bytes"]
                tail_ok &= probe["p95"] <= 1.05 * py["p95"]
        result.append((n, time_ok, memory_ok, tail_ok))
    return result


def leer(folder):
    config = json.loads((folder / "config.json").read_text("utf8"))
    rounds = config["rounds"]
    series, progress, refs = {}, {}, {}
    for session in range(1, config["sessions"]+1):
        for n in config["sizes"]:
            for system in config["systems"]:
                key = f"{system}-{session}-{n}"
                path = folder / (key + ".jsonl")
                if not path.exists():
                    try:
                        progress[key] = path.with_suffix(".part").read_bytes().count(b"\n")
                    except FileNotFoundError:
                        progress[key] = 0
                    continue
                rows = [json.loads(line) for line in path.read_text("utf8").splitlines()]
                series[key] = evaluar(rows, n, system, config, refs)
                progress[key] = len(rows)
    return series, progress, 4 * (rounds + 3)


def exportar(series, path):
    if not comparar(series):
        raise ValueError("Full study required for publication")
    fields = ["platform", "session", "images", "mode", "build", "python", "accounting", "count",
              "p50", "p95", "cpu_ms", "peak_bytes", "bytes", "plan_pct", "run_pct", "verify_pct"]
    with path.open("x", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for name, data in series.items():
            system, session, n = name.split("-")
            for mode, metrics in data["metrics"].items():
                writer.writerow(dict(platform=system, session=session, images=n, mode=mode,
                                     **{k: data[k] for k in ("build", "python", "accounting", "bytes")},
                                     **metrics))


def imprimir(folder):
    series, progress, size = leer(folder)
    print(f"# A2 · {len(series)}/{len(progress)} series completas")
    print(f"\n{sum(progress.values())}/{size * len(progress)} registros, incluidos calentamientos.")
    for archived in sorted(folder.glob("*.interrupted")):
        count = archived.read_bytes().count(b"\n")
        print(f"\n{archived.name.split('.')[0]} · {count} registros excluidos de un intento interrumpido.")
    for key, count in progress.items():
        if key not in series and count:
            print(f"\n{key} · {count}/{size} registros sin cerrar.")
    if series:
        print("\n| Serie | Modo | p50 ms | p95 ms | CPU mediana ms | Pico MiB |")
        print("| --- | --- | ---: | ---: | ---: | ---: |")
        for key, data in series.items():
            for mode, m in data["metrics"].items():
                print(f"| {key} | {mode} | {m['p50']:.2f} | {m['p95']:.2f} | "
                      f"{m['cpu_ms']:.2f} | {m['peak_bytes']/2**20:.2f} |")
        print("\n| Python persistente | Planificación % | Ejecución % | Verificación % |")
        print("| --- | ---: | ---: | ---: |")
        for key, data in series.items():
            m = data["metrics"]["python"]
            print(f"| {key} | {m['plan_pct']:.2f} | {m['run_pct']:.2f} | {m['verify_pct']:.2f} |")
    checks = comparar(series)
    if not checks:
        print("\nComparación pendiente de las 12 series de 30 repeticiones.")
        return
    print("\n## Prototipo híbrido frente a Python persistente")
    print("\nCada columna exige que el umbral se cumpla en las cuatro series de ese tamaño.")
    print("\n| Lote | Ahorro p50 ≥ 20 % | Ahorro en pico ≥ 20 % | Aumento p95 ≤ 5 % |")
    print("| --- | --- | --- | --- |")
    for n, time, memory, tail in checks:
        print(f"| {n} | " + " | ".join("Sí" if flag else "No" for flag in (time, memory, tail)) + " |")
    print("\nEl prototipo omite controles de producción. Estos datos no autorizan su activación.")


def activo(folder):
    try:
        with exclusivo(folder):
            return False
    except BlockingIOError:
        return True
    except PermissionError:
        # Windows msvcrt returns EACCES for an overlapping file lock.
        import os
        if os.name != "nt":
            raise
        return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--seguir", action="store_true", help="Update informe.md while a study holds its lock")
    options.add_argument("--csv", type=Path, help="Publish aggregate metrics for a complete study")
    args = parser.parse_args()
    if args.csv:
        return exportar(leer(args.folder)[0], args.csv)
    if not args.seguir:
        return imprimir(args.folder)
    tmp = args.folder / "informe.tmp"
    while True:
        running = activo(args.folder)
        with tmp.open("w", encoding="utf8") as stream, redirect_stdout(stream):
            imprimir(args.folder)
            print("\nCoordinador " + ("activo." if running else "detenido."))
        tmp.replace(args.folder / "informe.md")
        if not running:
            break
        time.sleep(60)


if __name__ == "__main__":
    main()
