"""Compara los pasos con aviso D9 de la ronda 3 en muestras sintéticas.

python -X utf8 scripts/medir_metadatos.py --comprobar --salida metadatos.json

Mide el texto de los paquetes y los metadatos por separado. No certifica
la maquetación, las imágenes ni la calidad final de una cadena de FileX.
"""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unicodedata
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from filex import verificador
from filex.certificacion import _TEXTO


REPETIDO = """<!doctype html><html><head><meta charset="utf-8">
<title>Edición</title><meta name="author" content="Alicia"></head>
<body><h1>Edición</h1><p>Alicia</p><h1>Edición</h1>
<p>Alicia</p><p>salida Unknown</p></body></html>"""


def preparar(base):
    """Agrupar por origen. Cada rama lee el mismo paquete de entrada."""
    pasos = []
    casos = []

    def convertir(origen, destino, motor, *opciones):
        if motor == "pandoc":
            orden = [motor, origen, *opciones, "-o", destino]
        else:
            orden = [motor, origen, destino, *opciones]
        pasos.append(orden)

    def comparar(caso, entrada, extension, *opciones):
        for motor in ("pandoc", "ebook-convert"):
            destino = f"{caso}/{motor}.{extension}"
            convertir(entrada, destino, motor, *(opciones if motor == "ebook-convert" else ()))
            casos.append((caso, motor, entrada, destino))
            if caso in ("mobi", "azw3"):
                odt = f"{caso}/{motor}.odt"
                convertir(destino, odt, "pandoc")
                casos.append((caso, motor, destino, odt))

    for caso in ("rtf", "tex", "txt", "mobi", "azw3", "repetido", "html"):
        (base / caso).mkdir()
        ext = caso if caso in ("rtf", "tex", "txt") else "html"
        fuente = f"{caso}/salida.{ext}"
        texto = REPETIDO if caso == "repetido" else _TEXTO[ext]
        (base / fuente).write_text(texto, encoding="utf-8", newline="\n")
        html, epub = f"{caso}/salida.html", f"{caso}/salida.epub"
        if ext in ("rtf", "tex"):
            convertir(fuente, html, "pandoc", "-s")
        if caso in ("rtf", "tex", "repetido", "html"):
            comparar(caso, html, "epub", "--no-default-epub-cover")
            if caso in ("rtf", "tex"):
                continue
        if caso in ("azw3", "mobi"):
            libro = f"{caso}/salida.{caso}"
            convertir(html, f"{caso}/base.epub", "ebook-convert")
            convertir(f"{caso}/base.epub", libro, "ebook-convert")
            convertir(libro, epub, "ebook-convert")
        elif ext == "html":
            epub = f"{caso}/ebook-convert.epub"
        else:
            convertir(fuente, epub, "ebook-convert")
        comparar(caso, epub, "docx")
    # Controles compartidos por rutas sin D9 de la matriz. CSV y XLSX
    # convergen en la misma hoja. El EPUB de Pandoc se genera desde Markdown.
    for caso, ext in (("xlsx", "csv"), ("odt", "rtf")):
        (base / caso).mkdir()
        (base / caso / f"salida.{ext}").write_text(_TEXTO[ext], encoding="utf-8", newline="\n")
        for o, d in ((ext, caso), (caso, "html")):
            pasos.append(["soffice", "--headless", "--norestore", "--convert-to", d,
                          "--outdir", caso, f"{caso}/salida.{o}"])
        comparar(caso, f"{caso}/salida.html", "epub", "--no-default-epub-cover")
    (base / "md").mkdir()
    (base / "md/salida.md").write_text(_TEXTO["md"], encoding="utf-8", newline="\n")
    convertir("md/salida.md", "md/salida.epub", "pandoc")
    comparar("md", "md/salida.epub", "docx")
    return pasos, casos


