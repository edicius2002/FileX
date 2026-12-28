"""Run the three CPU entry points against the two generated Chinese fixtures."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from filex import ocr_documental
from scripts.validar_idiomas_ocr import TEXTOS, evaluar


ROOT = Path(__file__).resolve().parents[2]
OPTIONS = {"perfil_documental": "chino_auto", "dispositivo": "cpu"}
PYTHON = [sys.executable, "-B", "-X", "utf8", "-m"]


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def run(env, *args):
    result = subprocess.run([*PYTHON, *args], cwd=ROOT, env=env, timeout=180,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            encoding="utf8", check=True)
    return result.stdout.strip()


async def mcp_read(env, base, source, lang):
    server = StdioServerParameters(command=sys.executable, cwd=ROOT, env=env,
                                   args=[*PYTHON[1:], "filex.mcp", "--raiz", str(base)])
    args = dict(entrada=str(source), salida=str(base / "mcp.txt"),
                salida_json=str(base / "mcp.json"), idioma=lang, **OPTIONS)
    with anyio.fail_after(180), (base / "mcp.log").open("w", encoding="utf8") as log:
        async with stdio_client(server, errlog=log) as channels, ClientSession(*channels) as client:
            await client.initialize()
            response = await client.call_tool("ocr", args)
            check(not response.is_error, "OCR request rejected")
            job = json.loads(response.content[0].text)
            while True:
                params = dict(job_id=job["job_id"], accion="resultado")
                reply = await client.call_tool("job", params)
                check(not reply.is_error, "Job query failed")
                status = json.loads(reply.content[0].text)
                check(status["job_id"] == job["job_id"], "Unexpected job ID")
                if status["estado"] != "working":
                    break
                await anyio.sleep(0.1)
            check(status["estado"] == "completed" and status["ok"]
                  and status["ruta_salida"] == args["salida"]
                  and status["ruta_json"] == args["salida_json"], "Unexpected MCP result")
            return status


def verify_pair(base, name, digest, lang):
    doc = json.loads((base / f"{name}.json").read_bytes())
    text = (base / f"{name}.txt").read_bytes()
    check(doc["source_sha256"] == digest and doc["profile"] == OPTIONS["perfil_documental"]
          and doc["requested_language"] == lang and ocr_documental.render(doc).encode() == text,
          "Evidence mismatch")
    page, = doc["pages"]
    engine = page["engine"]
    check(engine["variant"] == "v6" and engine["device"] == "cpu"
          and engine["provider"] == "CPUExecutionProvider", "Unexpected reader")
    return text


def probe(base, fixtures, lang):
    base.mkdir()
    source = base / "input" / f"{lang}.png"
    source.parent.mkdir()
    output = base / "output"
    output.mkdir()
    source.write_bytes((fixtures / source.name).read_bytes())
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    env = dict(os.environ, TEMP=str(base), TMP=str(base), TMPDIR=str(base),
               FILEX_CACHE_DIR=str(base / "cache"), CUDA_VISIBLE_DEVICES="")
    start = time.perf_counter()
    cli = json.loads(run(env, "filex", "--raiz", base, "ocr", source, base / "cli.txt",
                         "--perfil-documental", OPTIONS["perfil_documental"], "--idioma", lang,
                         "--dispositivo", "cpu", "--salida-json", base / "cli.json", "--json"))
    after_cli = time.perf_counter()
    mcp = anyio.run(mcp_read, env, base, source, lang)
    after_mcp = time.perf_counter()
    watch = ("filex.watcher", "--raiz", base, "--vigilar", source.parent, "--salida", output,
             "--destino", "txt", "--ocr", "rapidocr", "--idioma", lang, "--params",
             json.dumps(OPTIONS), "--memoria", base / "memory.json", "--estables", "1",
             "--ciclos", "1", "--sin-cerrojo", "--json")
    event = json.loads(run(env, *watch))
    after_watch = time.perf_counter()
    check(event["estado"] == "convertido", "Watcher failed")
    watched, = output.iterdir()
    check(watched.suffix == ".txt", "Unexpected watcher output")
    mtime = watched.stat().st_mtime_ns
    check(not run(env, *watch) and watched.stat().st_mtime_ns == mtime
          and list(output.iterdir()) == [watched], "Watcher repeated a job")
    end = time.perf_counter()
    for result in (cli, mcp, event["ocr"]):
        check(result["idioma_pedido"] == lang and OPTIONS.items() <= result.items(),
              "Unexpected language, profile or device")
    text = verify_pair(base, "cli", digest, lang)
    check(text == verify_pair(base, "mcp", digest, lang) == watched.read_bytes(),
          "Different readings")
    check(hashlib.sha256(source.read_bytes()).hexdigest() == digest, "Input changed")
    times = [start, after_cli, after_mcp, after_watch, end]
    return dict(seconds=[round(b - a, 3) for a, b in zip(times, times[1:])],
                **evaluar(TEXTOS[lang], text.decode()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    args = parser.parse_args()
    runs = ROOT / ".filex-cache/ocr-chino/v1-interfaces"
    runs.mkdir(parents=True, exist_ok=True)
    base = Path(tempfile.mkdtemp(dir=runs))
    results = {}
    for lang in ("zh-Hans", "zh-Hant"):
        results[lang] = probe(base / lang, args.fixtures, lang)
        print(lang, json.dumps(results[lang]), flush=True)
    (base / "results.json").write_text(json.dumps(results), encoding="utf8")
    return int(any(r["distancia"] for r in results.values()))


if __name__ == "__main__":
    sys.exit(main())
