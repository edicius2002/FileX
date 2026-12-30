"""R7.5. Ejecutar con Python, MCP 2.x e ImageMagick local. No requiere modelos OCR."""

import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.types import ListRootsResult, Root, TextContent


REPO = Path(__file__).resolve().parents[2]
HERRAMIENTAS = ["convert", "inspect", "list_targets", "batch", "job", "ocr"]
EXPERIMENTALES = [
    "experimental_chino_r6", "experimental_agn_cpu", "experimental_manuscrito",
    "experimental_consenso", "experimental_chino_r8",
]
CAMPOS_AGN = [
    "edad", "numero", "asiento", "pasaporte", "ingreso", "ingresos",
    "numero_fecha", "salida", "salidas",
]


def servidor(base, datos, tmp):
    ruta = os.environ["PATH"]
    magick = Path(sys.prefix) / "ImageMagick"
    if (magick / "magick.exe").is_file():
        ruta = str(magick) + os.pathsep + ruta
    return StdioServerParameters(
        command=sys.executable, cwd=base,
        args=["-B", "-X", "utf8", "-m", "filex.mcp", "--raiz", str(datos)],
        env=dict(PATH=ruta, PYTHONPATH=str(REPO), PYTHONNOUSERSITE="1",
                 TEMP=str(tmp), TMP=str(tmp), TMPDIR=str(tmp),
                 FILEX_CACHE_DIR=str(base / "cache"), FILEX_CERROJO_DIR=str(base / "locks"),
                 CUDA_VISIBLE_DEVICES="", MAGICK_OCL_DEVICE="OFF", MAGICK_THREAD_LIMIT="2",
                 OMP_NUM_THREADS="2", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1"),
    )


class MCPStdio(unittest.TestCase):
    def test_seis_herramientas(self):
        with TemporaryDirectory(prefix="filex r75 ") as temporal:
            anyio.run(self.probar, Path(temporal).resolve())

    async def probar(self, base):
        datos, tmp = base / "datos", base / "tmp"
        datos.mkdir()
        tmp.mkdir()
        entrada = datos / "alpha.png"
        shutil.copyfile(REPO / "corpus" / "imagen" / entrada.name, entrada)

        async def raices(ctx):
            return ListRootsResult(roots=[Root(uri=datos.as_uri())])

        with anyio.fail_after(90):
            async with stdio_client(servidor(base, datos, tmp)) as canales:
                async with ClientSession(*canales, list_roots_callback=raices) as cliente:
                    await cliente.initialize()
                    herramientas = (await cliente.list_tools()).tools
                    self.assertCountEqual([h.name for h in herramientas], HERRAMIENTAS)
                    ocr = next(h for h in herramientas if h.name == "ocr")
                    props = ocr.input_schema["properties"]
                    self.assertEqual(props["experimental"]["enum"], EXPERIMENTALES)
                    self.assertEqual(props["campo_agn"]["enum"], CAMPOS_AGN)
                    await self.ejercitar(cliente, entrada, tmp / "filex-trabajos")

    async def ejercitar(self, cliente, entrada, registro):
        async def llamar(nombre, *, rechazar=False, **argumentos):
            respuesta = await cliente.call_tool(nombre, argumentos)
            self.assertEqual(len(respuesta.content), 1, nombre)
            bloque = respuesta.content[0]
            self.assertIsInstance(bloque, TextContent)
            self.assertEqual(respuesta.is_error, rechazar, f"{nombre}: {bloque.text}")
            return json.loads(bloque.text)

        async def terminar(inicio):
            self.assertEqual(inicio["estado"], "working", inicio)
            with anyio.fail_after(30):
                while True:
                    r = await llamar("job", job_id=inicio["job_id"], accion="resultado")
                    self.assertEqual(r["job_id"], inicio["job_id"])
                    if r["estado"] != "working":
                        self.assertEqual(r["estado"], "completed", r)
                        return r
                    await anyio.sleep(r["sondeo_ms"] / 1000)

        destinos = await llamar("list_targets", formato_origen="png")
        self.assertIn("webp", destinos["destinos"])
        info = await llamar("inspect", ruta=str(entrada))
        self.assertEqual((info["firma"], info["ancho"], info["alto"]), ("png", 200, 200))

        # Dos valores válidos por separado, incompatibles entre sí. El servicio
        # debe rechazarlos antes de reservar el primer identificador de trabajo.
        carpeta = entrada.parent / "ocr"
        carpeta.mkdir()
        rechazo = await llamar("ocr", rechazar=True, entrada=str(entrada),
                               salida=str(carpeta / "texto.txt"), dispositivo="cpu",
                               experimental="experimental_chino_r8", campo_agn="edad")
        self.assertIn("campo_agn", rechazo["error"])
        self.assertIn("experimental_agn_cpu", rechazo["error"])
        self.assertNotIn("job_id", rechazo)
        self.assertTrue(registro.is_dir())
        self.assertEqual(list(registro.glob("*.json")), [])
        self.assertEqual(list(carpeta.iterdir()), [])

        salida = entrada.with_suffix(".webp")
        conversion = await terminar(await llamar("convert", entrada=str(entrada), salida=str(salida)))
        self.assertTrue(conversion["ok"], conversion)
        self.assertEqual(Path(conversion["ruta_salida"]), salida)
        self.assertEqual(conversion["bytes"], salida.stat().st_size)

        lote = entrada.parent / "lote"
        lote.mkdir()
        resumen = await terminar(await llamar("batch", entradas=[str(entrada)],
                                              directorio_salida=str(lote), formato_destino="webp"))
        self.assertNotEqual(resumen["job_id"], conversion["job_id"])
        self.assertEqual((resumen["n"], resumen["convertidos"], resumen["fallidos"]), (1, 1, 0))
        for archivo in (salida, lote / salida.name):
            cabecera = archivo.read_bytes()[:12]
            self.assertEqual((cabecera[:4], cabecera[8:]), (b"RIFF", b"WEBP"))
        self.assertCountEqual([p.stem for p in registro.glob("*.json")],
                              [conversion["job_id"], resumen["job_id"]])
        self.assertEqual(list(carpeta.iterdir()), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