def metadatos(ruta):
    if ruta.suffix == ".html":
        autores = []

        class Autores(HTMLParser):
            def handle_starttag(self, tag, attrs):
                atributos = dict(attrs)
                if tag == "meta" and atributos.get("name") == "author":
                    autores.append(atributos.get("content"))

        meta = {}
        verificador._texto_origen(ruta, "html", meta)
        parser = Autores()
        parser.feed(ruta.read_text(encoding="utf-8"))
        parser.close()
        return dict(titulo=[meta["titulo"]] if meta["titulo"] else [], autor=autores)
    with ZipFile(ruta) as z:
        if ruta.suffix == ".epub":
            parte, = (n for n in z.namelist() if n.endswith(".opf"))
        else:
            parte = "docProps/core.xml" if ruta.suffix == ".docx" else "meta.xml"
        xml = ET.fromstring(z.read(parte))
        dc = "{http://purl.org/dc/elements/1.1/}"
        return {clave: [n.text for n in xml.iter(dc + campo)]
                for clave, campo in (("titulo", "title"), ("autor", "creator"))}


def medir(base, caso, motor, origen, destino):
    def normal(texto):
        return "".join(unicodedata.normalize("NFC", texto).split())

    entrada, salida = base / origen, base / destino
    ent = dict(firma=entrada.suffix[1:])
    sal = dict(firma=salida.suffix[1:])
    esperado = normal(verificador._texto_origen(entrada, ent["firma"]))
    obtenido = normal(verificador._texto_paquete(salida, sal["firma"]))
    verificador._cotejar_paquete(salida, entrada, sal, ent)
    reglas = verificador.punto4_pedido(sal, ent, {"destino": sal["firma"]})
    return dict(caso=caso, variante=motor, origen=origen, destino=destino,
                d9=[h["severidad"] for h in reglas if h["regla"] == "D9"],
                entrada=esperado, salida=obtenido, iguales=esperado == obtenido,
                meta_entrada=metadatos(entrada), meta_salida=metadatos(salida))


def ejecutar(imagen):
    identificador = subprocess.check_output(
        ["docker", "image", "inspect", "--format", "{{.Id}}", imagen],
        text=True, timeout=30).strip()
    with TemporaryDirectory() as carpeta:
        base = Path(carpeta).resolve()
        pasos, casos = preparar(base)
        # Un solo contenedor, sin shell y sin acceso a los documentos del usuario.
        programa = """import json, subprocess, sys
for argv in json.load(sys.stdin):
    subprocess.run(argv, check=True, stdout=subprocess.DEVNULL, timeout=90)
"""
        subprocess.run(["docker", "run", "--rm", "--init", "--network", "none", "-i",
                        "--mount", f"type=bind,source={base.as_posix()},target=/trabajo",
                        "-w", "/trabajo", "-e", "HOME=/tmp", "--entrypoint", "timeout",
                        identificador, "-k", "5", "240", "python3", "-c", programa],
                       input=json.dumps(pasos).encode(), timeout=260, check=True)
        return dict(imagen=identificador, pasos=pasos,
                    casos=[medir(base, *caso) for caso in casos])


def comprobar(casos):
    """Exigir texto íntegro en la alternativa, sin inferir fidelidad de estilos."""
    for fila in casos:
        if fila["variante"] != "ebook-convert":
            continue
        if not fila["entrada"] or not fila["iguales"] or fila["d9"]:
            raise ValueError(f"cambió el cuerpo de {fila['destino']}")
        if fila["caso"] == "repetido":
            if (fila["salida"] != "EdiciónAliciaEdiciónAliciasalidaUnknown"
                    or fila["meta_salida"] != dict(titulo=["Edición"], autor=["Alicia"])):
                raise ValueError(f"cambiaron las repeticiones o metadatos de {fila['destino']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--imagen", default="filex-c13")
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--comprobar", action="store_true",
                        help="exigir el texto y las repeticiones en la variante Calibre")
    args = parser.parse_args()
    if args.salida and args.salida.exists():
        parser.error("la salida ya existe")
    datos = ejecutar(args.imagen)
    informe = json.dumps(datos, ensure_ascii=False, indent=2)
    if args.salida:
        with args.salida.open("x", encoding="utf-8") as archivo:
            print(informe, file=archivo)
    else:
        print(informe)
    if args.comprobar:
        comprobar(datos["casos"])


if __name__ == "__main__":
    main()
