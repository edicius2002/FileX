"""R5, interfaz compilada con Chromium y el adaptador Python real.

Desde la raíz, con Playwright para Python, Chromium, ImageMagick y alpha.png de LFS:
    npm.cmd --prefix apps/desktop run build
    python -m bench.migracion.ronda5_ui --salida .filex-cache/r5-ui/medidas.json

Se simulan los diálogos y el puente de Tauri. Cada muestra comienza sin hijo.
Se elige la carpeta antes de los archivos y se repite la misma selección para
conservar la sesión del hijo. El segundo requestAnimationFrame da margen para
que Chromium pinte el resultado. No mide la presentación en un monitor físico.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Timer
from time import perf_counter, time
import uuid


ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".filex-cache/r5-ui"
ORIGIN = "https://filex.local/"
ALPHA = "1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81"

# Date.now() y Trabajo.fin comparten la época Unix. performance.now() mide
# intervalos locales sin depender del reloj de pared ni del sondeo de Playwright.
MEDIR = """
id => new Promise((resolve, reject) => {
  const button = document.getElementById(id);
  const result = document.getElementById('result');
  if (button.disabled) return reject(Error('Control deshabilitado: ' + id));
  const timer = setTimeout(() => reject(Error('Sin respuesta: ' + id)), 180000);
  const observer = new MutationObserver(() => {
    if (button.disabled || button.hidden) return;
    observer.disconnect();
    const ready = performance.now();
    requestAnimationFrame(() => requestAnimationFrame(() => {
      const visible = performance.now(), wall = Date.now();
      clearTimeout(timer);
      if (Math.abs(wall - epoch - (visible - start)) > 5)
        return reject(Error('Cambio del reloj de pared'));
      if (id === 'run') {
        const rect = document.getElementById('status').getBoundingClientRect();
        if (result.hidden || result.dataset.level !== 'ok' || !rect.height ||
            rect.bottom <= 0 || rect.top >= innerHeight)
          return reject(Error(result.innerText));
      }
      resolve({dom_ms: ready - start, visible_ms: visible - start, wall});
    }));
  });
  observer.observe(button, {attributes: true, attributeFilter: ['disabled', 'hidden']});
  const start = performance.now(), epoch = Date.now();
  button.click();
})
"""


def resumen(filas):
    """Mediana y p95 de rango más cercano por fase y tamaño, sin calentamientos."""
    grupos = {}
    for fila in filas:
        if not fila["calentar"]:
            grupos.setdefault((fila["fase"], fila["n"]), []).append(fila)
    series = []
    for (fase, n), grupo in grupos.items():
        medidas = {}
        for k in grupo[0]:
            if k.endswith("_ms") or k == "sondeos":
                vals = sorted(f[k] for f in grupo)
                medidas[k] = dict(mediana=median(vals), p95=vals[math.ceil(.95 * len(vals)) - 1])
        series.append(dict(fase=fase, n=n, muestras=len(grupo), **medidas))
    return series


def tiempos(registro, respuesta, visible):
    inicio, fin = registro["creado"] * 1000, registro["fin"] * 1000
    # Date.now tiene precisión de milisegundos. El primer resultado terminal
    # en Python debe ser posterior al cierre y anterior al segundo frame.
    if (registro["estado"] != "completed" or not 0 < inicio <= fin <= respuesta <= visible + 1
            or not fin <= visible):
        raise ValueError("Cierre incoherente o relojes desalineados")
    return dict(trabajo_ms=fin - inicio, espera_respuesta_ms=respuesta - fin,
                notificacion_ms=visible - fin)


class Puente:
    def __init__(self, args, tmp, n):
        self.args = args
        self.tmp = tmp
        self.out = tmp / "out"
        self.out.mkdir()
        self.files = [str(tmp / f"{i:03}.png") for i in range(n)]
        self.hijo = None
        self.llamadas = Counter()
        self.final = None

    def iniciar(self):
        cmd = [self.args.python, "-X", "utf8", "-m", "filex.escritorio",
               "--lectura", self.tmp, "--escritura", self.out,
               "--estado", self.tmp.parent / "state", "--sesion", uuid.uuid4().hex]
        env = dict(os.environ, CUDA_VISIBLE_DEVICES="", MAGICK_OCL_DEVICE="OFF",
                   FILEX_CACHE_DIR=str(self.tmp.parent / "cache"),
                   FILEX_CERROJO_DIR=str(self.tmp.parent / "locks"))
        env.pop("PYTHONPATH", None)
        self.hijo = subprocess.Popen(cmd, cwd=self.args.raiz_python, env=env,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.limite = Timer(190, self.hijo.kill)
        self.limite.start()

    def cerrar(self):
        if self.hijo:
            self.hijo.stdin.close()
            try:
                self.hijo.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.hijo.kill()
                self.hijo.wait()
                raise
            finally:
                self.limite.cancel()
                self.hijo.stdout.close()
            if self.hijo.returncode:
                raise RuntimeError(f"Python terminó con código {self.hijo.returncode}")

    def invoke(self, cmd, args):
        if cmd.startswith("plugin:event"):
            return 1
        if cmd == "seleccionar_salida":
            return str(self.out)
        if cmd == "seleccionar_archivos":
            return self.files
        if cmd != "solicitar":
            raise ValueError(cmd)
        req = args["peticion"]
        self.llamadas[req["metodo"]] += 1
        inicio = perf_counter()
        primera = self.hijo is None
        if primera:
            self.iniciar()
        self.hijo.stdin.write(json.dumps(req, ensure_ascii=False, separators=(",", ":")).encode() + b"\n")
        self.hijo.stdin.flush()
        res = json.loads(self.hijo.stdout.readline())
        if primera:
            self.primera_ms = (perf_counter() - inicio) * 1000
        if res.get("resultado", {}).get("estado") == "completed" and self.final is None:
            self.final = (res["resultado"]["job_id"], time() * 1000)
        return res


def muestra(page, puente, convertir):
    page.expose_function("ipc", puente.invoke)
    page.add_init_script("""window.isTauri = true;
        window.__TAURI_INTERNALS__ = {invoke:(cmd,args={})=>window.ipc(cmd,args),transformCallback:()=>1}""")
    page.goto(ORIGIN)
    page.click("#folder")
    page.wait_for_selector("#add:enabled")
    for fase in ("frio", "caliente"):
        puente.llamadas.clear()
        medida = page.evaluate(MEDIR, "add")
        medida.pop("wall")
        if fase == "frio":
            medida.update(primera_respuesta_ms=puente.primera_ms)
        filas = page.locator("#list li").evaluate_all(
            "rows => rows.map(r => [r.querySelector('.name').title, r.querySelector('small').textContent])")
        if filas != [[p, "PNG · 200 × 200 px · Transparencia"] for p in puente.files]:
            raise ValueError(f"Metadatos incorrectos: {filas[:1]}")
        destinos = page.locator("#format option").evaluate_all("opts => opts.map(o => o.value)")
        if "webp" not in destinos or page.is_disabled("#run"):
            raise ValueError(f"Revisar ImageMagick y formatos: {destinos}")
        yield dict(fase=fase, llamadas=dict(puente.llamadas), destinos=destinos, **medida)
    if convertir:
        page.select_option("#format", "webp")
        medida = page.evaluate(MEDIR, "run")
        job, respuesta = puente.final
        path, = (puente.tmp.parent / "state").glob(f"*/{job}.json")
        registro = json.loads(path.read_text(encoding="utf-8"))
        salidas = {puente.out / Path(p).with_suffix(".webp").name for p in puente.files}
        if registro["job_id"] != job or set(puente.out.iterdir()) != salidas:
            raise ValueError("No coinciden el trabajo o las salidas")
        firmas = {sha256(f.read_bytes()).hexdigest() for f in salidas}
        if len(firmas) != 1 or sha256(b"").hexdigest() in firmas:
            raise ValueError("WebP vacío o distinto")
        yield dict(fase="conversion", sondeos=puente.llamadas["job"], sha256=firmas.pop(),
                   **tiempos(registro, respuesta, medida.pop("wall")), **medida)


def ejecutar(args):
    from playwright.sync_api import sync_playwright

    alpha = (ROOT / "corpus/imagen/alpha.png").read_bytes()
    if sha256(alpha).hexdigest() != ALPHA:
        raise ValueError("Materializar corpus/imagen/alpha.png con Git LFS")
    if not (args.raiz_python / "filex/escritorio.py").is_file():
        raise ValueError("Falta el adaptador Python")
    dist = args.dist.resolve(strict=True)

    def recurso(route):
        url = route.request.url
        path = (dist / (url.removeprefix(ORIGIN) or "index.html")).resolve()
        if url.startswith(ORIGIN) and path.is_relative_to(dist) and path.is_file():
            route.fulfill(path=path)
        else:
            route.abort()

    filas = []
    CACHE.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        for i in range(-args.calentar, args.repetir):
            for n in args.lotes:
                with TemporaryDirectory(dir=CACHE) as tmp:
                    datos = Path(tmp) / "inputs"
                    datos.mkdir()
                    puente = Puente(args, datos, n)
                    for p in puente.files:
                        Path(p).write_bytes(alpha)
                    page = browser.new_page(viewport=dict(width=1080, height=740))
                    page.route("**/*", recurso)
                    try:
                        for fila in muestra(page, puente, n in args.conversiones):
                            filas.append(dict(n=n, turno=i, calentar=i < 0, **fila))
                    finally:
                        puente.cerrar()
                        page.close()
        browser.close()
        return dict(chromium=browser.version, muestras=filas, resumen=resumen(filas))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "apps/desktop/dist")
    parser.add_argument("--python", type=Path, default=Path(sys.executable))
    parser.add_argument("--raiz-python", type=Path, default=ROOT)
    parser.add_argument("--lotes", nargs="+", type=int, default=[1, 10, 50, 100])
    parser.add_argument("--conversiones", nargs="*", type=int, default=[1])
    parser.add_argument("--calentar", type=int, default=1)
    parser.add_argument("--repetir", type=int, default=20)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    if args.repetir < 1 or args.calentar < 0 or min(args.lotes) < 1 or max(args.lotes) > 100:
        parser.error("Revisar repeticiones y tamaños (1–100)")
    args.python = args.python.resolve(strict=True)
    if args.salida.exists():
        parser.error("Seleccionar un archivo de salida nuevo")
    datos = ejecutar(args)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    with args.salida.open("x", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)
    print(json.dumps(datos["resumen"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
