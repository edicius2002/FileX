"""Create a private offline review of one verified source page. No OCR."""

import argparse
import hashlib
import json
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from filex import manuscritos, ocr_historico, ocr_pdf


def _digest(ruta):
    with ruta.open("rb") as entrada:
        return hashlib.file_digest(entrada, "sha256").hexdigest()


def _avisos(region, ruta):
    diagnostico = region["diagnostico"]
    avisos = list(dict.fromkeys([*region.get("alertas", []), *diagnostico["alertas"]]))
    if not ruta:
        avisos.append("Recorte fuera de l?mites. Consultar la p?gina original.")
    if not avisos and diagnostico.get("requiere_revision"):
        avisos.append("Revisi?n solicitada")
    return avisos


def _tarjeta(region, ruta, avisos, indice, siguiente):
    etiquetas = [region.get("campo") or region["tipo"], region["id"]]
    for clave in ("fila", "columna"):
        if region[clave] is not None:
            etiquetas.append(f"{clave} {region[clave]}")
    detalles = []
    for lectura in region["lecturas"]:
        nombre = f'{lectura["motor"]} ? {lectura["variante"]} ? {lectura["estado"]}'
        texto = escape(lectura["texto"]) or "<em>Sin texto</em>"
        detalles.append(f'<dt>{escape(nombre)}</dt><dd>{texto}</dd>')
    imagen = (f'<a href="{ruta}"><img loading="lazy" alt="Ampliar recorte" src="{ruta}"></a>'
              if ruta else "")
    aviso = "".join(f"<li>{escape(a)}</li>" for a in avisos)
    aviso = f'<ul>{aviso}</ul>' if aviso else ""
    enlace = f'<a href="#r{siguiente}">Siguiente alerta</a>' if siguiente else ""
    return (f'<article id="r{indice}" class="{"alerta" if avisos else "normal"}" tabindex="-1">'
            f'<h2>{escape(" ? ".join(etiquetas))}</h2>{aviso}{imagen}'
            f'<dl>{"".join(detalles)}</dl><nav><a href="#inicio">Volver al inicio</a>'
            f'{enlace}</nav></article>')


def _indice(numero, alertas, campos):
    # Los enlaces usan ?ndices de la p?gina, nunca identificadores procedentes del OCR.
    pendientes = [i for i, _, _, avisos in campos if avisos]
    tarjetas = []
    proxima = iter(pendientes)
    siguiente = next(proxima, None)
    for i, region, ruta, avisos in campos:
        if i == siguiente:
            siguiente = next(proxima, None)
        tarjetas.append(_tarjeta(region, ruta, avisos, i, siguiente))
    estado = f"{len(campos)} regiones ? {len(pendientes)} con avisos"
    avisos = " ? ".join(escape(a) for a in alertas)
    avisos = f"<p><strong>Avisos de p?gina</strong> ? {avisos}</p>" if avisos else ""
    filtro = ""
    if pendientes:
        filtro = ('<input type="checkbox" id="filtrar">'
                  '<label for="filtrar">Solo regiones con avisos</label>'
                  f'<a href="#r{pendientes[0]}">Primera alerta</a>')
    if not campos:
        tarjetas.append("<p>Esta p?gina no contiene regiones para mostrar.</p>")
    return """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FileX ? Revisi?n de regiones</title>
<style>
body{font:16px/1.55 system-ui;background:#f2f5f4;color:#172927;margin:2rem auto;width:min(94%,68rem)}
h1{font-size:1.55rem}h2{font-size:1.1rem;margin:0 0 .6rem}
article{background:white;margin:1rem 0;border-left:5px solid #147461;padding:1rem 4%;overflow-wrap:anywhere}
article.alerta{border-color:#ba6018}article:target{outline:2px solid #125367}
ul{color:#723a0c;background:#fff2db;padding:.6rem 2rem}
img{max-width:100%;max-height:32rem}a{color:#075467;text-underline-offset:.17rem}
nav{display:flex;justify-content:space-between;flex-wrap:wrap;gap:.6rem}
dt{font-weight:600;color:#245553}dd{margin:0 0 .8rem;white-space:pre-wrap}
label{display:inline-block;margin-right:1.5rem;padding:.4rem;cursor:pointer}
input{width:1.1rem;height:1.1rem;vertical-align:middle}
#filtrar:checked ~ section .normal{display:none}
@media(min-width:48rem){dl{display:grid;grid-template-columns:33% 1fr;column-gap:1rem}}
</style></head>""" + (
        f'<body><main id="inicio"><h1>Revisi?n privada ? p?gina {numero}</h1>'
        f'<strong>{estado}</strong>{avisos}'
        '<p>Verificar con el original. Las firmas son zonas propuestas. '
        'Los recortes muestran el giro sugerido sin margen adicional. '
        'Selecciona una imagen para ampliarla.</p>'
        f'{filtro}<section aria-label="Regiones">{"".join(tarjetas)}</section></main></body></html>'
    )


def crear(original, evidencia, salida, numero):
    import cv2
    import numpy as np

    if evidencia.stat().st_size > ocr_historico.MAX_JSON:
        raise ValueError("Evidencia demasiado grande")
    doc = json.loads(evidencia.read_bytes())
    ocr_historico.render(doc)
    if _digest(original) != doc["source_sha256"]:
        raise ValueError("El original no coincide con la evidencia")
    pagina = next((p for p in doc["pages"] if p["pdf_page"] == numero), None)
    if not pagina or "regiones" not in pagina:
        raise ValueError("La página solicitada no tiene evidencia visual")
    with TemporaryDirectory() as tmp:
        fuente = original
        if doc["dpi"] is not None:
            hoja, = ocr_pdf.preparar(original, Path(tmp), timeout=120, ppp=doc["dpi"],
                                       limites=(numero, numero), forzar_ocr=True, color=True)
            fuente = hoja.imagen
        if _digest(fuente) != pagina["image_sha256"]:
            raise ValueError("El raster no coincide con la lectura. Revisar Ghostscript y resolución")
        imagen = cv2.imdecode(np.fromfile(fuente, dtype=np.uint8),
                              cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    if imagen is None or list(imagen.shape[1::-1]) != pagina["dimensiones"]:
        raise ValueError("Geometría de imagen inconsistente")
    salida.mkdir()
    tarjetas = []
    for i, region in enumerate(pagina["regiones"], 1):
        if region["tipo"] == "retrato":
            continue
        carpeta = "renglones" if region["tipo"] == "renglon" else "campos"
        ruta = f"{carpeta}/p{numero:04d}-{i:04d}.png"
        try:
            recorte, _ = manuscritos.recortar(imagen, region)
        except ValueError:
            ruta = None
        else:
            (salida / carpeta).mkdir(exist_ok=True)
            ok, datos = cv2.imencode(".png", recorte)
            if not ok:
                raise ValueError("No se pudo codificar un campo")
            with (salida / ruta).open("xb") as archivo:
                archivo.write(datos.tobytes())
        tarjetas.append((i, region, ruta, _avisos(region, ruta)))
    with (salida / "index.html").open("x", encoding="utf-8") as indice:
        indice.write(_indice(numero, pagina.get("alertas", []), tarjetas))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("evidencia", type=Path)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--pagina", type=int, default=1)
    args = parser.parse_args()
    crear(args.original, args.evidencia, args.salida, args.pagina)
