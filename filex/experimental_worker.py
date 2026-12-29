"""Local OCR subprocess. Only consumes the private manifest prepared by FileX."""

import hashlib
import itertools
import json
import sys
import unicodedata
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / ".filex-cache"
HIST = CACHE / "validacion-historica"
sys.path.insert(0, str(HERE))
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
MAX_LINEAS = 24
MAX_GLIFOS = 160


class Inferencia:
    """Contar invocaciones reales. Hay etapas que omiten el modelo por falta de candidatos."""

    def __init__(self, dispositivo):
        if dispositivo not in ("cpu", "cuda"):
            raise ValueError("Dispositivo de inferencia no admitido")
        self.dispositivo = dispositivo
        self.llamadas = 0

    def confirmar(self, tensor):
        if tensor.device.type != self.dispositivo:
            raise ValueError("La salida del modelo está en otro dispositivo")
        self.llamadas += 1

    def guardar(self, etapa):
        if self.dispositivo == "cuda":
            Path(f"inferencias-{etapa}.json").write_text(str(self.llamadas), encoding="ascii")


def verificar(path, esperado):
    with path.open("rb") as archivo:
        if hashlib.file_digest(archivo, "sha256").hexdigest() != esperado:
            raise ValueError("El modelo local no coincide")
    return path


def gris(path):
    with Image.open(path) as image:
        if image.width * image.height > 40_000_000:
            raise ValueError("Página demasiado grande para el piloto")
        return np.asarray(image.convert("L"))


def trocr(equipo):
    sys.path.insert(0, str(CACHE / "ocr-chino/vlm/deps"))
    import torch
    from transformers import TrOCRProcessor, VisionEncoderDecoderModel

    torch.set_num_threads(4)
    ruta = CACHE / "r4-5149/cpu/tablecell-htr"
    verificar(
        ruta / "model.safetensors",
        "48625d788ccbd7af64b2af08d07027bf676d677fa819096874332a7a39a31bf4",
    )
    proc = TrOCRProcessor.from_pretrained(
        ruta, local_files_only=True, use_fast=False, trust_remote_code=False
    )
    net = (
        VisionEncoderDecoderModel.from_pretrained(
            ruta, local_files_only=True, use_safetensors=True, trust_remote_code=False
        )
        .eval()
        .to(equipo.dispositivo)
    )

    @torch.inference_mode()
    def leer(g):
        x = proc(
            images=Image.fromarray(g).convert("RGB"), return_tensors="pt"
        ).pixel_values
        seq = net.generate(
            pixel_values=x.to(equipo.dispositivo), max_length=64, num_beams=4,
            use_cache=True, do_sample=False
        )
        equipo.confirmar(seq)
        seq = seq.cpu()
        if int(seq[0, -1]) != net.config.eos_token_id:
            return ""
        return proc.batch_decode(
            seq, skip_special_tokens=True, clean_up_tokenization_spaces=False
        )[0].strip()

    return leer


def m7b(equipo):
    sys.path.insert(0, str(HIST / "r3/manuscritos/libs"))
    import torch
    from kraken.lib.vgsl import TorchVGSLModel

    torch.set_num_threads(1)
    path = verificar(
        HIST / "r12/m7b-01/M7b.mlmodel",
        "79eafb5303f308adced38a75a676eb0c0bd376028a98c4b7835a50274ee78789",
    )
    modelo = TorchVGSLModel.load_model(str(path))
    net = modelo.nn.eval().to(equipo.dispositivo)
    vocab = {v[0]: k for k, v in modelo.codec.c2l.items()}

    @torch.inference_mode()
    def leer(g):
        alto, ancho = g.shape
        w = int(ancho * 120 / alto)
        if not 1 <= w <= 6000:
            return ""
        src = Image.fromarray(g).resize((w, 120), Image.Resampling.LANCZOS)
        x = (
            1
            - torch.from_numpy(
                np.pad(np.array(src), ((0, 0), (16, 16)), constant_values=255)
            ).float()
            / 255
        )
        logits = net(x[None, None].to(equipo.dispositivo))[0].squeeze(2)
        equipo.confirmar(logits)
        if not torch.isfinite(logits).all():
            raise ValueError("CTC")
        ids = logits.argmax(1)[0].tolist()
        return unicodedata.normalize(
            "NFC", "".join(vocab[i] for i, _ in itertools.groupby(ids) if i).strip()
        )

    return leer


