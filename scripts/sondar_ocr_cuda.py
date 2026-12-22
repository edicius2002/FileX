"""Comprueba el proveedor de cada etapa de RapidOCR en una imagen conocida.

Uso desde el clon: python scripts/sondar_ocr_cuda.py pagina.png
Los perfiles son temporales y no se guarda la transcripción.
"""
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from filex import gpu, ocr, sidecar


def trabajador():
    # Solo en este subproceso de diagnóstico. RapidOCR 3.9.2 no expone estas
    # opciones en el YAML. Asignar un prefijo diferente a las tres sesiones.
    from rapidocr.inference_engine.onnxruntime.main import OrtInferSession
    from unittest.mock import patch

    opciones = OrtInferSession._init_sess_opts
    inicializar = OrtInferSession.__init__
    perfiles = {}

    def con_perfil(cfg):
        opts = opciones(cfg)
        opts.enable_profiling = True
        opts.profile_file_prefix = f"perfil-{len(perfiles)}"
        return opts

    def registrar(self, cfg):
        inicializar(self, cfg)
        perfiles[cfg.task_type.value] = self.session

    with patch.object(OrtInferSession, "_init_sess_opts", staticmethod(con_perfil)), \
            patch.object(OrtInferSession, "__init__", registrar):
        sidecar._trabajador("rapidocr", "cuda")
        for etapa, sesion in perfiles.items():
            ruta = Path(sesion.end_profiling())
            ruta.rename(ruta.with_name(etapa + ".json"))


def comprobar(imagen):
    import tempfile
    with tempfile.TemporaryDirectory() as base, ocr._tarjeta() as aviso:
        mpx = sidecar.megapixeles(str(imagen))
        libre = gpu.vram_libre_mib()
        if (not 0 < mpx <= 50 or libre is None
                or not sidecar.decidir(sidecar.MOTORES["rapidocr"], mpx, libre).ok):
            raise ValueError("imagen demasiado grande o memoria insuficiente")
        t = sidecar.Trabajador("rapidocr", "cuda", python=ocr.python_ocr("rapidocr"),
                               guion=str(Path(__file__).resolve()), cwd=base)
        try:
            t.arrancar()
            lectura = t.pedir(dict(orden="ocr", ruta=str(imagen)), timeout=120)
            if not lectura.get("ok") or not lectura["chars"]:
                raise ValueError("el control debe contener texto legible")
            despues = gpu.vram_libre_mib()
        finally:
            t.cerrar()
        nodos = {}
        for etapa in ("det", "cls", "rec"):
            eventos = json.loads(Path(base, etapa + ".json").read_text(encoding="utf-8"))
            nodos[etapa] = Counter(e["args"]["provider"] for e in eventos
                                   if e.get("cat") == "Node" and e.get("args", {}).get("provider"))
        print(json.dumps(dict(operaciones=nodos, caracteres=lectura["chars"],
                              libre_antes_mib=libre, libre_despues_mib=despues,
                              aviso=aviso, onnxruntime=t.meta["version"]), indent=2))
        return 0 if all(c["CUDAExecutionProvider"] > 0 for c in nodos.values()) else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--trabajador", "rapidocr", "cuda"]:
        trabajador()
    elif len(sys.argv) == 2:
        raise SystemExit(comprobar(Path(sys.argv[1]).resolve(strict=True)))
    else:
        raise SystemExit("Uso: sondar_ocr_cuda.py imagen.png")
