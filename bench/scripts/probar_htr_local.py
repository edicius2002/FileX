"""Piloto CPU para renglones latinos de confianza. Solo pesos TrOCR locales.

python -m bench.scripts.probar_htr_local modelo_local recortes salida.jsonl

El directorio contiene PNG o JPEG de una sola línea. Usar el mismo nombre
relativo para cada fila en las variantes de recorte y una salida privada
distinta por variante. Requiere Pillow, torch, transformers y safetensors
en un entorno de investigación independiente de FileX. Sin validación
automática de las lecturas. Conservar los casos truncados para revisión.
"""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path


def run(modelo, carpeta, salida):
    if not modelo.is_dir() or not carpeta.is_dir():
        raise ValueError("Se requieren directorios locales de modelo y recortes")
    modelo = modelo.resolve()
    archivos = sorted(p for p in carpeta.rglob("*")
                      if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not archivos:
        raise ValueError("Sin recortes locales")
    if salida.exists():
        raise FileExistsError(salida)
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch
    from PIL import Image
    from transformers import TrOCRProcessor, VisionEncoderDecoderModel

    lector = TrOCRProcessor.from_pretrained(str(modelo), local_files_only=True,
                                            trust_remote_code=False)
    red = VisionEncoderDecoderModel.from_pretrained(
        str(modelo), local_files_only=True, use_safetensors=True,
        trust_remote_code=False).to("cpu").eval()
    if red.config.decoder.model_type != "trocr":
        raise ValueError("Se requiere un decodificador TrOCR")
    tope = 128
    with salida.open("x", encoding="utf-8") as out, torch.inference_mode():
        for ruta in archivos:
            if not ruta.resolve().is_relative_to(carpeta.resolve()):
                raise ValueError("Recorte ajeno al directorio")
            datos = ruta.read_bytes()
            with Image.open(io.BytesIO(datos), formats=["JPEG", "PNG"]) as imagen:
                if imagen.width * imagen.height > 16_000_000 or getattr(imagen, "n_frames", 1) != 1:
                    raise ValueError("Se requiere un recorte individual de hasta 16 MP")
                tensor = lector(images=imagen.convert("RGB"), return_tensors="pt").pixel_values
            tokens = red.generate(tensor, max_new_tokens=tope, do_sample=False, num_beams=1)
            texto = lector.batch_decode(tokens, skip_special_tokens=True)[0]
            registro = {"id": ruta.relative_to(carpeta).as_posix(), "modelo": modelo.name,
                        "sha256": hashlib.sha256(datos).hexdigest(), "texto": texto,
                        "limite_alcanzado": tokens.shape[1] >= tope + 1,
                        "requiere_revision": True}
            print(json.dumps(registro, ensure_ascii=False), file=out, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modelo", type=Path)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("salida", type=Path)
    args = parser.parse_args()
    run(args.modelo, args.carpeta, args.salida)
