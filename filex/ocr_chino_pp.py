"""Read vertical Chinese with local ONNX models in the RapidOCR worker."""

import hashlib
import os
from pathlib import Path
import re


# Tested weights from RapidOCR 3.9.2, default_models.yaml.
_SHA = {
    "ch_PP-OCRv5_det_mobile.onnx": "4d97c44a20d30a81aad087d6a396b08f786c4635742afc391f6621f5c6ae78ae",
    "ch_PP-OCRv5_rec_mobile.onnx": "5825fc7ebf84ae7a412be049820b4d86d77620f204a041697b0494669b1742c5",
    "ch_PP-OCRv5_rec_server.onnx": "e09385400eaaaef34ceff54aeb7c4f0f1fe014c27fa8b9905d4709b65746562a",
    "PP-OCRv6_det_small.onnx": "090f04abcd9d9a7498bc4ebf677e4cb9bdce1fe4197ddb7e529f1ef44e1ff94f",
    "PP-OCRv6_rec_small.onnx": "6f327246b50388f3c176ae304bd95767ea6dc0c9ae92153ef8cbe210b3c14884",
    "ch_ppocr_mobile_v2.0_cls_mobile.onnx": "e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c",
}
_MODELOS = {
    "v6": ("small", "small", "PP-OCRv6 small + R6"),
    "v6-server": ("small", "server", "PP-OCRv6 small + R6 / PP-OCRv5 server"),
    "v5-mobile": ("mobile", "mobile", "PP-OCRv5 mobile"),
}


def _verificar(ruta):
    with ruta.open("rb") as archivo:
        if hashlib.file_digest(archivo, "sha256").hexdigest() != _SHA[ruta.name]:
            raise ValueError(f"Peso OCR inesperado: {ruta.name}")
    return str(ruta)


def pesos(motor):
    det, rec, _ = _MODELOS[motor]
    nombres = {"cls": "ch_ppocr_mobile_v2.0_cls_mobile.onnx"}
    for etapa, tipo in (("det", det), ("rec", rec)):
        prefijo = "PP-OCRv6" if tipo == "small" else "ch_PP-OCRv5"
        nombres[etapa] = f"{prefijo}_{etapa}_{tipo}.onnx"
    return nombres


def _evidencia(resultado, motor):
    """Keep original arrays together, including any missing confidence values."""
    from importlib.metadata import version
    from runpy import run_path

    import cv2

    lineas = list(resultado.txts or ())
    if any("\n" in s for s in lineas):
        raise ValueError("Expected one literal per box")
    cajas = resultado.boxes.tolist() if resultado.boxes is not None else []
    scores = resultado.scores
    if scores is not None:
        scores = [None if v is None else float(v) for v in scores]
    rejilla = None
    if resultado.img is not None and lineas:
        gray = cv2.cvtColor(resultado.img, cv2.COLOR_BGR2GRAY)
        # Bound the connected-component analysis on large scans.
        h, w = gray.shape
        if max(h, w) > 1600:
            scale = 1600 / max(h, w)
            gray = cv2.resize(gray, (max(1, round(w * scale)), max(1, round(h * scale))),
                              interpolation=cv2.INTER_AREA)
        inspector = run_path(str(Path(__file__).with_name("rejilla_chino.py")))["inspect_grid"]
        rejilla = inspector(gray)
    return dict(text="\n".join(lineas), lines=len(lineas), boxes=cajas, scores=scores,
                grid=rejilla, rapidocr=version("rapidocr"), opencv=cv2.__version__,
                weights_sha256={k: _SHA[v] for k, v in pesos(motor).items()})


def vertical(textos, cajas):
    """Read boxes with overlapping vertical extents as a right-to-left band.

    Wide Han-only headings follow the same direction. Preserve digit order.
    """
    filas = []
    for texto, caja in zip(textos, cajas, strict=True):
        xs, ys = zip(*caja)
        ancho, alto = max(xs) - min(xs), max(ys) - min(ys)
        if ancho > 1.5 * alto and re.fullmatch(r"[\u3400-\u9fff]+", texto):
            texto = texto[::-1]
        filas.append((min(ys), max(ys), -(min(xs) + max(xs)), texto))
    franjas = []
    limite = -1
    for arriba, abajo, x, texto in sorted(filas):
        if not franjas or arriba > limite:
            franjas.append([])
        franjas[-1].append((x, arriba, texto))
        limite = max(limite, abajo)
    return "\n".join(texto for franja in franjas for _, _, texto in sorted(franja))


def _crear_lector(motor, dispositivo):
    """Validate all three sessions before accepting pages."""
    if motor not in _MODELOS or dispositivo not in ("cpu", "cuda"):
        raise ValueError("Motor o dispositivo de OCR chino no admitido")
    import onnxruntime as ort
    import rapidocr
    from rapidocr import ModelType, OCRVersion, RapidOCR

    base = Path(rapidocr.__file__).parent / "models"
    cache = Path(__file__).resolve().parents[1] / ".filex-cache" / "ocr-chino"
    modelos = Path(os.environ.get("FILEX_MODELOS_CHINOS") or cache) / "ppv5" / "models"
    det, rec, modelo = _MODELOS[motor]
    cuda = dispositivo == "cuda"
    params = {
        "Global.log_level": "error",
        "Global.model_root_dir": str(modelos),
        "EngineConfig.onnxruntime.intra_op_num_threads": 2,
        "EngineConfig.onnxruntime.inter_op_num_threads": 1,
        "EngineConfig.onnxruntime.use_cuda": cuda,
        "EngineConfig.onnxruntime.cuda_ep_cfg.device_id": 0,
        "Cls.model_path": _verificar(base / pesos(motor)["cls"]),
    }
    for etapa, tipo in (("Det", det), ("Rec", rec)):
        v6 = tipo == "small"
        nombre = pesos(motor)[etapa.lower()]
        params[f"{etapa}.model_path"] = _verificar((base if v6 else modelos) / nombre)
        params[f"{etapa}.ocr_version"] = OCRVersion("PP-OCRv6" if v6 else "PP-OCRv5")
        params[f"{etapa}.model_type"] = ModelType(tipo)
    if det == "small":
        # R6 was measured with the v6 detector only.
        params.update({"Det.mean": [0.485, 0.456, 0.406], "Det.std": [0.229, 0.224, 0.225],
                       "Det.thresh": 0.2, "Det.box_thresh": 0.45,
                       "Det.unclip_ratio": 1.4, "Det.max_candidates": 3000})
    if cuda:
        ort.preload_dlls(directory="")
    lector = RapidOCR(params=params)
    proveedor = "CUDAExecutionProvider" if cuda else "CPUExecutionProvider"
    providers = {}
    for etapa in ("det", "cls", "rec"):
        sesion = getattr(lector, "text_" + etapa).session.session
        providers[etapa] = sesion.get_providers()
        if providers[etapa][:1] != [proveedor]:
            raise RuntimeError("ONNX Runtime no activó el proveedor solicitado")
        sesion.disable_fallback()

    return lector, dict(modelo=modelo, version=ort.__version__, proveedor=proveedor,
                        providers=providers, idioma="multilingüe")


def cargar(motor, dispositivo):
    lector, meta = _crear_lector(motor, dispositivo)

    def leer(ruta, *, evidencia=False):
        resultado = lector(ruta)
        if evidencia:
            return _evidencia(resultado, motor)
        if not resultado or not resultado.txts:
            return ""
        return vertical(resultado.txts, resultado.boxes.tolist())

    return leer, meta
