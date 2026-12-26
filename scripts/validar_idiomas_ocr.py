"""Páginas impresas para comprobar el OCR en cuatro idiomas y escrituras.

Con el Python de .venv-ocr, ejecute
    python scripts/validar_idiomas_ocr.py --preparar directorio_nuevo
Cada PNG tiene su referencia UTF-8 con el mismo nombre y extensión .txt.
Para medir con FileX y los modelos locales ya preparados, ejecute
    python scripts/validar_idiomas_ocr.py --medir directorio_nuevo --motor rapidocr
Cada lectura exige un perfil local y Ghostscript para el control. El JSON
incluye la huella y las tasas como fracciones. No publica las transcripciones.
"""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unicodedata

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bench.scripts.ocr_eval import lev
from filex import nucleo, ocr


TEXTOS = {
    "es": """Registro de préstamos
Biblioteca de San Martín
Fecha de emisión 28/09/2026
Atención de 08:30 a 17:45
Responsable María Núñez
Llegaron 36 libros de música.
Hay 12 diccionarios bilingües.
¿Quién recibió el último envío?
El señor Díaz firmó la guía.
Código de registro 405781""",
    "en": """Library loan records
Central District Library
Issue date 09/28/2026
Office hours 08:30 to 17:45
Librarian Emily Brooks
We received 36 music books.
There are 12 bilingual dictionaries.
Who received the last shipment?
Mr Jones signed the delivery slip.
Registration number 405781""",
    "zh-Hans": """图书馆借阅记录
市立图书馆服务中心
登记日期2026年9月28日
开放时间08:30至17:45
负责人陈晓东
本月收到36本音乐书。
另有12本双语词典。
谁签收了最后一批图书？
刘老师已经签字确认。
登记编号405781""",
    "zh-Hant": """圖書館借閱記錄
市立圖書館服務中心
登記日期2026年9月28日
開放時間08:30至17:45
負責人陳曉東
本月收到36本音樂書。
另有12本雙語詞典。
誰簽收了最後一批圖書？
劉老師已經簽字確認。
登記編號405781""",
}
FUENTES = {"es": "arial.ttf", "en": "arial.ttf",
           "zh-Hans": "msyh.ttc", "zh-Hant": "msjh.ttc"}


def dibujar(texto, ruta_fuente):
    from PIL import Image, ImageDraw, ImageFont

    fuente = ImageFont.truetype(str(ruta_fuente), 38, layout_engine=ImageFont.Layout.BASIC)
    # FreeType representa los caracteres ausentes con el glifo .notdef.
    ausente = bytes(fuente.getmask("\U0010ffff"))
    for caracter in sorted(set(texto)):
        if caracter.isspace():
            continue
        mascara = fuente.getmask(caracter)
        if not mascara.getbbox() or bytes(mascara) == ausente:
            raise ValueError(f"Falta el glifo U+{ord(caracter):04X} en {ruta_fuente}")
    pagina = Image.new("RGB", (840, 1100), "white")
    dibujo = ImageDraw.Draw(pagina)
    for indice, linea in enumerate(texto.splitlines()):
        origen = (62, 80 + indice * 98)
        x0, y0, x1, y1 = dibujo.textbbox(origen, linea, font=fuente)
        if x0 < 0 or y0 < 0 or x1 > pagina.width or y1 > pagina.height:
            raise ValueError(f"La línea {indice + 1} no cabe en la página")
        dibujo.text(origen, linea, font=fuente, fill="black")
    return pagina


def preparar(destino, fuentes):
    paginas = {idioma: dibujar(texto, fuentes[idioma]) for idioma, texto in TEXTOS.items()}
    destino.mkdir(parents=True, exist_ok=False)
    for idioma, pagina in paginas.items():
        pagina.save(destino / f"{idioma}.png")
        (destino / f"{idioma}.txt").write_text(TEXTOS[idioma], encoding="utf-8", newline="\n")


def evaluar(referencia, obtenido):
    """CER Unicode sensible a tildes, escritura, mayúsculas y puntuación."""
    # La normalización latina de ocr_eval eliminaría todos los ideogramas.
    ref, salida = (" ".join(unicodedata.normalize("NFC", s).split())
                   for s in (referencia, obtenido))
    if not ref:
        raise ValueError("La referencia está vacía")
    cifras, leidas = ("".join(c for c in s if c.isdecimal()) for s in (ref, salida))
    distancia = lev(ref, salida)
    errores = lev(cifras, leidas)
    return dict(metrica="unicode-nfc-espacios", chars_ref=len(ref), chars_salida=len(salida),
                distancia=distancia, cer=distancia / len(ref), digitos_ref=len(cifras),
                digitos_salida=len(leidas), errores_digitos=errores,
                cer_digitos=errores / len(cifras) if cifras else None)


def medir(base, motor, dispositivo, idiomas):
    resultados = {}
    with TemporaryDirectory(prefix="filex-idiomas-") as tmp:
        fx = nucleo.FileX(raices_lectura=[str(base.resolve())], raices_escritura=[tmp])
        for idioma in idiomas:
            entrada = base / f"{idioma}.png"
            salida = Path(tmp) / f"{idioma}.txt"
            try:
                referencia = entrada.with_suffix(".txt").read_text(encoding="utf-8")
                # reconocer aplica el cerrojo, la guardia y la admisión de CUDA.
                info = ocr.reconocer(fx, str(entrada.resolve()), str(salida), motor=motor,
                                     dispositivo=dispositivo, idioma=idioma, perfil_local=True)
                perfil = info["perfil_local"]
                datos = evaluar(referencia, salida.read_text(encoding="utf-8"))
                resultados[idioma] = dict(datos, huella_perfil=perfil["huella"])
            except Exception as exc:
                resultados[idioma] = {"error": type(exc).__name__}
    return resultados


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--preparar", type=Path, metavar="NUEVA_CARPETA")
    modo.add_argument("--medir", type=Path, metavar="MUESTRAS")
    parser.add_argument("--fuentes", type=Path,
                        default=Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts")
    parser.add_argument("--motor", choices=ocr.ENTORNOS, default="rapidocr")
    parser.add_argument("--dispositivo", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--idioma", choices=TEXTOS, action="append")
    args = parser.parse_args()
    if args.preparar:
        preparar(args.preparar, {k: args.fuentes / v for k, v in FUENTES.items()})
        return 0
    resultados = medir(args.medir, args.motor, args.dispositivo, args.idioma or TEXTOS)
    print(json.dumps(dict(motor=args.motor, dispositivo=args.dispositivo, resultados=resultados)))
    return int(any("error" in datos for datos in resultados.values()))


if __name__ == "__main__":
    sys.exit(main())
