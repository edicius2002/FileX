"""Capture the public Python interfaces. Raw observations stay in a new local directory."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from http.client import HTTPConnection
import wave

from filex import api, nucleo
from filex.servicio import Trabajos
from .procedencia import registrar

ROOT = Path(__file__).resolve().parents[2]
V1 = ROOT / "contracts" / "v1"


def casos():
    return json.loads((V1 / "casos.json").read_text("utf-8"))["casos"]


def normalizar(resultado: dict, raiz=None) -> dict:
    """Only remove measured latency, ephemeral job IDs and the known run prefix."""
    def visit(value, key=""):
        if isinstance(value, dict):
            return {k: visit(v, k) for k, v in value.items()}
        if isinstance(value, list):
            return [visit(v) for v in value]
        if key in ("ms", "ms_motor", "inspect_ms") and type(value) in (int, float):
            return 0
        if key == "job_id" and isinstance(value, str) and value:
            return "<job>"
        if raiz and isinstance(value, str):
            prefix = str(raiz) + os.sep
            if value == str(raiz):
                return "<run>"
            if value.startswith(prefix):
                return "<run>/" + value[len(prefix):].replace(os.sep, "/")
        return value
    return visit(resultado)


def comparar(antes, ahora):
    return sorted(k for k in antes.keys() | ahora.keys()
                  if k not in antes or k not in ahora or antes[k] != ahora[k])


@contextmanager
def servidor(fx, carpeta, *, trabajadores_lote=1):
    srv = api.construir(fx, trabajos=Trabajos(str(carpeta)), host="127.0.0.1", puerto=0,
                        trabajadores_lote=trabajadores_lote)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    def request(path, body=None):
        conn = HTTPConnection("127.0.0.1", srv.server_port, timeout=60)
        try:
            conn.request("POST" if body else "GET", path,
                         json.dumps(body).encode() if body else None,
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != (202 if body else 200):
                raise RuntimeError(f"HTTP {response.status} on {path.split('/')[1]}")
            return json.load(response)
        finally:
            conn.close()

    try:
        yield request
    finally:
        srv.shutdown()
        thread.join()
        srv.server_close()


def http(request, args, *, lote=False):
    start = request("/lote" if lote else "/convertir", args)
    deadline = time.monotonic() + max(300, len(args.get("entradas", [])) * 2)
    while time.monotonic() < deadline:
        job = request(f"/trabajos/{start['job_id']}?accion=resultado")
        if job["estado"] != "working":
            return {"inicio": start, "resultado": job}
        time.sleep(job["sondeo_ms"] / 1000)
    raise TimeoutError("HTTP job")


async def mcp(root, args, metadata):
    from mcp.client.session import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client
    import anyio

    env = {k: os.environ[k] for k in ("PATH", "FILEX_CACHE_DIR", "PYTHONUTF8",
                                      "FILEX_IMAGEN_DOC", "MAGICK_OCL_DEVICE", "PYTHONHASHSEED") if k in os.environ}
    server = StdioServerParameters(command=sys.executable, env=env,
                                   args=["-X", "utf8", "-m", "bench.migracion.procedencia",
                                         str(metadata), "filex.mcp", "--raiz", str(root)],
                                   cwd=str(ROOT))
    async with stdio_client(server) as channels, ClientSession(*channels) as client:
        await client.initialize()

        async def call(method, params):
            response = await client.call_tool(method, params)
            if response.is_error:
                raise RuntimeError(f"MCP {method} failed")
            return json.loads(response.content[0].text)

        with anyio.fail_after(300):
            start = await call("convert", args)
            while True:
                job = await call("job", {"job_id": start["job_id"], "accion": "resultado"})
                if job["estado"] != "working":
                    return {"inicio": start, "resultado": job}
                await anyio.sleep(job["sondeo_ms"] / 1000)


def preparar(origen, folder):
    if origen == "synthetic:png16":
        from pruebas.test_fidelidad_rc4 import png16
        src = folder / "deep.png"
        src.write_bytes(png16(32767, width=16))
    elif origen == "synthetic:mono":
        src = folder / "mono.wav"
        with wave.open(str(src), "wb") as out:
            out.setparams((1, 2, 16000, 0, "NONE", ""))
            out.writeframes(b"\0\0" * 16000)
    elif origen == "synthetic:truncated":
        src = folder / "broken.png"
        src.write_bytes((ROOT / "corpus/imagen/alpha.png").read_bytes()[:16])
    else:
        src = folder / Path(origen).name
        shutil.copyfile(ROOT / origen, src)
    with src.open("rb") as f:
        if f.read(43).startswith(b"version https://git-lfs.github.com"):
            raise ValueError(f"Missing LFS fixture {origen}")
    return src


def capturar(case, interface, root):
    folder = root / case["id"] / interface
    metadata = folder / "procedencia.json"
    inputs, outputs = folder / "in", folder / "out"
    inputs.mkdir(parents=True)
    outputs.mkdir()
    src = preparar(case["entrada"], inputs)
    dst = outputs / (src.stem + "." + case["destino"])
    args = {"entrada": str(src), "salida": str(dst)}
    busy = case["id"] == "busy"
    if busy and not nucleo._reservar_destino(str(dst)):
        raise RuntimeError("Cannot acquire test reservation")
    try:
        if interface in ("cli", "watcher"):
            cmd = (["filex", "--raiz", str(folder), "convertir", str(src), str(dst)]
                   if interface == "cli" else
                   ["filex.watcher", "--raiz", str(folder), "--vigilar", str(inputs),
                    "--salida", str(outputs), "--destino", case["destino"],
                    "--ciclos", "4", "--intervalo", "0.1", "--estables", "2"])
            proc = subprocess.run([sys.executable, "-X", "utf8", "-m",
                                   "bench.migracion.procedencia", str(metadata), *cmd, "--json"],
                                  cwd=ROOT, capture_output=True, timeout=300)
            data = {"rc": proc.returncode, "resultado": json.loads(proc.stdout)}
        elif interface == "http":
            with registrar(metadata):
                fx = nucleo.FileX([str(folder)], [str(outputs)])
            with servidor(fx, folder / "jobs") as request:
                data = http(request, args)
        elif interface == "mcp":
            import anyio
            data = anyio.run(mcp, folder, args, metadata)
        else:
            raise ValueError(interface)
    finally:
        if busy:
            nucleo._soltar_destino(str(dst))
    if not metadata.is_file():
        raise ValueError("Missing engine provenance")
    if "inicio" in data and data["inicio"]["job_id"] != data["resultado"]["job_id"]:
        raise ValueError("Job identity changed during polling")
    data["publicado"] = dst.exists()
    if dst.exists() and not dst.stat().st_size:
        raise ValueError("Empty output")
    result = data["resultado"]
    success = result.get("ok", result.get("estado") == "convertido")
    if (data["publicado"] != case["publicado"] or success != case["publicado"]
            or data.get("rc", 0) != int(not case["publicado"])
            or (busy and "otra conversión" not in result.get("motivo", ""))):
        raise ValueError(f"Unexpected publication or status: {case['id']}/{interface}")
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--comparar", type=Path)
    opts = parser.parse_args()
    os.environ["PYTHONHASHSEED"] = "0"
    root = opts.salida.resolve()
    root.mkdir(parents=True)
    captured = {}
    failures = []
    for case in casos():
        for interface in case["interfaces"]:
            key = case["id"] + "/" + interface
            try:
                item = capturar(case, interface, root)
                captured[key] = normalizar(item, root)
                print(key, item["resultado"].get("veredicto"), flush=True)
            except Exception as exc:
                failures.append(key)
                print(key, type(exc).__name__, str(exc)[:160], file=sys.stderr)
    (root / "casos.json").write_text(json.dumps(captured, ensure_ascii=False, indent=2)
                                     + "\n", encoding="utf8")
    if opts.comparar:
        failures.extend(comparar(json.loads(opts.comparar.read_text("utf8")), captured))
    if failures:
        raise SystemExit("Missing or different cases: " + ", ".join(sorted(set(failures))))


if __name__ == "__main__":
    main()
