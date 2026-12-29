"""Optional second opinions. All paths are derived from the admitted OCR transaction."""

import json
import os
from pathlib import Path

from . import invocacion
from .experimental_cpu import literal
from .ocr_documental import MAX_JSON, _check, _encode, _fingerprint

CHINO, AGN, HTR, CONSENSO, REVISION = EXPERIMENTALES = (
    "experimental_chino_r6",
    "experimental_agn_cpu",
    "experimental_manuscrito",
    "experimental_consenso",
    "experimental_chino_r8",
)
VERTICALES = (CHINO, REVISION)
CAMPOS_AGN = (
    "edad",
    "numero",
    "asiento",
    "pasaporte",
    "ingreso",
    "ingresos",
    "numero_fecha",
    "salida",
    "salidas",
)
PLANTILLAS = {
    13: {1: "numero", 4: "edad", 7: "pasaporte", 8: "ingreso", 12: "salida"},
    3: {1: "numero_fecha", 4: "ingresos", 5: "salidas"},
}
BASE = Path(__file__).resolve().parents[1]


def configurar(
    modo, campo, salida, perfil, v2, giro, evidencia, dispositivo, contraste, recuperar
):
    if Path(salida).suffix.lower() != ".txt":
        raise ValueError("Los modos experimentales requieren salida TXT")
    if modo not in EXPERIMENTALES or dispositivo not in ("auto", "cpu", "cuda"):
        raise ValueError("Modo experimental o dispositivo no admitido")
    if campo is not None and (modo != AGN or campo not in CAMPOS_AGN):
        raise ValueError("campo_agn requiere experimental_agn_cpu y un campo admitido")
    esperado = {
        AGN: "registro_historico",
        HTR: "manuscrito_latino",
        CHINO: "chino_auto",
        REVISION: "chino_auto",
        CONSENSO: "historico_auto",
    }[modo]
    if perfil not in (None, esperado):
        raise ValueError(f"El modo seleccionado requiere el perfil {esperado}")
    if modo in VERTICALES:
        v2 = "rapido" if v2 is None else v2
        giro = "270" if giro is None else giro
    elif v2 is not None or giro is not None or contraste is False or recuperar is True:
        raise ValueError(
            "La segunda lectura regional requiere contraste y TXT sin recuperación"
        )
    if evidencia is None:
        evidencia = str(Path(salida).with_suffix(".json"))
    return esperado, v2, giro, evidencia, "cpu" if dispositivo == "auto" else dispositivo


def _consenso(pagina):
    for r in pagina["regiones"]:
        if r["tipo"] == "retrato":
            continue
        a, b = r["lecturas"][:2]
        x, y = (" ".join(literal(v["texto"]).split()) for v in (a, b))
        motivo = (
            "coincidencia"
            if x and x == y
            else "discrepancia"
            if x or y
            else "sin_texto"
        )
        if b["estado"] != "ok":
            motivo = "sin_contraste"
        yield {
            "region": r["id"],
            "bbox": r["bbox"],
            "campo": r.get("campo"),
            "original": a["texto"],
            "contraste": b["texto"],
            "motivo": motivo,
            "propuesta": x if motivo == "coincidencia" else None,
        }


def _regiones(pagina, modo, campo):
    if campo:
        yield {
            "region": "recorte",
            "campo": campo,
            "bbox": [0, 0, *pagina["dimensiones"]],
            "original": pagina["rapidocr"]["texto"],
            "contraste": pagina["tesseract"].get("texto", ""),
        }
        return
    regiones = pagina["regiones"]
    plantilla = next(
        (PLANTILLAS.get(r["columna"], {}) for r in regiones if r["tipo"] == "retrato"),
        {},
    )
    for r in regiones:
        if not r["tinta"] or r["tipo"] == "retrato":
            continue
        field = plantilla.get(r["columna"]) if r["tipo"] == "celda" else None
        if modo == AGN and not field:
            continue
        if modo == HTR and r["tipo"] == "firma":
            continue
        a, b = r["lecturas"][:2]
        yield {
            "region": r["id"],
            "campo": field,
            "bbox": r["bbox"],
            "original": a["texto"],
            "contraste": b["texto"],
        }


