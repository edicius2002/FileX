"""Mide lotes de OCR en el mismo banco B11 que comparar_ocr.py.

Desde el clon, con psutil instalado en el Python de medida y pesos ya locales:
python scripts/medir_rendimiento_ocr.py --motor rapidocr=.venv-ocr/Scripts/python.exe

Cada lote abre un trabajador y repite una página. Después del primer lote se
miden aparte 20 lecturas en caliente. Los tiempos incluyen el protocolo, sin
rasterizado ni cierre. La RAM es la suma de RSS del trabajador y descendientes
durante las lecturas. La VRAM libre es global y solo se consulta en CUDA.
Ambos extremos son muestras, pueden omitir picos y dependen de la carga ajena.
"""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time

if __package__:
    from . import comparar_ocr as banco
else:
    import comparar_ocr as banco


TAMANOS = ("escaneado_d2", "escaneado_d1", "escaneado_d4f")
LOTES = (1, 10, 50)


def resumen(ms):
    return dict(n=len(ms), mediana_ms=round(statistics.median(ms), 2),
                p95_ms=round(banco._p95(ms), 2), primera_ms=round(ms[0], 2),
                tiempos_ms=[round(t, 2) for t in ms])


@contextmanager
def memoria(pid, cuda):
    import psutil

    try:
        proceso = psutil.Process(pid)
    except psutil.Error as exc:
        raise ValueError("trabajador no disponible para medir la RAM") from exc
    picos = dict(ram_max_mib=None, vram_libre_min_mib=None, muestras_ram=0, muestras_vram=0)
    fin = threading.Event()

    def ram():
        try:
            rss = proceso.memory_info().rss
            for hijo in proceso.children(recursive=True):
                try:
                    rss += hijo.memory_info().rss
                except psutil.NoSuchProcess:
                    pass
        except psutil.Error:
            picos["error_ram"] = True
            return
        picos["muestras_ram"] += 1
        picos["ram_max_mib"] = max(picos["ram_max_mib"] or 0, round(rss / 2**20, 2))

    def vram():
        libre = banco.gpu.vram_libre_mib()
        if libre is None:
            picos["error_vram"] = True
            return
        picos["muestras_vram"] += 1
        anterior = picos["vram_libre_min_mib"]
        picos["vram_libre_min_mib"] = libre if anterior is None else min(anterior, libre)

    def muestrear(leer, intervalo):
        while not fin.wait(intervalo):
            leer()

    hilos = [threading.Thread(target=muestrear, args=(ram, 0.05))]
    ram()
    if cuda:
        vram()
        hilos.append(threading.Thread(target=muestrear, args=(vram, 0.5)))
    for hilo in hilos:
        hilo.start()
    try:
        yield picos
    finally:
        fin.set()
        for hilo in hilos:
            hilo.join()
        ram()
        if cuda:
            vram()


def lecturas(reg, t, motor, ruta, dispositivo, n, limite):
    proveedor = banco.PROVEEDORES[dispositivo][motor]
    tiempos = []
    vacias = 0
    with memoria(t.meta["pid"], dispositivo == "cuda") as picos:
        inicio = time.perf_counter()
        for _ in range(n):
            antes = time.perf_counter()
            if antes >= limite:
                raise TimeoutError
            r = reg.procesar(motor, str(ruta), dispositivo=dispositivo,
                             timeout=min(banco.sidecar.TIMEOUT_PETICION_S, limite - antes))
            tiempos.append(1000 * (time.perf_counter() - antes))
            if banco._fallo_lectura(r, dispositivo, proveedor) or t.reciclados:
                raise banco.sidecar.ErrorTrabajador("lectura inválida o cambio de trabajador")
            vacias += not r["texto"].strip()
        total = time.perf_counter() - inicio
    if not picos["muestras_ram"] or picos.get("error_ram") or picos.get("error_vram"):
        raise ValueError("memoria no disponible")
    return dict(**resumen(tiempos), total_ms=round(total * 1000, 2), vacias=vacias, **picos)


