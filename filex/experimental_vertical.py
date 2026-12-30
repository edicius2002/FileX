"""Bounded R6 replay for new vertical OCR boxes in original image coordinates."""

import ctypes
import itertools
import json
import math
import os
from ctypes import c_char_p, c_int, c_void_p
from pathlib import Path

import cv2
import numpy as np
from experimental_chino import alinear, barras, decidir, funcion
from experimental_worker import CACHE, MAX_GLIFOS, gris, verificar
from PIL import Image

P = CACHE / "r4-5149/chino/modelos"


def isolate(im, n):
    # Eje de lectura en filas. Suprimir huecos largos solo en la métrica de altura.
    h, w = im.shape
    if not 1 <= n <= h:
        raise ValueError("longitud")
    _, bw = cv2.threshold(im, 0, 1, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    ink = bw[:, w // 10 : w - w // 10].sum(axis=1).astype(float)
    active = np.where(ink > max(1, w * 0.04))[0]
    if len(active) < n:
        active = np.arange(h)
    z = np.ones(h)
    for a, b in itertools.pairwise(active):
        if b - a > max(7, 0.36 * min(w, h / n)):
            z[a + 1 : b] = 3 / (b - a)
    z[: active[0]] = 0
    z[active[-1] + 1 :] = 0
    d = np.r_[0, z.cumsum()]
    pitch = d[-1] / n
    cost = np.r_[0, np.minimum(ink[:-1], ink[1:]) / max(1, w * 0.24), 0]
    states = [np.array([0])]
    paths = []
    acc = np.zeros(1)
    for i in range(1, n + 1):
        cand = (
            np.where(
                (abs(d - pitch * i) <= pitch * 1.65)
                & (np.arange(h + 1) >= i)
                & (np.arange(h + 1) <= h - n + i)
            )[0]
            if i < n
            else np.array([h])
        )
        sizes = (d[cand, None] - d[states[-1]]) / pitch
        scores = (
            acc[None, :] + (sizes - 1) ** 2 * 3.8 + np.where(sizes < 0.32, np.inf, 0)
        )
        arg = scores.argmin(axis=1)
        acc = (
            scores[np.arange(len(arg)), arg]
            + cost[cand]
            + 0.07 * (d[cand] / pitch - i) ** 2
        )
        paths.append(arg)
        states.append(cand)
    if not np.isfinite(acc[0]):
        raise ValueError("sin ruta")
    cuts = [h]
    j = 0
    for state, path in zip(states[:-1][::-1], paths[::-1]):
        j = path[j]
        cuts.append(int(state[j]))
    cuts.reverse()
    # For regular print, large internal gaps can shift the compressed layout
    # into the next character. Prefer equal spacing only at ink-free cuts.
    if any(cost[k] > 0.2 for k in cuts):
        uniformes = [round(i * h / n) for i in range(n + 1)]
        if all(cost[k] == 0 for k in uniformes):
            cuts = uniformes
    for i, (a, b) in enumerate(itertools.pairwise(cuts)):
        f = []
        yy, xx = np.where(bw[a:b] > 0)
        if len(xx):
            # Eliminar motas aisladas en los márgenes.
            valid = (np.bincount(xx, minlength=w)[xx] >= 2) & (
                ink[yy + a] >= max(1, w * 0.035)
            )
            if valid.any():
                xx, yy = xx[valid], yy[valid]
            x0, x1 = max(0, int(xx.min()) - 1), min(w, int(xx.max()) + 2)
            y0, y1 = max(a, a + int(yy.min()) - 1), min(b, a + int(yy.max()) + 2)
        else:
            x0, x1, y0, y1 = 0, w, a, b
            f.append("sin_tinta")
        if max(cost[a], cost[b]) > 0.2:
            f.append("corte_con_tinta")
        if not 0.58 <= (d[b] - d[a]) / pitch <= 1.45:
            f.append("paso_atipico")
        if (x1 - x0) > 1.55 * pitch:
            f.append("ancho_excesivo")
        if not 0.32 < w / pitch < 2.2:
            f.append("proporcion_columna")
        yield [x0, y0, x1, y1], [a, b], round(pitch, 3), f


def rasgos(im):
    # Rectángulo de tinta escalado. Buscar en el lado izquierdo dos barras inferiores.
    _, mask = cv2.threshold(im, 0, 1, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    x, y, w, h = cv2.boundingRect(mask)
    if min(w, h) < 7 or not 0.5 < w / h < 1.65:
        return "sin_medida", [], None
    m = (
        cv2.resize(
            mask[y : y + h, x : x + w].astype(np.float32),
            (48, 48),
            interpolation=cv2.INTER_AREA,
        )
        > 0.5
    )
    band = m[:, 3:21]
    proj = band.sum(axis=1)
    # Dos máximos en zonas predefinidas, sin ajustar a predicciones OCR.
    a, b = int(np.argmax(proj[15:29]) + 15), int(np.argmax(proj[31:45]) + 31)
    bands = [int(max(proj[:15])), int(proj[a]), int(proj[b])]
    if min(bands) < 10 or b - a < 8:
        return "barras_inciertas", bands, None
    # Continuidad vertical en la región interior, tolerancia lateral de un píxel.
    roi = band[a + 2 : b - 1, 1:-1].astype(np.uint8)
    _n, _labels, stats, _cent = cv2.connectedComponentsWithStats(roi, 8)
    spans = max([int(entry[3]) for entry in stats[1:]] + [0])
    score = round(spans / len(roi), 3)
    flag = "puente" if score == 1 else ("separacion" if score < 0.5 else "intermedio")
    return flag, bands, score


def pad(im):
    h, w = im.shape
    s = max(h, w)
    m = max(2, round(0.08 * s))
    a = np.full((s + 2 * m, s + 2 * m), 255, np.uint8)
    i = m + (s - h) // 2
    j = m + (s - w) // 2
    a[i : i + h, j : j + w] = im
    return a


def tesseract():
    LIB = Path("C:/Program Files/Tesseract-OCR")
    DIR = CACHE / "ocr-chino/tess/best"
    verificar(
        LIB / "libtesseract-5.dll",
        "7b291a1570cda3f4a218a844bb08ac6eaa94392a459d857da9c685e01e0211ab",
    )
    verificar(
        DIR / "chi_tra.traineddata",
        "1aa60488574cafa69486d919284f079ca9b68fcc7f6ad8dc1ff1b318dfd97028",
    )
    with os.add_dll_directory(str(LIB)):
        dll = ctypes.CDLL(str(LIB / "libtesseract-5.dll"))

    def api(name, out, *args):
        fn = getattr(dll, "Tess" + name)
        fn.argtypes = args
        fn.restype = out
        return fn

    create = api("BaseAPICreate", c_void_p)
    init = api("BaseAPIInit3", c_int, c_void_p, c_char_p, c_char_p)
    setmode = api("BaseAPISetPageSegMode", None, c_void_p, c_int)
    setimage = api(
        "BaseAPISetImage", None, c_void_p, c_void_p, c_int, c_int, c_int, c_int
    )
    dpi = api("BaseAPISetSourceResolution", None, c_void_p, c_int)
    get = api("BaseAPIGetUTF8Text", c_void_p, c_void_p)
    free = api("DeleteText", None, c_void_p)
    delete = api("BaseAPIDelete", None, c_void_p)
    clear = api("BaseAPIClearAdaptiveClassifier", None, c_void_p)

    def model(lang):
        obj = create()
        if not obj or init(obj, str(DIR).encode(), lang.encode()) != 0:
            raise ValueError("Tesseract")
        return obj

    def predict(obj, img, psm):
        img = np.ascontiguousarray(img)
        h, w = img.shape
        clear(obj)
        setmode(obj, psm)
        setimage(obj, img.ctypes.data, w, h, 1, w)
        dpi(obj, 240)
        ptr = get(obj)
        if not ptr:
            return None
        try:
            return ctypes.string_at(ptr).decode("utf8")
        finally:
            free(ptr)

    horizontal = model("chi_tra")
    return (lambda img: (predict(horizontal, img, 10) or "").strip()), lambda: delete(
        horizontal
    )


def onnx(equipo, ndl=False):
    import onnxruntime as ort

    if ndl:
        import yaml

        path = verificar(
            P / "ndl/parseq-ndl-24x256-30-tiny-499epoch-261124.onnx",
            "063ec5b3201bce79d56c3ad73b5726cf76ec6a82f42e11a89466ae683755296c",
        )
        meta = verificar(
            P / "ndl/NDLmoji.yaml",
            "f6ad5a2de444b495155866af811cf1a98309dcae3225db802767ea531a2dc529",
        )
        v = [""] + list(yaml.safe_load(meta.read_bytes())["model"]["charset_train"])
    else:
        path = verificar(
            P / "hanzi/model.onnx",
            "78367b92ea954129eac2153aa6f0ace6a32b087b45456d322658135c057f0aca",
        )
        meta = verificar(
            P / "hanzi/metadata.json",
            "684d5c955ac556a8f32737215e4f9d0e12dee6f5a8d8d28c721b1e00c620a61d",
        )
        v = json.loads(meta.read_bytes())["vocab"]
    opt = ort.SessionOptions()
    opt.log_severity_level = 3
    opt.intra_op_num_threads = 2
    opt.inter_op_num_threads = 1
    proveedor = "CPUExecutionProvider"
    if equipo.dispositivo == "cuda":
        ort.preload_dlls(directory="")
        proveedor = "CUDAExecutionProvider"
    net = ort.InferenceSession(str(path), sess_options=opt, providers=[proveedor])
    if net.get_providers()[:1] != [proveedor]:
        raise ValueError("ONNX Runtime no activó el proveedor solicitado")
    net.disable_fallback()
    (inp,) = net.get_inputs()

    def inferir(im):
        if ndl:
            rgb = cv2.cvtColor(
                cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE), cv2.COLOR_GRAY2RGB
            )
            x = (
                cv2.resize(rgb, tuple(inp.shape[-2:][::-1]))
                .astype(np.float32)
                .transpose(2, 0, 1)
                / 127.5
                - 1
            )
        else:
            h, w = im.shape
            ancho = min(320, math.ceil(48 * w / h))
            rgb = (
                Image.fromarray(im)
                .convert("RGB")
                .resize((ancho, 48), Image.Resampling.BILINEAR)
            )
            x = np.zeros((3, 48, 320), np.float32)
            x[:, :, :ancho] = (
                np.asarray(rgb, dtype=np.float32).transpose(2, 0, 1) / 127.5 - 1
            )
        y = net.run(None, {inp.name: np.ascontiguousarray(x[None])})[0][0]
        equipo.llamadas += 1
        if y.shape[-1] != len(v):
            raise ValueError("Vocabulario")
        ids = y.argmax(1).tolist()
        if ndl:
            return "".join(v[i] for i in ids[: ids.index(0) if 0 in ids else None])
        return "".join(
            v[i] for j, i in enumerate(ids) if i and (not j or i != ids[j - 1])
        )

    return inferir


def preparar(tareas, equipo):
    ndl = onnx(equipo, ndl=True)
    tess, cerrar = tesseract()
    try:
        for t in tareas:
            g = gris(t["imagen"])
            tiles = []
            columnas = []
            omitidas = 0
            for caja in sorted(t["cajas"], key=lambda b: "式" not in b["original"]):
                s = caja["original"]
                px, py = zip(*caja["poligono"], strict=True)
                x, y, u, v = (
                    int(min(px)),
                    int(min(py)),
                    math.ceil(max(px)),
                    math.ceil(max(py)),
                )
                im = g[y:v, x:u]
                h, w = im.shape
                if (
                    not 2 <= len(s) <= 30
                    or h < 1.5 * w
                    or w < 8
                    or h > 4096
                    or w > 512
                    or not 0.38 <= h / len(s) / w <= 2.3
                    or any(c.isspace() for c in s)
                    or len(tiles) + len(s) > MAX_GLIFOS
                ):
                    omitidas += 1
                    continue
                try:
                    partes = list(isolate(im, len(s)))
                except ValueError:
                    omitidas += 1
                    continue
                filas = []
                for i, (box, _, _, alertas) in enumerate(partes):
                    a, b, c, d = box
                    crop = im[b:d, a:c]
                    padded = pad(crop)
                    tiles.append(
                        cv2.resize(padded, (64, 64), interpolation=cv2.INTER_CUBIC)
                    )
                    foco = "式" in s[max(0, i - 1) : i + 2]
                    filas.append(
                        {
                            "origen": s[i],
                            "bbox": [x + a, y + b, x + c, y + d],
                            "centro": (b + d) / 2,
                            "estable": not alertas
                            and 0.81 <= (d - b) / (c - a) <= 1.08,
                            "alertas": alertas,
                            "Tess_car": tess(padded),
                            "trazo": rasgos(crop)[0] if foco else "",
                            "votos": barras(crop) if foco else 0,
                            "hanzi": "",
                            "base": "",
                        }
                    )
                columnas.append(
                    {
                        "indice": caja["indice"],
                        "filas": filas,
                        "ndl": ndl(im),
                        "ancho": w,
                    }
                )
            np.save(
                f"tiles-{t['pagina']}.npy",
                np.asarray(tiles, dtype=np.uint8),
                allow_pickle=False,
            )
            Path(f"cajas-{t['pagina']}.json").write_text(
                json.dumps({"columnas": columnas, "omitidas": omitidas}),
                encoding="utf8",
            )
    finally:
        cerrar()


def easy(equipo):
    import torch
    from easyocr.config import recognition_models
    from easyocr.model.model import Model

    torch.set_num_threads(2)
    path = verificar(
        CACHE.parent / ".venv-ocr-easy-gpu/easyocr-cache/model/chinese.pth",
        "19ecc60f4e079eb2cd7f25f3513fc996cf80819fc1f1d0aee24c58402cc4776d",
    )
    vocab = [""] + list(recognition_models["gen1"]["zh_tra_g1"]["characters"])
    net = Model(1, 512, 512, len(vocab))
    weights = torch.load(path, map_location="cpu", weights_only=True)
    net.load_state_dict({k.removeprefix("module."): v for k, v in weights.items()})
    net.eval().to(equipo.dispositivo)

    @torch.inference_mode()
    def inferir(tiles):
        x = torch.as_tensor(tiles).float().unsqueeze(1) / 127.5 - 1
        logits = net(x.to(equipo.dispositivo), None)
        equipo.confirmar(logits)
        ids = logits.argmax(-1).tolist()
        return [
            "".join(
                vocab[i] for j, i in enumerate(row) if i and (not j or row[j - 1] != i)
            )
            for row in ids
        ]

    return inferir


def evaluar(col, imagen, leer):
    filas = dict(enumerate(col["filas"]))
    s = "".join(r["origen"] for r in filas.values())
    ndl = col["ndl"]
    for i, r in filas.items():
        delta, vecinos = alinear(filas, i)
        j = i + delta
        if j not in filas or (s[j] != "式" and not delta):
            continue
        uso = funcion(s[j - 1] if j else "", s[j], s[j + 1 : j + 2])
        par = False
        if delta and 0 < i < len(s) - 1 and 0 < j < len(s) - 1:
            pasos = [
                (filas[k + 1]["centro"] - filas[k]["centro"]) / col["ancho"]
                for k in (i - 1, i)
            ]
            par = all(abs(p - 1) <= 0.45 for p in pasos) and s[j - 1 : j + 2] in ndl
        # Hanzi is the most expensive reader. Skip it if decidir must abstain.
        admisible = (
            r["estable"]
            and (not delta or par)
            and (
                (
                    s[j] == "式"
                    and uso in ("ordinal", "numeral")
                    and r["votos"] >= 2
                    and (delta or r["trazo"] == "separacion")
                )
                or (s[j] != "式" and delta and r["Easy_car"] == r["Tess_car"] == s[j])
            )
        )
        if admisible:
            a, b, c, d = r["bbox"]
            crop = imagen[b:d, a:c]
            r["hanzi"] = leer(pad(crop))
            if (
                not delta
                and r["hanzi"] == "弍"
                and r["Easy_car"] not in ("弋", "式")
                and r["Tess_car"] != "式"
            ):
                r["base"] = leer(crop)
        propuesta, motivo = decidir(
            s[i],
            s[j],
            uso,
            delta,
            r["estable"],
            r["votos"],
            r["trazo"],
            r["Easy_car"],
            r["Tess_car"],
            r["hanzi"],
            r["base"],
            ndl[j : j + 1] if len(ndl) == len(s) else "",
            par,
        )
        yield {
            "indice": col["indice"],
            "posicion": i,
            "original": s[i],
            "bbox": r["bbox"],
            "delta": delta,
            "vecinos": vecinos,
            "uso": uso,
            "motivo": motivo,
            "propuesta": propuesta or None,
            "hanzi": r["hanzi"],
            "easy": r["Easy_car"],
            "tesseract": r["Tess_car"],
            "votos": r["votos"],
            "trazo": r["trazo"],
            "alertas": r["alertas"],
        }


def segunda(tareas, equipo):
    modelo = None
    for t in tareas:
        n = t["pagina"]
        data = json.loads(Path(f"cajas-{n}.json").read_bytes())
        tiles = np.load(f"tiles-{n}.npy", allow_pickle=False)
        if len(tiles):
            if modelo is None:
                modelo = easy(equipo)
            textos = []
            for start in range(0, len(tiles), 16):
                textos.extend(modelo(tiles[start : start + 16]))
            for r, txt in zip(
                (r for col in data["columnas"] for r in col["filas"]),
                textos,
                strict=True,
            ):
                r["Easy_car"] = txt
        data["glifos"] = len(tiles)
        Path(f"easy-{n}.json").write_text(json.dumps(data), encoding="utf8")


def resolver(tareas, equipo):
    modelo = None

    def leer(crop):
        nonlocal modelo
        if modelo is None:
            modelo = onnx(equipo)
        return modelo(crop)

    for t in tareas:
        n = t["pagina"]
        data = json.loads(Path(f"easy-{n}.json").read_bytes())
        imagen = gris(t["imagen"])
        lecturas = []
        for col in data["columnas"]:
            lecturas.extend(evaluar(col, imagen, leer))
        estado = (
            "sin_columnas_verticales_aptas"
            if not data["glifos"]
            else "parcial"
            if data["omitidas"]
            else "ok"
        )
        yield {
            "pagina": n,
            "estado": estado,
            "lecturas": lecturas,
            "glifos": data["glifos"],
            "cajas_omitidas": data["omitidas"],
            "motor": "Hanzi + EasyOCR + Tesseract + NDL30",
        }
