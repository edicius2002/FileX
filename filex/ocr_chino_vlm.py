"""Local GLM-OCR and TongGuOCR inference using the shared GLM architecture."""

import os
from pathlib import Path


_MODELOS = {"glm": "GLM-OCR", "tonggu": "TongGuOCR"}
_MAX_TOKENS = 4096


def cargar(motor, dispositivo):
    """Load once per worker. Keep the weights directory off the Python path."""
    if motor not in _MODELOS or dispositivo not in ("cpu", "cuda"):
        raise ValueError("motor o dispositivo OCR desconocido")
    raiz = os.environ.get("FILEX_MODELOS_CHINOS")
    base = Path(raiz).expanduser() if raiz else Path(__file__).resolve().parents[1] / ".filex-cache/ocr-chino"
    carpeta = (base / "vlm" / motor).resolve()
    if not carpeta.is_dir():
        raise FileNotFoundError("faltan los modelos OCR locales")

    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false")
    import torch
    import transformers
    from PIL import Image

    torch.set_num_threads(3)
    tipo = torch.bfloat16 if dispositivo == "cuda" else torch.float32
    lector = transformers.AutoProcessor.from_pretrained(
        carpeta, local_files_only=True, trust_remote_code=False)
    with torch.inference_mode():
        modelo = transformers.GlmOcrForConditionalGeneration.from_pretrained(
            carpeta, local_files_only=True, trust_remote_code=False, use_safetensors=True, dtype=tipo)
        modelo = modelo.to(dispositivo).eval()
    if modelo.device.type != dispositivo:
        raise RuntimeError("el modelo OCR no confirmó el dispositivo solicitado")

    def leer(ruta):
        with torch.inference_mode(), Image.open(ruta) as original:
            imagen = original.convert("RGB")
            imagen.thumbnail((1250, 1600))
            mensajes = [{"role": "user", "content": [
                {"type": "image", "image": imagen},
                {"type": "text", "text": "Text Recognition:"},
            ]}]
            entrada = lector.apply_chat_template(
                mensajes, tokenize=True, add_generation_prompt=True,
                return_dict=True, return_tensors="pt").to(modelo.device)
            entrada["pixel_values"] = entrada["pixel_values"].to(tipo)
            salida = modelo.generate(**entrada, max_new_tokens=_MAX_TOKENS, do_sample=False)
            tokens = salida[0, entrada["input_ids"].shape[1]:].tolist()
            if len(tokens) >= _MAX_TOKENS:
                raise ValueError("el modelo OCR alcanzó el límite de generación")
            texto = lector.decode(tokens, skip_special_tokens=True)
            if not texto.strip():
                raise ValueError("el modelo OCR no devolvió texto")
            return texto

    return leer, dict(modelo=_MODELOS[motor], proveedor=modelo.device.type,
                      version=transformers.__version__, idioma="multilingüe")
