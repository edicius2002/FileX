"""Ensayo Windows con dos lanzadores instalados y un registro privado y compartido."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from .mcp_r75 import EXPERIMENTALES, HERRAMIENTAS, REPO


def exigir(ok, motivo):
    if not ok:
        raise RuntimeError(motivo)


def huella(path):
    return sha256(path.read_bytes()).hexdigest()


async def ensayo(anterior, nueva, base, edad):
    raiz = base / "documentos"
    tmp = base / "tmp"
    raiz.mkdir()
    tmp.mkdir()
    entrada = raiz / "alpha.png"
    shutil.copyfile(REPO / "corpus/imagen/alpha.png", entrada)
    if edad:
        shutil.copyfile(edad, raiz / "edad.png")
    env = dict(PATH=os.environ["PATH"], TEMP=str(tmp), TMP=str(tmp), TMPDIR=str(tmp),
               FILEX_CACHE_DIR=str(base / "cache"), FILEX_CERROJO_DIR=str(base / "locks"),
               MAGICK_OCL_DEVICE="OFF", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    trabajos = {}
    salidas = {}
    for fase, script in (("anterior", anterior), ("nueva", nueva), ("reversion", anterior)):
        servidor = StdioServerParameters(
            command="powershell.exe", cwd=raiz, env=env,
            args=["-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned",
                  "-File", str(script), "mcp", "--raiz", "."])
        async with stdio_client(servidor) as io, ClientSession(*io) as cliente:
            await cliente.initialize()
            tools = {t.name: t for t in (await cliente.list_tools()).tools}
            exigir(set(tools) == set(HERRAMIENTAS), fase + ": herramientas")
            opciones = tools["ocr"].input_schema["properties"]
            exigir(opciones["experimental"]["enum"] == EXPERIMENTALES, fase + ": modos")

            async def llamar(metodo, **args):
                r = await cliente.call_tool(metodo, args)
                exigir(not r.is_error, fase + ": " + metodo)
                return json.loads(r.content[0].text)

            async def ejecutar(metodo, destino, **args):
                with anyio.fail_after(650):
                    r = await llamar(metodo, salida=str(destino), **args)
                    jid = r["job_id"]
                    exigir(jid not in trabajos, "Identificador repetido")
                    while r["estado"] == "working":
                        await anyio.sleep(0.25)
                        r = await llamar("job", job_id=jid, accion="resultado")
                    exigir(r["estado"] == "completed" and r["job_id"] == jid,
                           fase + ": " + str(r.get("motivo", metodo)))
                    registro = tmp / "filex-trabajos" / (jid + ".json")
                    trabajos[jid] = registro, huella(registro)
                    salidas[destino] = huella(destino)

            for jid, (registro, digest) in trabajos.items():
                r = await llamar("job", job_id=jid, accion="resultado")
                exigir((r["estado"], r["job_id"]) == ("completed", jid), "Trabajo perdido")
                exigir(huella(registro) == digest, "Registro modificado")
            for path, digest in salidas.items():
                exigir(huella(path) == digest, "Salida modificada")
            salida = raiz / (fase + ".webp")
            await ejecutar("convert", salida, entrada=str(entrada))
            exigir(salidas[salida] == salidas[raiz / "anterior.webp"], "WebP diferente")
            if fase == "nueva" and edad:
                txt = raiz / "agn.txt"
                await ejecutar("ocr", txt, entrada=str(raiz / "edad.png"), dispositivo="cpu",
                               experimental="experimental_agn_cpu", campo_agn="edad")
                sidecar = txt.with_suffix(".json")
                rev = json.loads(sidecar.read_bytes())["segunda_lectura"]
                exigir(rev["aplicada"] is False and rev["revisadas"] > 0, "Revisión AGN")
                salidas[sidecar] = huella(sidecar)
            print(fase, len(trabajos), len(salidas), salidas[salida], flush=True)
    exigir(all(huella(p) == h for p, h in salidas.items()), "Cambio tras cerrar el servidor")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anterior", type=Path)
    parser.add_argument("nueva", type=Path)
    parser.add_argument("--edad", type=Path, help="PNG sintético con una edad")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="FileX R8 ") as tmp:
        anyio.run(ensayo, args.anterior.resolve(strict=True), args.nueva.resolve(strict=True),
                  Path(tmp).resolve(), args.edad)
