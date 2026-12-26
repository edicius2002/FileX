"""Instala pesos adicionales en los entornos OCR locales ya preparados."""

import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile


_TESS = "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/"
_EASY = "https://github.com/JaidedAI/EasyOCR/releases/download/"
TESSERACT = {
    "chi_sim.traineddata": (_TESS + "chi_sim.traineddata",
                            "a5fcb6f0db1e1d6d8522f39db4e848f05984669172e584e8d76b6b3141e1f730"),
    "chi_tra.traineddata": (_TESS + "chi_tra.traineddata",
                            "529c5b5797d64b126065cd55f2bb4c7fd7b15790798091b1ff259941a829330b"),
}
EASYOCR = {
    "english_g2.pth": (_EASY + "v1.3/english_g2.zip",
                       "e2272681d9d67a04e2dff396b6e95077bc19001f8f6d3593c307b9852e1c29e8"),
    "zh_sim_g2.pth": (_EASY + "v1.3/zh_sim_g2.zip",
                      "cb678fdef09d651e7763ca551ad790dc89f0b2e3d2a640484330e338fb574c7a"),
    "chinese.pth": (_EASY + "pre-v1.1.6/chinese.zip",
                    "19ecc60f4e079eb2cd7f25f3513fc996cf80819fc1f1d0aee24c58402cc4776d"),
}


def comprobar(ruta, esperado):
    with ruta.open("rb") as archivo:
        if hashlib.file_digest(archivo, "sha256").hexdigest() != esperado:
            raise ValueError(f"Peso inesperado en {ruta}. No se reemplazará.")


def instalar(destinos, modelos, origen=None):
    for destino in destinos:
        if not destino.is_dir():
            raise FileNotFoundError(f"Prepara antes el entorno OCR de {destino}")
    with tempfile.TemporaryDirectory() as temporal:
        for nombre, (url, esperado) in modelos.items():
            fuente = origen / nombre if origen else Path(temporal) / nombre
            for destino in destinos:
                ruta = destino / nombre
                if ruta.exists():
                    comprobar(ruta, esperado)
                    continue
                if not origen and not fuente.exists():
                    descarga = Path(temporal) / url.rsplit("/", 1)[1]
                    with urlopen(url, timeout=90) as datos, descarga.open("xb") as archivo:
                        shutil.copyfileobj(datos, archivo)
                    if descarga.suffix == ".zip":
                        with ZipFile(descarga) as zip_, zip_.open(nombre) as datos, fuente.open("xb") as archivo:
                            shutil.copyfileobj(datos, archivo)
                # Publicar el peso completo y verificado sin sobrescribir archivos locales.
                with tempfile.TemporaryDirectory(dir=destino) as privado:
                    copia = Path(privado) / nombre
                    shutil.copyfile(fuente, copia)
                    comprobar(copia, esperado)
                    ruta.hardlink_to(copia)
                print(f"Instalado {ruta}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--origen", type=Path, help="Directorio local de pesos descomprimidos. Sin acceso a red.")
    p.add_argument("--easyocr", action="store_true", help="Incluir EasyOCR en CPU")
    p.add_argument("--easyocr-gpu", action="store_true", help="Incluir EasyOCR en CUDA")
    args = p.parse_args()
    raiz = Path(__file__).resolve().parents[1]
    instalar([raiz / ".venv-ocr-tess/tessdata"], TESSERACT, args.origen)
    carpetas = [raiz / entorno / "easyocr-cache/model" for entorno, usar in (
        (".venv-ocr-easy", args.easyocr), (".venv-ocr-easy-gpu", args.easyocr_gpu)) if usar]
    if carpetas:
        instalar(carpetas, EASYOCR, args.origen)


if __name__ == "__main__":
    main()
