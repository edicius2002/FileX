"""Real local HTTP and MCP jobs, plus a new process without Ghostscript."""

import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from referencia import inputs, jobs, root

from filex import api
from filex.nucleo import FileX

folder = root / sys.argv[1]
folder.mkdir(exist_ok=False)


def save(name, data):
    (folder / f"{name}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print(name, str(data)[:185], flush=True)


def cases(kind):
    for key in ("I1", "D1"):
        src, ext = jobs[key]
        yield (
            key,
            "convert",
            {
                "entrada": str(Path(src).resolve()),
                "salida": str((folder / f"{kind}-{key}.{ext}").resolve()),
            },
        )
    dst = (folder / (kind + "-B1")).resolve()
    dst.mkdir()
    yield (
        "B1",
        "batch",
        {
            "entradas": sorted(str(p.resolve()) for p in (inputs / "B1").glob("*.png")),
            "formato_destino": "webp",
            "directorio_salida": str(dst),
        },
    )


def http():
    fx = FileX(
        raices_lectura=[str(Path.cwd())], raices_escritura=[str(folder.resolve())]
    )
    for key, (src, ext) in jobs.items():
        if key.startswith("O"):
            continue
        d = fx.planificar(str(src), str(folder / ("plan." + ext)))
        save(
            "plan-" + key,
            {
                "pasos": [str(p.arista) for p in d.camino.pasos] if d.hay else [],
                "aviso": d.aviso,
                "motivo": d.motivo,
            },
        )
    srv = api.construir(fx, host="127.0.0.1", puerto=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def req(path, body=None):
        r = urllib.request.Request(
            f"http://127.0.0.1:{srv.server_port}/" + path,
            data=json.dumps(body).encode() if body else None,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(r, timeout=60) as res:
            return json.load(res)

    try:
        for key, op, args in cases("http"):
            job = req("convertir" if op == "convert" else "lote", args)
            for _ in range(1200):
                result = req("trabajos/" + job["job_id"] + "?accion=resultado")
                if result.get("estado") != "working":
                    break
                time.sleep(0.2)
            save("http-" + key, result)
    finally:
        srv.shutdown()
        srv.server_close()


async def mcp():
    env = {
        k: os.environ[k]
        for k in ("PATH", "FILEX_CACHE_DIR", "PYTHONPATH", "PYTHONUTF8")
    }
    server = StdioServerParameters(
        command=sys.executable,
        args=["-B", "-X", "utf8", "-m", "filex.mcp", "--raiz", str(Path.cwd())],
        env=env,
    )
    async with stdio_client(server) as channels, ClientSession(*channels) as client:
        await client.initialize()
        save("tools", [t.name for t in (await client.list_tools()).tools])

        async def call(name, args):
            response = await client.call_tool(name, args)
            return json.loads(response.content[0].text)

        for key, op, args in cases("mcp"):
            job = await call(op, args)
            if "job_id" not in job:
                save("mcp-" + key, job)
                continue
            for _ in range(1200):
                result = await call(
                    "job", {"job_id": job["job_id"], "accion": "resultado"}
                )
                if result.get("estado") != "working":
                    break
                await anyio.sleep(0.2)
            save("mcp-" + key, result)


if __name__ == "__main__":
    env = os.environ.copy()
    env["PATH"] = os.pathsep.join(
        p
        for p in env["PATH"].split(os.pathsep)
        if not (Path(p) / "gswin64c.exe").exists()
    )
    for k, cmd in [
        ("motores", ["motores"]),
        (
            "G3",
            [
                "--raiz",
                ".",
                "convertir",
                str(inputs / "G1.pptx"),
                str(folder / "G3.jpg"),
            ],
        ),
    ]:
        p = subprocess.run(
            [sys.executable, "-B", "-m", "filex", *cmd, "--json"],
            env=env,
            check=False,
            capture_output=True,
        )
        print(p.returncode, p.stderr[-200:])
        (folder / ("sin-gs-" + k + ".json")).write_bytes(p.stdout)
    for i in (1, 2, 3):
        name = f"G3segunda{i}"
        # The original controles.py reads the shared folder. Isolate later runs.
        target = (folder if "--aislar" in sys.argv[2:] else root) / "alternativas"
        target.mkdir(exist_ok=True)
        p = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "filex",
                "--raiz",
                ".",
                "convertir",
                str(inputs / "G1.pptx"),
                str(target / (name + ".jpg")),
                "--pagina",
                "2",
                "--json",
            ],
            env=env,
            check=False,
            capture_output=True,
        )
        (target / (name + ".json")).write_bytes(p.stdout)
    http()
    anyio.run(mcp)