def regional(tareas, es_agn, equipo):
    from experimental_cpu import elegir, prioridad, unir
    from experimental_segmentar import lineas

    lector = None
    for t in tareas:
        g = gris(t["imagen"])
        filas = []
        restantes = MAX_LINEAS
        for r in t["cajas"]:
            x, y, u, v = r["bbox"]
            recorte = g[y:v, x:u]
            registro = dict(**r, propuesta=None, franjas=[])
            filas.append(registro)
            if min(recorte.shape) < 8 or recorte.size > 8_000_000:
                registro["motivo"] = "dimensiones_fuera_de_rango"
                continue
            zonas = lineas(recorte)["zonas"]
            nivel = (
                "candidata"
                if any(z["nivel"] == "candidata" for z in zonas)
                else "debil"
                if zonas
                else "sin_zona"
            )
            registro["nivel"] = nivel
            if len(zonas) > restantes:
                registro["motivo"] = "limite_de_franjas"
                continue
            for z in zonas:
                a, b, c, d = z["caja"]
                if lector is None:
                    lector = trocr(equipo) if es_agn else m7b(equipo)
                s = lector(recorte[b:d, a:c])
                registro["franjas"].append(
                    {
                        "bbox": [x + a, y + b, x + c, y + d],
                        "texto": s,
                        "nivel": z["nivel"],
                    }
                )
                restantes -= 1
            lectura = unir(z["texto"] for z in registro["franjas"])
            if es_agn:
                opciones = {
                    "rapid": r["original"],
                    "tess": r["contraste"],
                    "trocr_linea": lectura,
                }
                campo = r["campo"]
                base = r["original"].strip()
                if campo in ("numero", "asiento") and not (
                    base.isascii() and base.isdigit() and 2 <= len(base) <= 6
                ):
                    base = ""
                if campo == "edad" and not (
                    base.isascii() and base.isdigit() and 1 <= len(base) <= 3
                ):
                    base = ""
                propuesta, motivo = elegir(campo, base, opciones, len(zonas))
                puntos, avisos = prioridad(
                    campo, base, propuesta, opciones, nivel, bool(zonas), []
                )
                registro.update(
                    prioridad=puntos, avisos=avisos, propuesta=propuesta, motivo=motivo
                )
            else:
                valida = any(c.isalpha() for c in lectura) and nivel == "candidata"
                registro.update(
                    propuesta=lectura if valida else None,
                    motivo="lectura_m7b" if valida else "sin_letras_o_tinta_debil",
                )
        yield {
            "pagina": t["pagina"],
            "estado": "parcial"
            if any(r["motivo"] == "limite_de_franjas" for r in filas)
            else "ok",
            "motor": "TrOCR-tablecell" if es_agn else "Kraken-M7b",
            "lecturas": filas,
        }


def ejecutar(modo, equipo):
    tareas = json.loads(Path("tareas.json").read_bytes())
    if modo == "columnas":
        from experimental_vertical import preparar

        preparar(tareas, equipo)
        return
    if modo == "easy":
        from experimental_vertical import segunda

        segunda(tareas, equipo)
        return
    if modo == "experimental_chino_r6":
        from experimental_vertical import resolver

        resultados = resolver(tareas, equipo)
    else:
        resultados = regional(tareas, modo == "experimental_agn_cpu", equipo)
    Path("propuestas.json").write_text(
        json.dumps(list(resultados), ensure_ascii=False, allow_nan=False),
        encoding="utf8",
    )


if __name__ == "__main__":
    equipo = Inferencia(sys.argv[2])
    ejecutar(sys.argv[1], equipo)
    equipo.guardar(sys.argv[1])
