"""B1 follow-up with a loopback HTTP server and a real MCP stdio client."""

import json
import os
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from filex import api
from filex.nucleo import FileX
from filex.servicio import Trabajos


async def submit(call, name, **args):
    result = await call(name, args)
    query = {"accion": "resultado", "job_id": result["job_id"]}
    with anyio.fail_after(90):
        while True:
            result = await call("job", query)
            if result["estado"] != "working":
                return result, query
            await anyio.sleep(0.1)


async def batch(call, inputs, out, **options):
    return await submit(call, "batch", entradas=list(map(str, inputs)),
                        formato_destino="webp", directorio_salida=str(out), **options)


async def decode(folder, files):
    with anyio.fail_after(30):
        await anyio.run_process(["magick", *files, "null:"], cwd=folder, stdin=subprocess.DEVNULL)


async def pages(kind, call, folder, source):
    for ext in ("pptx", "pdf", "odp"):
        target = folder / f"{kind}-{ext}"
        fmt = "png" if ext == "pdf" else "jpg"
        result, _ = await submit(call, "convert", entrada=str(folder / f"G1.{ext}"),
                                 salida=str(target), todas_las_paginas=True, formato_destino=fmt)
        assert result["estado"] == "completed" and result["paginas"] == 2
        files = sorted(target.glob(f"*.{fmt}"))
        assert [p.name for p in files] == [result["patron"] % i for i in (1, 2)]
        await decode(folder, files)
        print(kind, ext, "decoded both pages")
    invalid, _ = await batch(call, [source / "10.png"], folder, reintentos=2)
    assert invalid["fallidos"] == 1 and invalid["reintentos_realizados"] == 0


async def cases(kind, call, folder, source):
    for index in (1, 5, 10):
        out = folder / f"{kind}-{index}"
        out.mkdir()
        broken = out / "10.png"
        broken.write_bytes((source / broken.name).read_bytes())
        inputs = [source / f"0{i}.png" for i in range(1, 10)]
        inputs.insert(index - 1, broken)
        result, _ = await batch(call, inputs, out)
        assert result["estado"] == "failed" and result["convertidos"] == 9
        assert result["fallidos"] == 1 and broken.name not in str(result)
        failure, = result["fallos"]
        assert failure["indice"] == index and failure["motivo"]
        files = sorted(out.glob("*.webp"))
        assert [p.name for p in files] == [f"0{i}.webp" for i in range(1, 10)]
        before = [p.stat().st_mtime_ns for p in files]
        broken.write_bytes((source / "01.png").read_bytes())
        retry = [inputs[f["indice"] - 1] for f in result["fallos"]]
        done, _ = await batch(call, retry, out)
        assert done["estado"] == "completed" and done["fallos"] == [] and done["n"] == 1
        assert before == [p.stat().st_mtime_ns for p in files]
        await decode(out, [*files, out / "10.webp"])
        print(kind, index, failure["motivo"], "retried 1, preserved 9")

    result, query = await batch(call, [source / "missing.png"] * 41, folder)
    indices = []
    for page in (1, 2, 3):
        assert len(result["fallos"]) <= 20
        indices.extend(f["indice"] for f in result["fallos"])
        if page < 3:
            assert result["siguiente_pagina_fallos"] == page + 1
            result = await call("job", dict(query, pagina_fallos=page + 1))
    assert "siguiente_pagina_fallos" not in result
    assert indices == list(range(1, 42))
    print(kind, "41 failures in 3 pages")
    if "--paginas" in sys.argv:
        await pages(kind, call, folder, source)


async def run(folder):
    source = Path(".venv-compara/inputs/B1").resolve(strict=True)
    fx = FileX([str(source), str(folder)], [str(folder)])
    if "--paginas" in sys.argv:
        slides = folder / "G1.pptx"
        slides.write_bytes((source.parent / slides.name).read_bytes())
        for ext in (".pdf", ".odp"):
            result = fx.convertir(str(slides), str(slides.with_suffix(ext)), timeout=90)
            assert result.ok, result.motivo
    server = api.construir(fx, host="127.0.0.1", puerto=0, trabajos=Trabajos(str(folder / "jobs")))
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def request_http(name, args):
        data = None
        if name in ("batch", "convert"):
            endpoint = "lote" if name == "batch" else "convertir"
            data = json.dumps(args).encode()
        else:
            endpoint = (f"trabajos/{args['job_id']}?accion=resultado"
                        f"&pagina_fallos={args.get('pagina_fallos', 1)}")
        request = urllib.request.Request(f"http://127.0.0.1:{server.server_port}/{endpoint}",
                                         data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.load(response)

    async def http(name, args):
        return await anyio.to_thread.run_sync(request_http, name, args)

    try:
        await cases("http", http, folder, source)
    finally:
        server.shutdown()
        server.server_close()

    env = {k: os.environ[k] for k in ("PATH", "PYTHONPATH", "PYTHONUTF8", "FILEX_CACHE_DIR")
           if k in os.environ}
    env.update(TEMP=str(folder), MAGICK_OCL_DEVICE="OFF")
    params = StdioServerParameters(command=sys.executable, env=env,
        args=["-B", "-X", "utf8", "-m", "filex.mcp", "--raiz", str(source), "--raiz", str(folder)])
    async with stdio_client(params) as channels, ClientSession(*channels) as client:
        await client.initialize()

        async def mcp(name, args):
            response = await client.call_tool(name, args)
            return json.loads(response.content[0].text)

        await cases("mcp", mcp, folder, source)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        anyio.run(run, Path(tmp).resolve())
