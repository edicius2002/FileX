"""Offline historical OCR contract probe. Run with the FileX MCP interpreter."""
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from filex import __version__, ocr, ocr_chino_pp as pp, sidecar


def sdk_version():
    try:
        return metadata.version("mcp")
    except metadata.PackageNotFoundError:
        return None


def _run(argv, env=None):
    return subprocess.run(argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          encoding="utf8", check=True, timeout=60).stdout


def _schema(tools):
    tool, = [t for t in tools if t["name"] == "ocr"]
    return tool["inputSchema"]


def _choices(schema):
    return schema["properties"].get("chino_historico", {}).get("enum", [])


def _digest(schema):
    data = json.dumps(schema, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()


def _cases():
    yield "omitted", {}
    for profile in ocr.PERFILES:
        yield profile, dict(perfil_documental=profile)
    for reader in ocr.CHINO_HISTORICO:
        yield reader, dict(chino_historico=reader, idioma="zh-Hant")
    for name, options in {
        "unknown": dict(chino_historico="invalid"),
        "boolean": dict(chino_historico=False),
        "null": dict(chino_historico=None),
        "language": dict(idioma="es"),
        "engine": dict(motor="paddleocr"),
        "rows": dict(por_filas=True),
        "local": dict(perfil_local=True),
        "complete": dict(completar_texto=True),
        "low_dpi": dict(ppp=71),
        "profile": dict(perfil_documental="chino_registros"),
        "sidecar": dict(salida_json="extra.json"),
        "pair": dict(perfil_documental="chino_registros", salida_json="extra.json"),
        "null_profile": dict(perfil_documental=None),
        "null_json": dict(salida_json=None),
        "invalid_profile": dict(perfil_documental="registros"),
        "incompatible": dict(perfil_documental="chino_historico", chino_historico="glm"),
        "invalid_extension": dict(perfil_documental="chino_registros", salida_json="extra.txt"),
    }.items():
        yield name, {"chino_historico": "v6", **options}


async def _admission(client, args):
    """Distinguish rejection before dispatch from the deliberate job failure."""
    import anyio

    result = await client.call_tool("ocr", args)
    body = json.loads(result.content[0].text)
    if len(result.content) != 1 or "synthetic" in result.content[0].text:
        return "unexpected"
    if result.is_error and set(body) == {"error"}:
        return "rejected"
    if (result.is_error or body.get("estado") != "working" or not body.get("job_id")
            or set(body) - {"job_id", "estado", "sondeo_ms", "aviso_cerrojo"}):
        return "unexpected"
    while True:
        job = await client.call_tool("job", dict(job_id=body["job_id"], accion="resultado"))
        status = json.loads(job.content[0].text)
        if (len(job.content) != 1 or status.get("job_id") != body["job_id"]
                or "synthetic" in job.content[0].text):
            return "unexpected"
        if status.get("estado") != "working":
            break
        await anyio.sleep(0.03)
    if (not job.is_error and status.get("estado") == "failed" and status.get("ok") is False
            and status.get("motivo") == "el destino ya existe"
            and set(status) == {"job_id", "estado", "ms", "ok", "motivo"}):
        return "admitted"
    return "unexpected"


async def _wire(base, env):
    import anyio
    from jsonschema import Draft202012Validator
    from mcp.client.session import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    server = StdioServerParameters(
        command=sys.executable, cwd=ROOT, env=env,
        args=["-B", "-X", "utf8", "-m", "filex.mcp", "--raiz", str(base)])
    # Two independent stops before any engine can run, even if overwrite
    # protection regresses. The input has no PDF signature.
    src, dst = base / "fixture.pdf", base / "existing.txt"
    src.write_bytes(b"synthetic")
    dst.write_bytes(b"sentinel")
    cases = {}
    with anyio.fail_after(60), open(os.devnull, "w") as log:
        async with stdio_client(server, errlog=log) as channels:
            async with ClientSession(*channels) as client:
                init = await client.initialize()
                listing = await client.list_tools()
                schema = _schema(listing.model_dump(by_alias=True, exclude_none=True)["tools"])
                validator = Draft202012Validator(schema)
                for name, options in _cases():
                    if options.get("salida_json"):
                        options["salida_json"] = str(base / options["salida_json"])
                    args = dict(entrada=str(src), salida=str(dst), dispositivo="cpu", **options)
                    cases[name] = dict(schema=validator.is_valid(args),
                                       service=await _admission(client, args))
    if dst.read_bytes() != b"sentinel" or (base / "extra.json").exists():
        raise RuntimeError("Unexpected output")
    return init.server_info.version, schema, cases


def contract():
    import anyio

    with TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        # Keep job records, orphan cleanup and discovery away from real work.
        env = dict(TEMP=tmp, TMP=tmp, TMPDIR=tmp, FILEX_CACHE_DIR=tmp, PATH=tmp,
                   CUDA_VISIBLE_DEVICES="", PYTHONNOUSERSITE="1", COLUMNS="160")
        if os.name == "nt":
            env["SystemRoot"] = os.environ["SystemRoot"]
        python = [sys.executable, "-B", "-X", "utf8", "-m"]
        help_text = _run([*python, "filex", "ocr", "--help"], env)
        match = re.search(r"--chino-historico\s+\[\{([^}]+)\}", help_text)
        cli = match[1].split(",") if match else []
        local = _schema(json.loads(_run([*python, "filex.mcp", "--catalogo"], env)))
        version, wire, cases = anyio.run(_wire, base, env)
    return dict(python=platform.python_version(), sdk=sdk_version(), filex=__version__,
                server=version, core=list(ocr.CHINO_HISTORICO), cli=cli,
                catalog=_choices(local), wire=_choices(wire),
                catalog_sha256=_digest(local), wire_sha256=_digest(wire),
                fields=sorted(wire["properties"]), cases=cases)


# Query package metadata using the selected worker Python without importing
# RapidOCR, ONNX Runtime, Transformers or Torch.
_METADATA = """
from importlib import metadata
import json, platform, sys
versions = {}
base = None
for name in sys.argv[1:]:
    try:
        dist = metadata.distribution(name)
        versions[name] = dist.version
        if name == "rapidocr":
            base = str(dist.locate_file("rapidocr/models"))
    except metadata.PackageNotFoundError:
        versions[name] = None
print(json.dumps([platform.python_version(), versions, base]))
"""


def _worker(reader, packages):
    python = ocr.python_ocr(reader, "cpu")
    try:
        version, versions, models = json.loads(
            _run([python, "-I", "-B", "-c", _METADATA, *packages]))
    except (OSError, subprocess.SubprocessError, ValueError):
        return dict(python=None, packages=None), None
    return dict(python=version, packages=versions), Path(models) if models else None


def _onnx(bundled, cache):
    states = {}
    for name in pp._SHA:
        folder = cache / "ppv5" / "models" if name.startswith("ch_PP-OCRv5") else bundled
        if folder is None:
            states[name] = "unlocated"
            continue
        try:
            pp._verificar(folder / name)
            states[name] = "verified"
        except ValueError:
            states[name] = "mismatch"
        except FileNotFoundError:
            states[name] = "missing"
        except OSError:
            states[name] = "unreadable"
    return states


def inventory():
    cache = Path(os.environ.get("FILEX_MODELOS_CHINOS") or ROOT / ".filex-cache/ocr-chino")
    rapid, bundled = _worker("v6", ["rapidocr", "onnxruntime", "onnxruntime-gpu"])
    vlm, _ = _worker("glm", ["transformers", "torch", "Pillow"])
    files = ("config.json", "processor_config.json", "tokenizer.json", "model.safetensors")
    present = {}
    for reader in sidecar.CHINOS_VLM:
        folder = cache.expanduser() / "vlm" / reader
        present[reader] = {name: (folder / name).is_file() and (folder / name).stat().st_size > 0
                           for name in files}
    return dict(pp_worker=rapid, vlm_worker=vlm, onnx=_onnx(bundled, cache),
                vlm_nonempty=present, consensus=list(ocr._CONSENSO))


def main():
    sdk = sdk_version()
    if not sdk or int(sdk.split(".")[0]) < 2:
        print(json.dumps(dict(sdk=sdk, error="Requires mcp>=2")))
        return 2
    try:
        report = contract()
        report["inventory"] = inventory()
    except Exception as exc:
        print(json.dumps(dict(error=type(exc).__name__)))
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    admitted = {*ocr.CHINO_HISTORICO, *ocr.PERFILES, "omitted", "profile", "pair"}
    drift = any(case["service"] != ("admitted" if name in admitted else "rejected")
                for name, case in report["cases"].items())
    return int(report["core"] != report["cli"] or report["core"] != report["wire"]
               or report["catalog_sha256"] != report["wire_sha256"]
               or report["filex"] != report["server"] or drift)


if __name__ == "__main__":
    raise SystemExit(main())