def medir(motor, python, ruta, dispositivo, lotes, repeticiones, limite):
    resultado = dict(motor=motor, dispositivo=dispositivo, doc=ruta.stem,
                     completo=False, lotes=[])
    try:
        with banco.reservar(dispositivo):
            for i, n in enumerate(lotes):
                if time.perf_counter() >= limite:
                    raise TimeoutError
                with banco.sidecar.Registro(python=str(python)) as reg:
                    if dispositivo == "cuda":
                        d = reg.admitir(motor, banco.sidecar.megapixeles(str(ruta)), dispositivo)
                        if not d.ok or d.libre_mib is None:
                            raise banco.gpu.GpuOcupada("admisión rechazada")
                    inicio = time.perf_counter()
                    t = reg.obtener(motor, dispositivo)
                    arranque = round(1000 * (time.perf_counter() - inicio), 2)
                    if t.meta.get("proveedor") != banco.PROVEEDORES[dispositivo][motor]:
                        raise banco.sidecar.ErrorTrabajador("proveedor inesperado")
                    for clave in ("modelo", "proveedor", "version"):
                        resultado[clave] = t.meta.get(clave)
                    lote = lecturas(reg, t, motor, ruta, dispositivo, n, limite)
                    lote.update(arranque_ms=arranque,
                                con_arranque_ms=round(arranque + lote["total_ms"], 2))
                    resultado["lotes"].append(lote)
                    if i == 0:
                        resultado["caliente"] = lecturas(
                            reg, t, motor, ruta, dispositivo, repeticiones, limite)
        resultado["arranques"] = resumen([lote["arranque_ms"] for lote in resultado["lotes"]])
        resultado["completo"] = True
    except (banco.sidecar.ErrorTrabajador, banco.gpu.GpuOcupada, OSError, ValueError,
            subprocess.SubprocessError) as exc:
        resultado["error"] = type(exc).__name__
    return resultado


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--motor", action="append", required=True, metavar="NOMBRE=PYTHON")
    p.add_argument("--dispositivo", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--documentos", nargs="+", choices=sorted(banco.SELECCION), default=TAMANOS)
    p.add_argument("--lotes", nargs="+", type=int, choices=LOTES, default=LOTES)
    p.add_argument("--lecturas", type=int, default=20)
    p.add_argument("--plazo", type=int, metavar="SEGUNDOS",
                   help="Plazo compartido de inferencia. El arranque y el cierre pueden rebasarlo.")
    args = p.parse_args()
    if args.lecturas <= 0 or (args.plazo is not None and args.plazo <= 0):
        p.error("lecturas y plazo deben ser positivos")
    if len(set(args.lotes)) != len(args.lotes) or len(set(args.documentos)) != len(args.documentos):
        p.error("lote o documento repetido")
    motores = {}
    for par in args.motor:
        nombre, _, ruta = par.partition("=")
        if nombre in motores or nombre not in banco.PROVEEDORES[args.dispositivo]:
            p.error("motor duplicado o incompatible")
        if not Path(ruta).is_file():
            p.error(f"falta el intérprete de {nombre}")
        motores[nombre] = Path(ruta).absolute()
    gs = shutil.which("gswin64c") or shutil.which("gs")
    if not gs:
        p.error("falta Ghostscript")
    try:
        import psutil
    except ImportError:
        p.error("el intérprete del banco necesita psutil para muestrear la RAM")
    informe = dict(lotes=args.lotes, lecturas=args.lecturas, psutil=psutil.__version__,
                   ram="RSS muestreada del trabajador y sus hijos durante las lecturas",
                   vram="libre global muestreada solo en CUDA",
                   plazo_s=args.plazo,
                   ghostscript=subprocess.check_output([gs, "--version"], text=True, timeout=20).strip(),
                   resultados=[])
    with tempfile.TemporaryDirectory(prefix="filex-ocr-ms-") as tmp:
        base = Path(tmp)
        muestras = banco.preparar(gs, base, False)
        seleccion = [m for m in muestras if m["doc"] in args.documentos]
        informe["muestras"] = sorted(seleccion, key=lambda m: m["mpx"])
        limite = time.perf_counter() + args.plazo if args.plazo else float("inf")
        psutil.cpu_percent()
        for motor, python in motores.items():
            for m in informe["muestras"]:
                ruta = base / (m["doc"] + ".png")
                r = medir(motor, python, ruta, args.dispositivo, args.lotes, args.lecturas, limite)
                r["cpu_global_pct"] = psutil.cpu_percent()
                informe["resultados"].append(r)
    print(json.dumps(informe, indent=2))
    return 0 if all(r["completo"] for r in informe["resultados"]) else 1


if __name__ == "__main__":
    sys.exit(main())