def _ejecutar(carpeta, etapa, timeout, dispositivo="cpu"):
    entorno = ".venv-ocr" if etapa in ("columnas", *VERTICALES) else ".venv-ocr-easy-gpu"
    py = BASE / entorno / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not py.is_file():
        raise ValueError("Falta el entorno local de segunda lectura")
    env = dict(
        os.environ,
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1",
        OMP_NUM_THREADS="2",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="2",
        OMP_THREAD_LIMIT="2",
        TEMP=str(carpeta),
        TMP=str(carpeta),
        TMPDIR=str(carpeta),
        HF_HOME=str(carpeta),
        TORCH_HOME=str(carpeta),
        MPLCONFIGDIR=str(carpeta),
    )
    if dispositivo == "cpu":
        env["CUDA_VISIBLE_DEVICES"] = "-1"
    script = "experimental_revision.py" if etapa == REVISION else "experimental_worker.py"
    cmd = [
        str(py),
        "-I",
        "-B",
        "-X",
        "utf8",
        str(Path(__file__).with_name(script)),
        etapa,
        dispositivo,
    ]
    res = invocacion.ejecutar(cmd, cwd=str(carpeta), entorno=env, timeout=timeout)
    if res.cancelado:
        raise InterruptedError()
    if res.agotado:
        raise ValueError("Tiempo agotado en segunda lectura. Reduce las páginas.")
    if res.rc != 0:
        raise ValueError(f"Falló la etapa {etapa} en {dispositivo}. Comprueba el dispositivo y los modelos locales.")
    if dispositivo == "cuda":
        registro = carpeta / f"inferencias-{etapa}.json"
        if not registro.is_file() or registro.stat().st_size > 256:
            raise ValueError("El lector experimental no confirmó CUDA")
        total = json.loads(registro.read_bytes())
        _check(type(total) is int and total >= 0)
        return total
    return 0


def anotar(datos, paginas, modo, campo, tmp, timeout, dispositivo="cpu"):
    doc = json.loads(datos)
    reportes = []
    tareas = []
    for p, info in zip(paginas, doc["pages"], strict=True):
        reporte = {"pagina": p.numero, "estado": "texto_nativo", "lecturas": []}
        reportes.append(reporte)
        if p.imagen is None:
            continue
        if modo == CONSENSO:
            reporte.update(
                estado="ok" if info["tesseract"]["estado"] == "ok" else "sin_contraste",
                lecturas=list(_consenso(info)),
            )
            continue
        if modo in VERTICALES:
            cajas = [
                {"indice": i, "original": b["literal"], "poligono": b["polygon"]}
                for i, b in enumerate(info["boxes"])
            ]
            reporte["giro"] = info["v2"]["rotation_clockwise"]
        else:
            cajas = list(_regiones(info, modo, campo))
        if not cajas:
            reporte["estado"] = "sin_regiones"
            continue
        tareas.append(
            {
                "imagen": str(Path(p.imagen).absolute()),
                "pagina": p.numero,
                "cajas": cajas,
            }
        )
    inferencias = {}
    if tareas:
        (tmp / "tareas.json").write_bytes(_encode(tareas))
        etapas = ["columnas", "easy"] if modo in VERTICALES else []
        if modo == REVISION:
            etapas.append(CHINO)
        for etapa in [*etapas, modo]:
            inferencias[etapa] = _ejecutar(tmp, etapa, timeout, dispositivo)
        path = tmp / "propuestas.json"
        _check(path.stat().st_size <= MAX_JSON)
        resultados = json.loads(path.read_bytes())
        _check(len(resultados) == len(tareas))
        por_numero = {r["pagina"]: r for r in reportes}
        for t, r in zip(tareas, resultados, strict=True):
            _check(t["pagina"] == r["pagina"] and isinstance(r["lecturas"], list))
            por_numero[t["pagina"]].update(r)
    revisadas = sum(len(p["lecturas"]) for p in reportes)
    propuestas = sum(bool(r.get("propuesta")) for p in reportes for r in p["lecturas"])
    resumen = {"experimental": modo, "propuestas": propuestas, "revisadas": revisadas}
    doc["segunda_lectura"] = dict(
        **resumen, campo_agn=campo, dispositivo="cuda" if any(inferencias.values()) else "cpu",
        aplicada=False, paginas=reportes
    )
    if dispositivo == "cuda":
        doc["segunda_lectura"].update(dispositivo_pedido="cuda", inferencias_cuda=inferencias)
    doc["evidence_sha256"] = _fingerprint(doc)
    result = _encode(doc)
    _check(len(result) <= MAX_JSON)
    return result, resumen
